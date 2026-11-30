//! Managed snapshot/verification channel. No restore, arbitrary path or SQL.
use serde_json::Value;
pub const LIMIT: usize = 262144;
pub const DB_LIMIT: u64 = 268435456;
// Reject duplicate JSON keys before validating fields, including nested manifest
// metadata. serde_json::Value alone would silently keep the last occurrence.
pub fn decode(bytes: &[u8]) -> Result<Value> {
    struct Unique(Value);
    impl<'de> serde::Deserialize<'de> for Unique {
        fn deserialize<D: serde::Deserializer<'de>>(d: D) -> std::result::Result<Self, D::Error> {
            struct Visitor;
            impl<'de> serde::de::Visitor<'de> for Visitor {
                type Value = Unique;
                fn expecting(&self, f: &mut std::fmt::Formatter) -> std::fmt::Result {
                    f.write_str("unique bounded JSON")
                }
                fn visit_bool<E: serde::de::Error>(
                    self,
                    v: bool,
                ) -> std::result::Result<Unique, E> {
                    Ok(Unique(Value::Bool(v)))
                }
                fn visit_i64<E: serde::de::Error>(self, v: i64) -> std::result::Result<Unique, E> {
                    Ok(Unique(v.into()))
                }
                fn visit_u64<E: serde::de::Error>(self, v: u64) -> std::result::Result<Unique, E> {
                    Ok(Unique(v.into()))
                }
                fn visit_f64<E: serde::de::Error>(self, v: f64) -> std::result::Result<Unique, E> {
                    serde_json::Number::from_f64(v)
                        .map(|n| Unique(Value::Number(n)))
                        .ok_or_else(|| E::custom("number"))
                }
                fn visit_str<E: serde::de::Error>(self, v: &str) -> std::result::Result<Unique, E> {
                    Ok(Unique(v.into()))
                }
                fn visit_unit<E: serde::de::Error>(self) -> std::result::Result<Unique, E> {
                    Ok(Unique(Value::Null))
                }
                fn visit_seq<A: serde::de::SeqAccess<'de>>(
                    self,
                    mut a: A,
                ) -> std::result::Result<Unique, A::Error> {
                    let mut v = Vec::new();
                    while let Some(Unique(x)) = a.next_element()? {
                        v.push(x)
                    }
                    Ok(Unique(Value::Array(v)))
                }
                fn visit_map<A: serde::de::MapAccess<'de>>(
                    self,
                    mut a: A,
                ) -> std::result::Result<Unique, A::Error> {
                    let mut m = serde_json::Map::new();
                    while let Some(k) = a.next_key::<String>()? {
                        if m.contains_key(&k) {
                            return Err(serde::de::Error::custom("duplicate field"));
                        }
                        let Unique(v) = a.next_value()?;
                        m.insert(k, v);
                    }
                    Ok(Unique(Value::Object(m)))
                }
            }
            d.deserialize_any(Visitor)
        }
    }
    check(bytes.len() <= LIMIT)?;
    serde_json::from_slice::<Unique>(bytes)
        .map(|v| v.0)
        .map_err(|_| ERROR.into())
}
const ERROR: &str =
    "Backup response is incomplete or mismatched. Check original operation; no success certified.";
const COMPATIBILITY: &str =
    "Verification only. Whole-database restore is not implemented or authorized by this package.";
pub(crate) const MIGRATIONS: [&str; 21] = [
    "20261112045924_InitialDemo",
    "20261112072258_AddProjectsAndWorkItems",
    "20261115031137_AddCrewRoster",
    "20261115130213_AddEmployeeRoster",
    "20261119130000_AddRigInventory",
    "20261122030000_AddForemanHistory",
    "20261122040000_AddDraftAssignments",
    "20261122200000_AddAssignmentStaffing",
    "20261123010000_AddEmployeeAvailability",
    "20261123020000_AddWorkingCalendars",
    "20261124010000_AddDriverApprovals",
    "20261124020000_AddCapabilityEvidence",
    "20261124030000_AddDayDraftCompatibility",
    "20261124040000_AddDailyCalendars",
    "20261124050000_AddDailyDriverApprovals",
    "20261125010000_AddDailyCapabilities",
    "20261125020000_AddDailyRigs",
    "20261125030000_AddDailyWeekendConsent",
    "20261125040000_AddDayEditorReceipts",
    "20261126010000_AddDraftVersions",
    "20261127010000_AddDraftRestoreVersions",
];
type Result<T> = std::result::Result<T, String>;
fn check(ok: bool) -> Result<()> {
    if ok { Ok(()) } else { Err(ERROR.into()) }
}
fn object(v: &Value, keys: &[&str]) -> Result<()> {
    check(
        v.as_object()
            .is_some_and(|o| o.len() == keys.len() && keys.iter().all(|k| o.contains_key(*k))),
    )
}
fn hex(v: &Value, length: usize) -> bool {
    v.as_str().is_some_and(|s| {
        s.len() == length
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
fn size(v: &Value, max: u64) -> bool {
    v.as_u64().is_some_and(|n| n > 0 && n <= max)
}
fn timestamp(v: &Value) -> bool {
    v.as_str().is_some_and(|s| {
        if s.len() != 20
            || !s.bytes().enumerate().all(|(i, b)| match i {
                4 | 7 => b == b'-',
                10 => b == b'T',
                13 | 16 => b == b':',
                19 => b == b'Z',
                _ => b.is_ascii_digit(),
            })
        {
            return false;
        }
        let y = s[..4].parse::<u32>().unwrap_or(0);
        let m = s[5..7].parse::<usize>().unwrap_or(0);
        let d = s[8..10].parse::<u32>().unwrap_or(0);
        let months = [
            31,
            if y % 4 == 0 && (y % 100 != 0 || y % 400 == 0) {
                29
            } else {
                28
            },
            31,
            30,
            31,
            30,
            31,
            31,
            30,
            31,
            30,
            31,
        ];
        y > 0
            && (1..=12).contains(&m)
            && d > 0
            && d <= months[m - 1]
            && s[11..13].parse::<u32>().unwrap_or(99) < 24
            && s[14..16].parse::<u32>().unwrap_or(99) < 60
            && s[17..19].parse::<u32>().unwrap_or(99) < 60
    })
}
fn coverage(v: &Value) -> Result<()> {
    object(
        v,
        &[
            "database",
            "attachments",
            "recovery_files",
            "disaster_recovery_complete",
        ],
    )?;
    check(
        v["database"] == "Included"
            && v["attachments"] == "NotImplemented"
            && v["recovery_files"] == "ExcludedUnapproved"
            && v["disaster_recovery_complete"] == false,
    )
}
pub fn path(action: &str, input: &Value) -> Result<String> {
    check(serde_json::to_vec(input).map_err(|_| ERROR)?.len() <= 2048)?;
    match action {
        "context" => {
            object(input, &[])?;
            Ok("/backups".into())
        }
        "start" => {
            object(input, &["profile_id", "request_id", "kind", "backup_id"])?;
            check(uuid(&input["profile_id"]) && uuid(&input["request_id"]))?;
            check(
                (input["kind"] == "Create" && input["backup_id"].is_null())
                    || (input["kind"] == "Verify" && uuid(&input["backup_id"])),
            )?;
            Ok("/backups/jobs".into())
        }
        "inspect" | "status" | "cancel" => {
            object(input, &["profile_id", "id"])?;
            check(uuid(&input["profile_id"]) && uuid(&input["id"]))?;
            let id = input["id"].as_str().ok_or(ERROR)?;
            let profile = input["profile_id"].as_str().ok_or(ERROR)?;
            Ok(match action {
                "inspect" => format!("/backups/{id}/inspect?profile_id={profile}"),
                "status" => format!("/backups/jobs/{id}?profile_id={profile}"),
                _ => format!("/backups/jobs/{id}/cancel"),
            })
        }
        _ => Err("Unsupported backup action; restore and deletion are unavailable.".into()),
    }
}
fn inspection(v: &Value, profile: &Value, id: &Value) -> Result<()> {
    object(
        v,
        &[
            "backup_id",
            "archive_size",
            "archive_sha256",
            "validation_status",
            "manifest",
        ],
    )?;
    check(
        uuid(&v["backup_id"])
            && &v["backup_id"] == id
            && size(&v["archive_size"], DB_LIMIT + 131072),
    )?;
    check(
        (v["validation_status"] == "Verified" && hex(&v["archive_sha256"], 64))
            || (v["validation_status"] == "MetadataOnly" && v["archive_sha256"].is_null()),
    )?;
    let m = &v["manifest"];
    object(
        m,
        &[
            "backup_format",
            "backup_id",
            "created_utc",
            "application_version",
            "build_commit",
            "database",
            "coverage",
            "encryption",
            "members",
            "restore_compatibility",
        ],
    )?;
    check(
        m["backup_format"] == "rigarus-sqlite-backup-v1"
            && &m["backup_id"] == id
            && timestamp(&m["created_utc"])
            && m["application_version"] == "0.1.0"
            && hex(&m["build_commit"], 40)
            && m["encryption"] == "NoneSyntheticOnly"
            && m["restore_compatibility"] == COMPATIBILITY,
    )?;
    coverage(&m["coverage"])?;
    let db = &m["database"];
    object(
        db,
        &[
            "schema_version",
            "migration_ids",
            "profile_id",
            "schema_sha256",
            "logical_sha256",
        ],
    )?;
    check(
        db["schema_version"].as_u64() == Some(21)
            && &db["profile_id"] == profile
            && hex(&db["schema_sha256"], 64)
            && hex(&db["logical_sha256"], 64),
    )?;
    let ids = db["migration_ids"].as_array().ok_or(ERROR)?;
    check(ids.len() == 21 && ids.iter().zip(MIGRATIONS).all(|(a, b)| a == b))?;
    let members = m["members"].as_array().ok_or(ERROR)?;
    check(members.len() == 1)?;
    object(&members[0], &["path", "size", "sha256"])?;
    check(
        members[0]["path"] == "data/rigarus.db"
            && size(&members[0]["size"], DB_LIMIT)
            && hex(&members[0]["sha256"], 64),
    )
}
fn job(v: &Value, profile: &Value) -> Result<()> {
    object(
        v,
        &[
            "request_id",
            "kind",
            "backup_id",
            "state",
            "phase",
            "error",
            "inspection",
        ],
    )?;
    check(
        uuid(&v["request_id"])
            && uuid(&v["backup_id"])
            && (v["kind"] == "Create" || v["kind"] == "Verify"),
    )?;
    check(v["kind"] != "Create" || v["request_id"] == v["backup_id"])?;
    check(v["phase"].as_str().is_some_and(|s| {
        !s.is_empty() && s.len() <= 80 && s.chars().all(|c| c.is_ascii_alphanumeric() || c == ' ')
    }))?;
    match v["state"].as_str() {
        Some("Queued" | "Running") => check(v["error"].is_null() && v["inspection"].is_null()),
        Some("Committed") => {
            check(v["error"].is_null() && v["inspection"]["validation_status"] == "Verified")?;
            inspection(&v["inspection"], profile, &v["backup_id"])
        }
        Some("Failed" | "Cancelled") => check(
            v["inspection"].is_null()
                && v["error"].as_str().is_some_and(|s| {
                    !s.is_empty()
                        && s.len() <= 80
                        && s.bytes().all(|c| c.is_ascii_uppercase() || c == b'_')
                }),
        ),
        _ => Err(ERROR.into()),
    }
}
pub fn response(action: &str, input: &Value, v: &Value, build: &str) -> Result<()> {
    path(action, input)?;
    object(
        v,
        &[
            "protocol",
            "profile_id",
            "application_version",
            "build_commit",
            "creation_enabled",
            "coverage",
            "backups",
            "job",
            "inspection",
        ],
    )?;
    check(
        v["protocol"].as_u64() == Some(1)
            && uuid(&v["profile_id"])
            && v["application_version"] == "0.1.0"
            && v["build_commit"] == build
            && hex(&v["build_commit"], 40)
            && v["creation_enabled"].is_boolean(),
    )?;
    if action != "context" {
        check(v["profile_id"] == input["profile_id"])?;
    }
    coverage(&v["coverage"])?;
    let rows = v["backups"].as_array().ok_or(ERROR)?;
    check(rows.len() <= 200 && (action == "context" || rows.is_empty()))?;
    let mut seen = std::collections::HashSet::new();
    for row in rows {
        object(
            row,
            &["backup_id", "size", "modified_utc", "validation_status"],
        )?;
        check(
            uuid(&row["backup_id"])
                && seen.insert(row["backup_id"].as_str().ok_or(ERROR)?)
                && size(&row["size"], DB_LIMIT + 131072)
                && timestamp(&row["modified_utc"])
                && row["validation_status"] == "Unverified",
        )?;
    }
    if !v["job"].is_null() {
        job(&v["job"], &v["profile_id"])?;
    }
    if !v["inspection"].is_null() {
        check(action == "inspect")?;
        inspection(&v["inspection"], &v["profile_id"], &input["id"])?;
    }
    match action {
        "start" => check(
            v["job"]["request_id"] == input["request_id"]
                && v["job"]["kind"] == input["kind"]
                && v["job"]["backup_id"]
                    == if input["kind"] == "Create" {
                        input["request_id"].clone()
                    } else {
                        input["backup_id"].clone()
                    },
        ),
        "status" | "cancel" => check(v["job"]["request_id"] == input["id"]),
        "inspect" => check(v["job"].is_null() && !v["inspection"].is_null()),
        _ => check(v["inspection"].is_null()),
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use serde_json::json;
    const P: &str = "11111111-1111-4111-8111-111111111111";
    const ID: &str = "22222222-2222-4222-8222-222222222222";
    fn context() -> Value {
        json!({"protocol":1,"profile_id":P,"application_version":"0.1.0","build_commit":"a".repeat(40),"creation_enabled":false,"coverage":{"database":"Included","attachments":"NotImplemented","recovery_files":"ExcludedUnapproved","disaster_recovery_complete":false},"backups":[],"job":null,"inspection":null})
    }
    fn report() -> Value {
        json!({"backup_id":ID,"archive_size":800000,"archive_sha256":"b".repeat(64),"validation_status":"Verified","manifest":{"backup_format":"rigarus-sqlite-backup-v1","backup_id":ID,"created_utc":"2026-11-29T12:00:00Z","application_version":"0.1.0","build_commit":"a".repeat(40),"database":{"schema_version":21,"migration_ids":MIGRATIONS,"profile_id":P,"schema_sha256":"b".repeat(64),"logical_sha256":"c".repeat(64)},"coverage":context()["coverage"],"encryption":"NoneSyntheticOnly","members":[{"path":"data/rigarus.db","size":700000,"sha256":"d".repeat(64)}],"restore_compatibility":COMPATIBILITY}})
    }
    fn status() -> (Value, Value) {
        let mut c = context();
        c["job"] = json!({"request_id":ID,"backup_id":ID,"kind":"Create","state":"Committed","phase":"Completed","error":null,"inspection":report()});
        (json!({"profile_id":P,"id":ID}), c)
    }
    #[test]
    fn fixed_routes_reject_paths_sql_and_restore() {
        assert_eq!(path("context", &json!({})).unwrap(), "/backups");
        for action in ["Restore", "Delete", "replace"] {
            assert!(path(action, &json!({})).is_err());
        }
        assert!(path("inspect", &json!({"profile_id":P,"id":"../customer.db"})).is_err());
        assert!(path("context", &json!({"sql":"SELECT *"})).is_err());
    }
    #[test]
    fn exact_create_verify_inputs() {
        assert!(
            path(
                "start",
                &json!({"profile_id":P,"request_id":ID,"kind":"Create","backup_id":null})
            )
            .is_ok()
        );
        assert!(
            path(
                "start",
                &json!({"profile_id":P,"request_id":ID,"kind":"Verify","backup_id":ID})
            )
            .is_ok()
        );
        assert!(
            path(
                "start",
                &json!({"profile_id":P,"request_id":ID,"kind":"Verify","backup_id":null})
            )
            .is_err()
        );
    }
    #[test]
    fn envelope_profile_and_build_identity() {
        let c = context();
        assert!(response("context", &json!({}), &c, &"a".repeat(40)).is_ok());
        assert!(response("context", &json!({}), &c, &"b".repeat(40)).is_err());
        let (i, mut c) = status();
        c["profile_id"] = ID.into();
        assert!(response("status", &i, &c, &"a".repeat(40)).is_err());
    }
    #[test]
    fn verified_receipt_requires_complete_manifest_and_proofs() {
        let (i, c) = status();
        assert!(response("status", &i, &c, &"a".repeat(40)).is_ok());
        for key in ["database", "members", "coverage", "build_commit"] {
            let mut b = c.clone();
            b["job"]["inspection"]["manifest"]
                .as_object_mut()
                .unwrap()
                .remove(key);
            assert!(response("status", &i, &b, &"a".repeat(40)).is_err());
        }
    }
    #[test]
    fn wrong_operation_rejected() {
        let (mut i, c) = status();
        i["id"] = P.into();
        assert!(response("status", &i, &c, &"a".repeat(40)).is_err());
    }
    #[test]
    fn metadata_is_not_verified() {
        let (i, mut c) = status();
        c["job"]["inspection"]["validation_status"] = "MetadataOnly".into();
        c["job"]["inspection"]["archive_sha256"] = Value::Null;
        assert!(response("status", &i, &c, &"a".repeat(40)).is_err());
    }
    #[test]
    fn missing_or_wrong_coverage_fails_closed() {
        let mut c = context();
        c["coverage"]["disaster_recovery_complete"] = true.into();
        assert!(response("context", &json!({}), &c, &"a".repeat(40)).is_err());
    }
    #[test]
    fn path_schema_hash_and_size_fail_closed() {
        let (i, c) = status();
        for (pointer, bad) in [
            (
                "/job/inspection/manifest/members/0/path",
                json!("../backup.db"),
            ),
            (
                "/job/inspection/manifest/database/schema_version",
                json!(22),
            ),
            ("/job/inspection/archive_sha256", json!("bad")),
            ("/job/inspection/archive_size", json!(DB_LIMIT * 2)),
            (
                "/job/inspection/manifest/created_utc",
                json!("2026-02-31T00:00:00Z"),
            ),
        ] {
            let mut b = c.clone();
            *b.pointer_mut(pointer).unwrap() = bad;
            assert!(response("status", &i, &b, &"a".repeat(40)).is_err());
        }
    }
    #[test]
    fn failures_cannot_carry_success() {
        let (i, mut c) = status();
        c["job"]["state"] = "Failed".into();
        c["job"]["error"] = "BACKUP_FAILED".into();
        assert!(response("status", &i, &c, &"a".repeat(40)).is_err());
        c["job"]["inspection"] = Value::Null;
        assert!(response("status", &i, &c, &"a".repeat(40)).is_ok());
    }
    #[test]
    fn duplicate_keys_and_oversize_json_rejected() {
        assert!(decode(br#"{"x":{"a":1,"a":2}}"#).is_err());
        assert!(decode(&vec![b' '; LIMIT + 1]).is_err());
        assert!(decode(br#"{"a":[1,true,null,"x",2.0]}"#).is_ok());
    }
}
