//! Fixed local maintenance worker. Never an HTTP write endpoint or renderer path.
use serde_json::{Value, json};
use sha2::{Digest, Sha256};
use std::{
    io::{Read, Write},
    os::windows::process::CommandExt,
    process::{ChildStdin, Command, Stdio},
    sync::{
        Mutex,
        atomic::{AtomicBool, Ordering},
        mpsc,
    },
    time::Duration,
};
use tauri::Manager;

pub static ACTIVE: AtomicBool = AtomicBool::new(false);
static CONTROL: Mutex<Option<(String, ChildStdin)>> = Mutex::new(None);
const ERROR: &str =
    "Database recovery not certified. Retain the original request and inspect recovery status.";
const PROTOCOL: &str = "rigarus-synthetic-db-desktop-v1";
fn check(ok: bool) -> Result<(), String> {
    if ok { Ok(()) } else { Err(ERROR.into()) }
}
fn object(v: &Value, keys: &[&str]) -> Result<(), String> {
    check(
        v.as_object()
            .is_some_and(|o| o.len() == keys.len() && keys.iter().all(|k| o.contains_key(*k))),
    )
}
fn hex(v: &Value, n: usize) -> bool {
    v.as_str().is_some_and(|s| {
        s.len() == n
            && s.bytes()
                .all(|b| b.is_ascii_digit() || (b'a'..=b'f').contains(&b))
    })
}
fn uuid(v: &Value) -> bool {
    v.as_str().is_some_and(|s| {
        s.len() == 36
            && s.bytes().enumerate().all(|(i, b)| {
                if [8, 13, 18, 23].contains(&i) {
                    b == b'-'
                } else {
                    b.is_ascii_digit() || (b'a'..=b'f').contains(&b)
                }
            })
    })
}
fn hash(v: &Value) -> String {
    format!("{:x}", Sha256::digest(serde_json::to_vec(v).unwrap()))
}
fn database(v: &Value) -> Result<(), String> {
    object(
        v,
        &[
            "schema_version",
            "migration_ids",
            "profile_id",
            "schema_sha256",
            "logical_sha256",
        ],
    )?;
    check(v["migration_ids"] == json!(crate::safe_backup::MIGRATIONS))?;
    check(
        v["schema_version"] == 21
            && uuid(&v["profile_id"])
            && hex(&v["logical_sha256"], 64)
            && v["schema_sha256"]
                == "79682eca418e3b7c363ceb92444ecf7e37963b8e5f9ee1afc6147869440515af"
            && v["migration_ids"].as_array().is_some_and(|a| {
                a.len() == 21
                    && a.iter()
                        .all(|s| s.as_str().is_some_and(|s| !s.is_empty() && s.len() <= 100))
            }),
    )
}
fn plan(v: &Value, build: &str, root: &str) -> Result<(), String> {
    object(
        v,
        &[
            "format",
            "lab_id",
            "source_root_id",
            "target_root_id",
            "source_backup_id",
            "source_archive_sha256",
            "eligibility_sha256",
            "source_database",
            "target_database",
            "build_commit",
            "synthetic_only",
            "production_restore",
            "disaster_recovery_complete",
            "plan_fingerprint",
        ],
    )?;
    check(
        v["format"] == "rigarus-synthetic-db-plan-v1"
            && uuid(&v["lab_id"])
            && v["source_root_id"] == root
            && uuid(&v["target_root_id"])
            && v["target_root_id"] != root
            && uuid(&v["source_backup_id"])
            && hex(&v["source_archive_sha256"], 64)
            && hex(&v["eligibility_sha256"], 64)
            && v["build_commit"] == build
            && v["synthetic_only"] == true
            && v["production_restore"] == false
            && v["disaster_recovery_complete"] == false,
    )?;
    database(&v["source_database"])?;
    database(&v["target_database"])?;
    let mut unsigned = v.clone();
    unsigned.as_object_mut().unwrap().remove("plan_fingerprint");
    check(v["plan_fingerprint"] == hash(&unsigned))
}
pub fn input(action: &str, value: &Value, root: &str) -> Result<(), String> {
    match action {
        "context" => object(value, &[]),
        "checkpoint" | "status" | "reconcile" | "verify" | "cancel" => {
            object(value, &["request_id"])?;
            check(uuid(&value["request_id"]))
        }
        "prepare" => {
            object(value, &["backup_id", "target_root_id"])?;
            check(
                uuid(&value["backup_id"])
                    && uuid(&value["target_root_id"])
                    && value["target_root_id"] != root,
            )
        }
        "restore" => {
            object(value, &["request_id", "plan", "confirmed"])?;
            check(uuid(&value["request_id"]) && value["confirmed"] == true)?;
            plan(&value["plan"], env!("RIGARUS_BUILD_COMMIT"), root)
        }
        _ => Err(ERROR.into()),
    }
}
pub fn response(v: &Value, action: &str, input: &Value, root: &str) -> Result<(), String> {
    object(
        v,
        &[
            "protocol",
            "enabled",
            "synthetic_only",
            "production_restore",
            "disaster_recovery_complete",
            "build_commit",
            "source_root_id",
            "targets",
            "checkpoints",
            "plan",
            "job",
            "error",
        ],
    )?;
    check(
        v["protocol"] == PROTOCOL
            && v["build_commit"] == env!("RIGARUS_BUILD_COMMIT")
            && v["synthetic_only"] == true
            && v["production_restore"] == false
            && v["disaster_recovery_complete"] == false,
    )?;
    if !v["error"].is_null() {
        return Err(ERROR.into());
    }
    check(v["enabled"] == true && v["source_root_id"] == root)?;
    let targets = v["targets"].as_array().ok_or(ERROR)?;
    check(targets.len() <= 3)?;
    for t in targets {
        object(t, &["root_id", "label", "original_profile_id"])?;
        check(
            uuid(&t["root_id"])
                && uuid(&t["original_profile_id"])
                && t["label"]
                    .as_str()
                    .is_some_and(|s| s.starts_with("Synthetic ") && s.len() <= 50),
        )?;
    }
    let backups = v["checkpoints"].as_array().ok_or(ERROR)?;
    check(backups.len() <= 32)?;
    for b in backups {
        object(
            b,
            &[
                "backup_id",
                "source_profile_id",
                "archive_sha256",
                "eligibility",
            ],
        )?;
        check(
            uuid(&b["backup_id"])
                && uuid(&b["source_profile_id"])
                && hex(&b["archive_sha256"], 64)
                && b["eligibility"] == "NeedsFreshPreflight",
        )?;
    }
    if !v["plan"].is_null() {
        plan(&v["plan"], env!("RIGARUS_BUILD_COMMIT"), root)?;
        check(
            action == "prepare"
                && v["plan"]["source_backup_id"] == input["backup_id"]
                && v["plan"]["target_root_id"] == input["target_root_id"],
        )?;
    }
    if !v["job"].is_null() {
        let j = &v["job"];
        object(
            j,
            &[
                "request_id",
                "kind",
                "phase",
                "sequence",
                "state",
                "source_root_id",
                "target_root_id",
                "source_profile_id",
                "target_before_profile_id",
                "recovered_profile_id",
                "source_backup_id",
                "safety_backup_id",
                "source_sha256",
                "safety_sha256",
                "before_logical_sha256",
                "after_logical_sha256",
                "error",
            ],
        )?;
        check(
            uuid(&j["request_id"])
                && j["source_root_id"] == root
                && ["Checkpoint", "Restore"].contains(&j["kind"].as_str().unwrap_or(""))
                && j["sequence"].as_u64().is_some_and(|s| s <= 64),
        )?;
        for k in [
            "target_root_id",
            "source_profile_id",
            "target_before_profile_id",
            "recovered_profile_id",
            "source_backup_id",
            "safety_backup_id",
        ] {
            check(j[k].is_null() || uuid(&j[k]))?;
        }
        for k in [
            "source_sha256",
            "safety_sha256",
            "before_logical_sha256",
            "after_logical_sha256",
        ] {
            check(j[k].is_null() || hex(&j[k], 64))?;
        }
        let phase = j["phase"].as_str().ok_or(ERROR)?;
        let terminals = [
            "Committed",
            "RolledBack",
            "Rejected",
            "Cancelled",
            "RecoveryBlocked",
        ];
        let phases = [
            "Created",
            "PreflightVerified",
            "SafetyBackupPending",
            "SafetyBackupVerified",
            "Staged",
            "TargetQuiesced",
            "ReplacementPrepared",
            "ActivationInProgress",
            "ActivatedPendingVerification",
            "RollingBack",
            "RollbackPrepared",
        ];
        check(terminals.contains(&phase) || phases.contains(&phase))?;
        check(
            j["state"]
                == if terminals.contains(&phase) {
                    phase
                } else {
                    "Running"
                },
        )?;
        if input.get("request_id").is_some() {
            check(j["request_id"] == input["request_id"])?;
        }
        if phase == "Committed" && j["kind"] == "Restore" {
            check(
                uuid(&j["safety_backup_id"])
                    && hex(&j["safety_sha256"], 64)
                    && hex(&j["after_logical_sha256"], 64)
                    && uuid(&j["recovered_profile_id"]),
            )?;
        }
        check(
            j["error"].is_null()
                || j["error"].as_str().is_some_and(|s| {
                    s.len() <= 80
                        && s.bytes()
                            .all(|b| b == b'_' || b.is_ascii_uppercase() || b.is_ascii_digit())
                }),
        )?;
    } else {
        check(!["restore", "checkpoint", "status", "reconcile", "verify"].contains(&action))?;
    }
    Ok(())
}

struct Active;
impl Drop for Active {
    fn drop(&mut self) {
        if let Ok(mut slot) = CONTROL.lock() {
            slot.take();
        }
        ACTIVE.store(false, Ordering::SeqCst);
    }
}

pub fn run(app: tauri::AppHandle, action: String, value: Value) -> Result<Value, String> {
    if std::env::var("RIGARUS_DATABASE_RECOVERY_TEST").as_deref() != Ok("1") {
        return Err(
            "Synthetic database recovery is disabled. Customer database recovery is not approved."
                .into(),
        );
    }
    let root = std::path::PathBuf::from(std::env::var_os("RIGARUS_SMOKE_DATA_ROOT").ok_or(ERROR)?);
    let key = root.file_name().and_then(|s| s.to_str()).ok_or(ERROR)?;
    check(
        root.is_absolute()
            && root
                .parent()
                .and_then(|p| p.file_name())
                .is_some_and(|s| s == "profiles")
            && uuid(&json!(key)),
    )?;
    input(&action, &value, key)?;
    if action == "cancel" {
        let mut control = CONTROL.lock().map_err(|_| ERROR)?;
        let (id, stdin) = control
            .as_mut()
            .ok_or("No owned running worker; inspect the original durable request.")?;
        check(value["request_id"] == id.as_str())?;
        stdin.write_all(b"cancel\n").map_err(|_| ERROR)?;
        return Ok(json!({"cancel_requested":true,"request_id":id}));
    }
    check(
        ACTIVE
            .compare_exchange(false, true, Ordering::SeqCst, Ordering::SeqCst)
            .is_ok(),
    )?;
    let _active = Active;
    // Drain supported work, then stop the exact owned service before maintenance.
    {
        let state = app.state::<Mutex<Option<crate::Sidecar>>>();
        state.lock().map_err(|_| ERROR)?.take();
    }
    let executable = app
        .path()
        .resolve(
            "sidecar/Rigarus.Sidecar.exe",
            tauri::path::BaseDirectory::Resource,
        )
        .map_err(|_| ERROR)?;
    let payload = serde_json::to_vec(&json!({"action":action,"input":value})).map_err(|_| ERROR)?;
    check(payload.len() < 8192)?;
    let mut child = Command::new(executable)
        .arg("--database-maintenance")
        .arg("--database")
        .arg(root.join("data/rigarus.db"))
        .stdin(Stdio::piped())
        .stdout(Stdio::piped())
        .stderr(Stdio::null())
        .creation_flags(0x08000000)
        .spawn()
        .map_err(|_| ERROR)?;
    let mut stdin = child.stdin.take().ok_or(ERROR)?;
    stdin
        .write_all(&payload)
        .and_then(|_| stdin.write_all(b"\n"))
        .and_then(|_| stdin.flush())
        .map_err(|_| ERROR)?;
    let id = value["request_id"].as_str().unwrap_or("").to_owned();
    *CONTROL.lock().map_err(|_| ERROR)? = Some((id, stdin));
    let stdout = child.stdout.take().ok_or(ERROR)?;
    let (tx, rx) = mpsc::channel();
    std::thread::spawn(move || {
        let mut bytes = Vec::new();
        let result = stdout.take(131073).read_to_end(&mut bytes);
        let _ = tx.send((result, bytes));
    });
    let (read, bytes) = rx
        .recv_timeout(Duration::from_secs(360))
        .map_err(|_| ERROR)?;
    read.map_err(|_| ERROR)?;
    check(bytes.len() <= 131072)?;
    // Output EOF is not evidence of success. Close only this owned control pipe
    // before bounded exit verification; a still-running worker observes cancel.
    CONTROL.lock().map_err(|_| ERROR)?.take();
    // No kill/replay on unknown outcome. EOF requests bounded rollback in worker.
    let decoded = crate::safe_backup::decode(&bytes)?;
    response(&decoded, &action, &value, key)?;
    let deadline = std::time::Instant::now() + Duration::from_secs(5);
    loop {
        if let Some(status) = child.try_wait().map_err(|_| ERROR)? {
            check(status.success())?;
            break;
        }
        check(std::time::Instant::now() < deadline)?;
        std::thread::sleep(Duration::from_millis(25));
    }
    Ok(decoded)
}

#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn fixed_commands_reject_paths_sql_bad_ids_and_ambiguous_requests() {
        for (action, v) in [
            ("restore", json!({})),
            ("context", json!({"path":"C:/x.db"})),
            ("prepare", json!({"backup_id":"../x","target_root_id":"x"})),
            ("sql", json!({})),
            ("cancel", json!({"request_id":4})),
        ] {
            assert!(input(action, &v, "x").is_err());
        }
        assert!(input("context", &json!({}), "x").is_ok());
    }
    #[test]
    fn actual_python_recovery_and_mutated_identity_hash_safety_and_flags() {
        let backend =
            std::path::Path::new(env!("CARGO_MANIFEST_DIR")).join("../../Rigarus.Backend");
        let result = std::process::Command::new(backend.join(".venv/Scripts/python.exe"))
            .arg("tests/desktop_database_recovery_fixture.py")
            .current_dir(backend)
            .output()
            .unwrap();
        assert!(
            result.status.success(),
            "{}",
            String::from_utf8_lossy(&result.stderr)
        );
        let data: Value = serde_json::from_slice(&result.stdout).unwrap();
        let root = data["result"]["source_root_id"].as_str().unwrap();
        let request =
            json!({"request_id":data["request"],"plan":data["prepared"]["plan"],"confirmed":true});
        assert!(input("restore", &request, root).is_ok());
        assert!(response(&data["result"], "restore", &request, root).is_ok());
        assert!(response(&data["prepared"],"prepare",&json!({"backup_id":data["prepared"]["plan"]["source_backup_id"],"target_root_id":data["prepared"]["plan"]["target_root_id"]}),root).is_ok());
        for key in [
            "safety_sha256",
            "safety_backup_id",
            "recovered_profile_id",
            "after_logical_sha256",
        ] {
            let mut bad = data["result"].clone();
            bad["job"][key] = Value::Null;
            assert!(response(&bad, "restore", &request, root).is_err());
        }
        let mut bad = request.clone();
        bad["plan"]["target_database"]["logical_sha256"] = json!("f".repeat(64));
        assert!(input("restore", &bad, root).is_err());
        let mut bad = data["result"].clone();
        bad["production_restore"] = json!(true);
        assert!(response(&bad, "restore", &request, root).is_err());
    }
}
