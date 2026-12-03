//! Read-only daily provenance contract; no write journal, SQL or mutation path.
use serde_json::Value;
pub const LIMIT: usize = 131072;
pub const FORMAT: &str = "rigarus-daily-evidence-desktop-v1";
const ERROR: &str =
    "Daily evidence is incomplete or has the wrong context. Reload; no availability certified.";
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
fn number(v: &Value, zero: bool) -> bool {
    v.as_u64()
        .is_some_and(|n| (zero || n > 0) && n <= 9_007_199_254_740_991)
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
fn flags(v: &Value) -> bool {
    v["readonly"] == true
        && v["validation_status"] == "Pending"
        && v["applyable"] == false
        && v["publishable"] == false
        && v["format"] == FORMAT
}
fn day(s: &str) -> Option<i64> {
    if s.len() != 10
        || !s.bytes().enumerate().all(|(i, b)| {
            if i == 4 || i == 7 {
                b == b'-'
            } else {
                b.is_ascii_digit()
            }
        })
    {
        return None;
    }
    let y = s[..4].parse::<i64>().ok()?;
    let m = s[5..7].parse::<usize>().ok()?;
    let d = s[8..].parse::<i64>().ok()?;
    let leap = y % 4 == 0 && (y % 100 != 0 || y % 400 == 0);
    let months = [
        31,
        if leap { 29 } else { 28 },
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
    if y == 0 || !(1..=12).contains(&m) || d == 0 || d > months[m - 1] {
        return None;
    }
    let prev = y - 1;
    Some(prev * 365 + prev / 4 - prev / 100 + prev / 400 + months[..m - 1].iter().sum::<i64>() + d)
}
pub fn path(scope: &str, id: i64, start: &str, end: &str) -> Result<String> {
    path_for_span(scope, id, start, end, false)
}
pub fn path_for_span(
    scope: &str,
    id: i64,
    start: &str,
    end: &str,
    monthly: bool,
) -> Result<String> {
    let first = day(start).ok_or(ERROR)?;
    let last = day(end).ok_or(ERROR)?;
    check(
        matches!(scope, "Crew" | "Project" | "Employee")
            && id > 0
            && id <= 9_007_199_254_740_991
            && (0..=if monthly { 30 } else { 6 }).contains(&(last - first))
            && (!monthly || (scope == "Employee" && start[..7] == end[..7])),
    )?;
    let route = if monthly { "desktop-month" } else { "desktop" };
    Ok(format!(
        "/daily-calendars/{route}/{scope}/{id}?start_date={start}&end_date={end}"
    ))
}
pub fn profile(v: &Value) -> Result<&str> {
    object(
        v,
        &[
            "format",
            "database_identity",
            "readonly",
            "validation_status",
            "applyable",
            "publishable",
        ],
    )?;
    check(flags(v) && uuid(&v["database_identity"]))?;
    v["database_identity"].as_str().ok_or(ERROR.into())
}
pub fn response(
    v: &Value,
    identity: &str,
    scope: &str,
    id: i64,
    start: &str,
    end: &str,
) -> Result<()> {
    response_for_span(v, identity, scope, id, start, end, false)
}
pub fn response_for_span(
    v: &Value,
    identity: &str,
    scope: &str,
    id: i64,
    start: &str,
    end: &str,
    monthly: bool,
) -> Result<()> {
    path_for_span(scope, id, start, end, monthly)?;
    object(
        v,
        &[
            "format",
            "database_identity",
            "scope",
            "entity_id",
            "start_date",
            "end_date",
            "revision",
            "legacy_revision",
            "entries",
            "readonly",
            "validation_status",
            "applyable",
            "publishable",
        ],
    )?;
    check(
        flags(v)
            && uuid(&v["database_identity"])
            && v["database_identity"] == identity
            && v["scope"] == scope
            && v["entity_id"] == id
            && v["start_date"] == start
            && v["end_date"] == end
            && number(&v["revision"], true)
            && number(&v["legacy_revision"], true),
    )?;
    let entries = v["entries"].as_array().ok_or(ERROR)?;
    let first = day(start).ok_or(ERROR)?;
    check(entries.len() == (day(end).ok_or(ERROR)? - first + 1) as usize)?;
    let (positive, negative) = if scope == "Employee" {
        ("Available", "Unavailable")
    } else {
        ("Working", "NotWorking")
    };
    let state = |x: &Value| x == positive || x == negative || x == "Unknown";
    for (i, e) in entries.iter().enumerate() {
        object(
            e,
            &[
                "local_date",
                "state",
                "recorded_state",
                "review_status",
                "needs_review",
                "known_blocked",
                "legacy_reviewed",
                "change_id",
                "revision",
                "notes",
                "source",
                "legacy_am",
                "legacy_pm",
            ],
        )?;
        check(
            e["local_date"].as_str().and_then(day) == Some(first + i as i64)
                && state(&e["state"])
                && (e["recorded_state"].is_null() || state(&e["recorded_state"]))
                && e["notes"]
                    .as_str()
                    .is_some_and(|s| s.chars().count() <= 2000 && !s.contains('\0'))
                && e["legacy_reviewed"].is_boolean(),
        )?;
        let recorded = !e["change_id"].is_null();
        let current = e["review_status"] == "Current";
        let stale = e["review_status"] == "Stale";
        let needs = e["review_status"] == "Needs Review";
        check(current || stale || needs || e["review_status"] == "Not recorded")?;
        check(
            e["needs_review"] == (e["state"] == "Unknown" || stale || needs)
                && e["known_blocked"] == (e["state"] == negative),
        )?;
        if recorded {
            check(
                number(&e["change_id"], false)
                    && number(&e["revision"], false)
                    && e["revision"].as_u64() <= v["revision"].as_u64()
                    && !e["recorded_state"].is_null()
                    && e["source"] == "DailyEvidence",
            )?;
        } else {
            check(
                e["revision"].is_null()
                    && e["recorded_state"].is_null()
                    && e["source"] == "NoDailyEvidence"
                    && e["notes"] == ""
                    && e["legacy_reviewed"] == false
                    && !current
                    && !stale,
            )?;
        }
        let mut halves = false;
        let mut blocked = false;
        for key in ["legacy_am", "legacy_pm"] {
            let half = &e[key];
            object(half, &["state", "change_id", "revision"])?;
            check(state(&half["state"]))?;
            if half["change_id"].is_null() {
                check(half["revision"].is_null() && half["state"] == "Unknown")?;
            } else {
                check(
                    number(&half["change_id"], false)
                        && number(&half["revision"], false)
                        && half["revision"].as_u64() <= v["legacy_revision"].as_u64()
                        && half["state"] != "Unknown",
                )?;
                halves = true;
            }
            blocked |= half["state"] == negative;
        }
        check(
            !current
                || (recorded
                    && e["state"] == e["recorded_state"]
                    && (!halves || e["legacy_reviewed"] == true)),
        )?;
        check(e["state"] != positive || current)?;
        check(current || !blocked || e["state"] == negative)?;
        check(
            recorded
                || e["review_status"]
                    == if halves {
                        "Needs Review"
                    } else {
                        "Not recorded"
                    },
        )?;
    }
    Ok(())
}

#[cfg(test)]
mod tests {
    use super::*;
    fn fixture() -> Value {
        use std::{
            io::Read,
            process::{Command, Stdio},
            time::{Duration, Instant},
        };
        let backend =
            std::path::Path::new(env!("CARGO_MANIFEST_DIR")).join("../../Rigarus.Backend");
        let mut child = Command::new(backend.join(".venv/Scripts/python.exe"))
            .arg("tests/desktop_daily_fixture.py")
            .current_dir(&backend)
            .stdin(Stdio::null())
            .stdout(Stdio::piped())
            .stderr(Stdio::piped())
            .spawn()
            .unwrap();
        let out = child.stdout.take().unwrap();
        let err = child.stderr.take().unwrap();
        let read = |stream: Box<dyn Read + Send>| {
            std::thread::spawn(move || {
                let mut b = Vec::new();
                stream.take((LIMIT + 1) as u64).read_to_end(&mut b).unwrap();
                b
            })
        };
        let output = read(Box::new(out));
        let errors = read(Box::new(err));
        let until = Instant::now() + Duration::from_secs(45);
        loop {
            if let Some(status) = child.try_wait().unwrap() {
                let bytes = output.join().unwrap();
                let errors = errors.join().unwrap();
                assert!(status.success(), "{}", String::from_utf8_lossy(&errors));
                assert!(bytes.len() <= LIMIT);
                return serde_json::from_slice(&bytes).unwrap();
            }
            if Instant::now() >= until {
                let _ = child.kill();
                let _ = child.wait();
                panic!("synthetic daily fixture exceeded45s");
            }
            std::thread::sleep(Duration::from_millis(20));
        }
    }
    #[test]
    fn only_fixed_scopes_safe_ids_and_bounded_canonical_days() {
        assert!(path_for_span("Employee", 1, "2028-02-01", "2028-02-29", true).is_ok());
        assert!(path_for_span("Employee", 1, "2026-12-01", "2026-12-31", true).is_ok());
        assert!(path_for_span("Employee", 1, "2028-02-01", "2028-03-01", true).is_err());
        assert!(path_for_span("Crew", 1, "2028-02-01", "2028-02-29", true).is_err());
        assert!(path("Employee", 1, "2028-02-27", "2028-03-04").is_ok());
        for (scope, id, start, end) in [
            ("WorkItem", 1, "2026-01-01", "2026-01-01"),
            ("Crew/../../", 1, "2026-01-01", "2026-01-01"),
            ("Crew", 0, "2026-01-01", "2026-01-01"),
            ("Crew", 1, "2027-02-29", "2027-03-01"),
            ("Crew", 1, "2026-01-01", "2026-01-08"),
            ("Crew", 1, "2026-01-02", "2026-01-01"),
            ("Crew", 1, "0000-01-01", "0000-01-01"),
        ] {
            assert!(path(scope, id, start, end).is_err());
        }
    }
    #[test]
    fn real_python_identity_and_complete_response_validate() {
        let f = fixture();
        let identity = profile(&f["profile"]).unwrap();
        let value = &f["value"];
        response(
            value,
            identity,
            "Crew",
            value["entity_id"].as_i64().unwrap(),
            "2026-12-31",
            "2027-01-02",
        )
        .unwrap();
        assert!(
            response(
                value,
                "00000000-0000-0000-0000-000000000000",
                "Crew",
                1,
                "2026-12-31",
                "2027-01-02"
            )
            .is_err()
        );
        let mut invalid = f["profile"].clone();
        invalid["readonly"] = Value::Bool(false);
        assert!(profile(&invalid).is_err());
    }
    #[test]
    fn corrupt_provenance_flags_context_missing_dense_dates_fail_closed() {
        let f = fixture();
        let original = &f["value"];
        let id = original["entity_id"].as_i64().unwrap();
        let uuid = profile(&f["profile"]).unwrap();
        let verify = |v: &Value| response(v, uuid, "Crew", id, "2026-12-31", "2027-01-02");
        for (key, value) in [
            ("publishable", serde_json::json!(true)),
            ("scope", serde_json::json!("Employee")),
            ("entity_id", serde_json::json!(0)),
            ("revision", serde_json::json!(-1)),
            ("database_identity", serde_json::json!("bad")),
            ("extra", Value::Null),
        ] {
            let mut v = original.clone();
            v[key] = value;
            assert!(verify(&v).is_err());
        }
        for (key, value) in [
            ("state", serde_json::json!("Passed")),
            ("recorded_state", Value::Null),
            ("revision", serde_json::json!(999)),
            ("review_status", serde_json::json!("Stale")),
            ("known_blocked", serde_json::json!(true)),
            ("source", serde_json::json!("NoDailyEvidence")),
            ("legacy_reviewed", serde_json::json!(false)),
            ("notes", serde_json::json!("x".repeat(2001))),
        ] {
            let mut v = original.clone();
            v["entries"][0][key] = value;
            assert!(verify(&v).is_err(), "{key}");
        }
        let mut v = original.clone();
        v["entries"].as_array_mut().unwrap().pop();
        assert!(verify(&v).is_err());
        let mut v = original.clone();
        v["entries"][1]["local_date"] = serde_json::json!("2026-12-31");
        assert!(verify(&v).is_err());
        let mut v = original.clone();
        v["entries"][0]["legacy_am"]["revision"] = serde_json::json!(999);
        assert!(verify(&v).is_err());
    }
}
