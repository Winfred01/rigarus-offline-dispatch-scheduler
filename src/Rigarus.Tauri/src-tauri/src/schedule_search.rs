//! Search metadata only. Opening still rereads the typed Workbench target.
use serde_json::Value;
pub const LIMIT: usize = 1_048_576;
pub fn query(term: &str) -> Result<(), String> {
    if term.chars().count() > 160 || term.contains('\0') {
        Err("Use a search query of at most160 characters without NUL.".into())
    } else {
        Ok(())
    }
}
pub fn validate(v: &Value, identity: &str, term: &str) -> Result<(), String> {
    let fail = "Saved schedule search has incomplete or mismatched metadata. Reload search.";
    let shape = |v: &Value, keys: &[&str]| {
        v.as_object()
            .is_some_and(|o| o.len() == keys.len() && keys.iter().all(|k| o.contains_key(*k)))
    };
    if !shape(
        v,
        &[
            "format",
            "database_identity",
            "term",
            "records",
            "has_more",
            "readonly",
            "validation_status",
            "applyable",
            "publishable",
        ],
    ) || v["format"] != "rigarus-schedule-search-v1"
        || v["database_identity"] != identity
        || v["term"] != term
        || v["readonly"] != true
        || v["validation_status"] != "Pending"
        || v["applyable"] != false
        || v["publishable"] != false
        || !v["has_more"].is_boolean()
    {
        return Err(fail.into());
    }
    let rows = v["records"].as_array().ok_or(fail)?;
    if rows.len() > 200 || (v["has_more"] == true && rows.len() != 200) {
        return Err(fail.into());
    }
    let mut seen = std::collections::HashSet::new();
    for r in rows {
        if !shape(
            r,
            &[
                "record_kind",
                "id",
                "revision",
                "work_item_id",
                "project_id",
                "crew_id",
                "crew_name",
                "local_date",
                "slot",
                "job_number",
                "site_id",
                "site_name",
                "work_type",
                "notes",
            ],
        ) || !["FullDayDraft", "LegacyHalfDay"]
            .iter()
            .any(|k| r["record_kind"] == *k)
            || ["id", "revision", "work_item_id", "project_id", "crew_id"]
                .iter()
                .any(|k| {
                    !r[k]
                        .as_u64()
                        .is_some_and(|n| n > 0 && n <= 9_007_199_254_740_991)
                })
            || [
                "crew_name",
                "job_number",
                "site_id",
                "site_name",
                "work_type",
                "notes",
            ]
            .iter()
            .any(|k| {
                !r[k]
                    .as_str()
                    .is_some_and(|s| s.chars().count() <= 2000 && !s.contains('\0'))
            })
        {
            return Err(fail.into());
        }
        let d = r["local_date"].as_str().ok_or(fail)?;
        crate::daily_evidence::path("Crew", 1, d, d).map_err(|_| fail.to_string())?;
        if (r["record_kind"] == "FullDayDraft" && !r["slot"].is_null())
            || (r["record_kind"] == "LegacyHalfDay" && r["slot"] != "AM" && r["slot"] != "PM")
            || !seen.insert((
                r["record_kind"].as_str().unwrap(),
                r["id"].as_u64().unwrap(),
            ))
        {
            return Err(fail.into());
        }
    }
    Ok(())
}

#[cfg(test)]
mod tests {
    use super::*;
    fn wire() -> Value {
        use std::process::{Command, Stdio};
        use std::time::{Duration, Instant};
        let backend =
            std::path::Path::new(env!("CARGO_MANIFEST_DIR")).join("../../Rigarus.Backend");
        let mut child = Command::new(backend.join(".venv/Scripts/python.exe"))
            .arg("tests/search_fixture.py")
            .current_dir(&backend)
            .stdout(Stdio::piped())
            .spawn()
            .unwrap();
        let deadline = Instant::now() + Duration::from_secs(45);
        while child.try_wait().unwrap().is_none() {
            if Instant::now() >= deadline {
                let _ = child.kill();
                panic!("Synthetic search wire timed out");
            }
            std::thread::sleep(Duration::from_millis(50));
        }
        let output = child.wait_with_output().unwrap();
        assert!(output.status.success());
        assert!(output.stdout.len() <= LIMIT);
        serde_json::from_slice(&output.stdout).unwrap()
    }
    #[test]
    fn real_python_search_and_mutated_identity_metadata_flags_fail_closed() {
        let v = wire();
        let id = v["database_identity"].as_str().unwrap();
        validate(&v, id, "").unwrap();
        for (key, bad) in [
            ("term", serde_json::json!("old")),
            ("database_identity", serde_json::json!("wrong")),
            ("readonly", serde_json::json!(false)),
            ("publishable", serde_json::json!(true)),
            ("validation_status", serde_json::json!("Passed")),
        ] {
            let mut x = v.clone();
            x[key] = bad;
            assert!(validate(&x, id, "").is_err());
        }
        for (key, bad) in [
            ("slot", serde_json::json!("AM")),
            ("revision", serde_json::json!(0)),
            ("local_date", serde_json::json!("2028-02-30")),
            ("record_kind", serde_json::json!("Proposal")),
            ("notes", serde_json::json!(null)),
        ] {
            let mut x = v.clone();
            x["records"][0][key] = bad;
            assert!(validate(&x, id, "").is_err());
        }
        let mut x = v.clone();
        x["records"][1] = x["records"][0].clone();
        assert!(validate(&x, id, "").is_err());
        let mut x = v.clone();
        x["records"][0].as_object_mut().unwrap().remove("crew_id");
        assert!(validate(&x, id, "").is_err());
    }
    #[test]
    fn query_and_response_work_are_bounded() {
        assert!(query(&"x".repeat(161)).is_err());
        assert!(query("a\0b").is_err());
        query("Synthetic 日历").unwrap();
        let v = wire();
        let id = v["database_identity"].as_str().unwrap();
        let mut x = v.clone();
        x["records"] = serde_json::json!(vec![v["records"][0].clone(); 201]);
        assert!(validate(&x, id, "").is_err());
        let mut x = v.clone();
        x["has_more"] = serde_json::json!(true);
        assert!(validate(&x, id, "").is_err());
    }
}
