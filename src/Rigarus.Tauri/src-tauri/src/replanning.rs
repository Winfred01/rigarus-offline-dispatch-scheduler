//! Read-only chain wire contract. Never shares Apply/Restore journals or routes.
use serde_json::Value;
use sha2::{Digest, Sha256};

pub const INPUT_LIMIT: usize = 2_000_000;
pub const OUTPUT_LIMIT: usize = 4_000_000;
const ERROR: &str = "Invalid or oversized chain review. No Current or safe preview certified.";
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
fn text(v: &Value, max: usize) -> bool {
    v.as_str()
        .is_some_and(|s| s.chars().count() <= max && !s.contains('\0'))
}
fn id(v: &Value) -> bool {
    v.as_u64()
        .is_some_and(|n| n > 0 && n <= 9_007_199_254_740_991)
}
fn array(v: &Value, max: usize) -> Result<&Vec<Value>> {
    let rows = v.as_array().ok_or(ERROR)?;
    check(rows.len() <= max)?;
    Ok(rows)
}
fn hash(v: &Value, empty: bool) -> bool {
    v.as_str().is_some_and(|s| {
        (empty && s.is_empty())
            || (s.len() == 64
                && s.bytes()
                    .all(|b| b.is_ascii_digit() || (b'a'..=b'f').contains(&b)))
    })
}
fn uuid(v: &Value) -> bool {
    v.as_str().is_some_and(|s| {
        s.len() == 36
            && s.bytes().enumerate().all(|(i, b)| {
                if matches!(i, 8 | 13 | 18 | 23) {
                    b == b'-'
                } else {
                    b.is_ascii_digit() || (b'a'..=b'f').contains(&b)
                }
            })
    })
}
fn date(v: &Value) -> bool {
    let Some(s) = v.as_str() else { return false };
    if s.len() != 10
        || !s.bytes().enumerate().all(|(i, b)| {
            if i == 4 || i == 7 {
                b == b'-'
            } else {
                b.is_ascii_digit()
            }
        })
    {
        return false;
    }
    let y = s[..4].parse::<u32>().unwrap_or(0);
    let m = s[5..7].parse::<u32>().unwrap_or(0);
    let d = s[8..].parse::<u32>().unwrap_or(0);
    let last = match m {
        1 | 3 | 5 | 7 | 8 | 10 | 12 => 31,
        4 | 6 | 9 | 11 => 30,
        2 => {
            if y % 4 == 0 && (y % 100 != 0 || y % 400 == 0) {
                29
            } else {
                28
            }
        }
        _ => 0,
    };
    y > 0 && d > 0 && d <= last
}
fn flags(v: &Value) -> bool {
    v["format"] == "rigarus-chain-desktop-v2"
        && v["validation_status"] == "Pending"
        && v["applyable"] == false
        && v["publishable"] == false
}
fn strings(v: &Value) -> Result<()> {
    for s in array(v, 100_000)? {
        check(text(s, 4000))?;
    }
    Ok(())
}
// Shape/primitive checks run on every nested property, not merely HTTP status.
fn tree(v: &Value, depth: usize, units: &mut usize) -> Result<()> {
    *units += 1;
    check(depth <= 32 && *units <= 400_000)?;
    match v {
        Value::String(_) => check(text(v, 4000))?,
        Value::Number(n) => check(n.as_u64().is_some_and(|x| x <= 9_007_199_254_740_991))?,
        Value::Array(a) => {
            check(a.len() <= 100_000)?;
            for x in a {
                tree(x, depth + 1, units)?;
            }
        }
        Value::Object(o) => {
            check(o.len() <= 40)?;
            for (k, x) in o {
                check(
                    k.len() <= 100
                        && !matches!(
                            k.as_str(),
                            "source_scope" | "database_path" | "sql" | "raw_sources"
                        ),
                )?;
                if matches!(k.as_str(), "applyable" | "publishable") {
                    check(x == false)?;
                }
                if k == "validation_status" {
                    check(x == "Pending")?;
                }
                tree(x, depth + 1, units)?;
            }
        }
        _ => {}
    }
    Ok(())
}
pub fn path(action: &str, input: &Value) -> Result<&'static str> {
    check(input.to_string().len() <= INPUT_LIMIT)?;
    match action {
        "context" => {
            object(input, &[])?;
            Ok("/chain-preview/context")
        }
        "preview" => {
            query(input)?;
            Ok("/chain-preview/preview")
        }
        "freshness" => {
            object(input, &["review_id", "query", "input_fingerprint"])?;
            check(uuid(&input["review_id"]) && hash(&input["input_fingerprint"], false))?;
            query(&input["query"])?;
            Ok("/chain-preview/freshness")
        }
        _ => Err(ERROR.into()),
    }
}
fn query(v: &Value) -> Result<()> {
    check(
        v.is_object()
            && v["contract"] == "rigarus-synthetic-fs-calendar-days-v1"
            && uuid(&v["expected_database_identity"])
            && date(&v["start_date"])
            && date(&v["end_date"]),
    )?;
    check(!array(&v["nodes"], 64)?.is_empty())?;
    array(&v["edges"], 256)?;
    array(&v["replacements"], 512)?;
    check(matches!(
        v["order"].as_str(),
        Some("EarliestFinish" | "EarliestStart")
    ))?;
    tree(v, 0, &mut 0)
}
fn visit(v: &Value) -> Result<()> {
    for k in [
        "record_id",
        "work_item_id",
        "project_id",
        "crew_id",
        "revision",
    ] {
        check(id(&v[k]))?;
    }
    check(
        date(&v["local_date"])
            && v["staffing_configured"].is_boolean()
            && matches!(v["status"].as_str(), Some("Draft" | "Cancelled")),
    )?;
    check(matches!(
        v["record_kind"].as_str(),
        Some("FullDayDraft" | "LegacyHalfDay" | "Proposal")
    ))?;
    check(if v["record_kind"] == "LegacyHalfDay" {
        matches!(v["legacy_slot"].as_str(), Some("AM" | "PM"))
    } else {
        v["legacy_slot"].is_null()
    })?;
    for i in array(&v["employee_ids"], 100_000)? {
        check(id(i))?;
    }
    Ok(())
}
fn records(v: &Value) -> Result<()> {
    for r in array(v, 512)? {
        object(
            r,
            &[
                "record_kind",
                "record_id",
                "work_item_id",
                "project_id",
                "crew_id",
                "local_date",
                "revision",
                "status",
                "staffing_configured",
                "employee_ids",
                "legacy_slot",
                "notes",
                "rig",
            ],
        )?;
        visit(r)?;
        check(text(&r["notes"], 4000))?;
        if !r["rig"].is_null() {
            rig(&r["rig"])?;
        }
    }
    Ok(())
}
fn rig(v: &Value) -> Result<()> {
    object(
        v,
        &[
            "visit",
            "original_rig_id",
            "actual_rig_id",
            "operational_confirmed",
            "full_day_confirmed",
            "condition_revision",
            "allocation_revision",
            "context_stale",
            "recorded_date",
            "recorded_crew_id",
            "evidence_source",
            "recorded_work_item_id",
            "recorded_project_id",
        ],
    )?;
    if !v["visit"].is_null() {
        visit(&v["visit"])?;
    }
    for k in [
        "original_rig_id",
        "actual_rig_id",
        "recorded_crew_id",
        "recorded_work_item_id",
        "recorded_project_id",
    ] {
        check(v[k].is_null() || id(&v[k]))?;
    }
    for k in [
        "operational_confirmed",
        "full_day_confirmed",
        "context_stale",
    ] {
        check(v[k].is_boolean())?;
    }
    for k in ["condition_revision", "allocation_revision"] {
        check(v[k].as_u64().is_some())?;
    }
    check(
        (v["recorded_date"].is_null() || date(&v["recorded_date"]))
            && matches!(v["evidence_source"].as_str(), Some("Saved" | "Proposed")),
    )
}
pub fn response(action: &str, input: &Value, value: &Value) -> Result<()> {
    check(value.to_string().len() <= OUTPUT_LIMIT)?;
    if action == "context" {
        return content(action, input, value);
    }
    let mut body = value.clone();
    let response_hash = body
        .as_object_mut()
        .ok_or(ERROR)?
        .remove("response_fingerprint")
        .ok_or(ERROR)?;
    check(
        response_hash == canonical_hash(&body)
            && body["request_fingerprint"] == canonical_hash(input),
    )?;
    body.as_object_mut()
        .ok_or(ERROR)?
        .remove("request_fingerprint");
    content(action, input, &body)
}
fn canonical_hash(value: &Value) -> String {
    format!("{:x}", Sha256::digest(value.to_string().as_bytes()))
}
fn content(action: &str, input: &Value, v: &Value) -> Result<()> {
    check(v.to_string().len() <= OUTPUT_LIMIT && flags(v))?;
    tree(v, 0, &mut 0)?;
    if action == "context" {
        object(
            v,
            &[
                "format",
                "validation_status",
                "applyable",
                "publishable",
                "database_identity",
            ],
        )?;
        return check(uuid(&v["database_identity"]));
    }
    if action == "freshness" {
        object(
            v,
            &[
                "format",
                "validation_status",
                "applyable",
                "publishable",
                "review_id",
                "input_fingerprint",
                "status",
                "reason",
            ],
        )?;
        return check(
            v["review_id"] == input["review_id"]
                && v["input_fingerprint"] == input["input_fingerprint"]
                && matches!(v["status"].as_str(), Some("Current" | "Stale"))
                && text(&v["reason"], 4000),
        );
    }
    object(
        v,
        &[
            "format",
            "validation_status",
            "applyable",
            "publishable",
            "review_id",
            "database_identity",
            "input_fingerprint",
            "proposal_fingerprint",
            "freshness",
            "status",
            "order",
            "policy_status",
            "coverage_complete",
            "calculation_complete",
            "omitted_by_limit",
            "work_units",
            "affected_work_item_ids",
            "explicit_edges",
            "work_info",
            "locks",
            "saved_scope",
            "protected_assignments",
            "protected_rig_claims",
            "diagnostics",
            "options",
        ],
    )?;
    check(
        uuid(&v["review_id"])
            && v["database_identity"] == input["expected_database_identity"]
            && hash(&v["input_fingerprint"], false)
            && hash(&v["proposal_fingerprint"], true)
            && v["freshness"] == "Not checked"
            && v["order"] == input["order"]
            && matches!(
                v["status"].as_str(),
                Some("Pending" | "Blocked" | "Needs Review")
            ),
    )?;
    check(
        v["coverage_complete"].is_boolean()
            && v["calculation_complete"].is_boolean()
            && v["work_units"].as_u64().is_some()
            && v["omitted_by_limit"].as_u64().is_some(),
    )?;
    let affected = array(&v["affected_work_item_ids"], 64)?;
    check(
        affected
            .iter()
            .collect::<std::collections::HashSet<_>>()
            .len()
            == affected.len(),
    )?;
    for i in affected {
        check(
            id(i)
                && input["nodes"]
                    .as_array()
                    .unwrap()
                    .iter()
                    .any(|n| n["work_item_id"] == *i),
        )?;
    }
    records(&v["saved_scope"])?;
    records(&v["protected_assignments"])?;
    for r in array(&v["protected_rig_claims"], 512)? {
        rig(r)?;
    }
    let edges = array(&v["explicit_edges"], 256)?;
    check(edges.len() == array(&input["edges"], 256)?.len())?;
    for e in edges {
        object(e, &["predecessor", "successor", "kind", "lag", "lag_unit"])?;
        check(
            id(&e["predecessor"])
                && id(&e["successor"])
                && e["kind"] == "FinishToStart"
                && e["lag_unit"] == "CalendarDaysAfterFinish"
                && e["lag"].as_u64().is_some_and(|n| n <= 366)
                && input["edges"].as_array().unwrap().contains(e),
        )?;
    }
    let input_nodes = array(&input["nodes"], 64)?;
    check(
        array(&v["work_info"], 64)?.len() == input_nodes.len()
            && array(&v["locks"], 64)?.len() == input_nodes.len(),
    )?;
    for w in array(&v["work_info"], 64)? {
        object(
            w,
            &[
                "work_item_id",
                "project_id",
                "work_type",
                "required_crew_count",
                "estimated_half_days",
                "job_number",
                "site_id",
                "site_name",
            ],
        )?;
        check(
            id(&w["work_item_id"])
                && id(&w["project_id"])
                && id(&w["required_crew_count"])
                && id(&w["estimated_half_days"])
                && text(&w["work_type"], 100)
                && text(&w["job_number"], 200)
                && text(&w["site_id"], 200)
                && text(&w["site_name"], 200)
                && input_nodes.iter().any(|n| {
                    n["work_item_id"] == w["work_item_id"]
                        && n["expected_project_id"] == w["project_id"]
                }),
        )?;
    }
    for l in array(&v["locks"], 64)? {
        object(l, &["work_item_id", "observation"])?;
        check(id(&l["work_item_id"]))?;
        let o = &l["observation"];
        check(
            input_nodes
                .iter()
                .any(|n| n["work_item_id"] == l["work_item_id"] && n["locks"] == *o),
        )?;
        if !o.is_null() {
            object(
                o,
                &["confirmed", "start_date", "crew_id", "full_assignment"],
            )?;
            check(
                o["confirmed"].is_boolean()
                    && o["full_assignment"].is_boolean()
                    && (o["start_date"].is_null() || date(&o["start_date"]))
                    && (o["crew_id"].is_null() || id(&o["crew_id"])),
            )?;
        }
    }
    for d in array(&v["diagnostics"], 100_000)? {
        object(
            d,
            &[
                "work_item_id",
                "state",
                "reason",
                "local_date",
                "crew_id",
                "details",
            ],
        )?;
        check(
            matches!(
                d["state"].as_str(),
                Some("Blocked" | "Needs Review" | "Pending" | "Stale" | "Unsupported")
            ) && text(&d["reason"], 4000)
                && (d["work_item_id"].is_null() || id(&d["work_item_id"]))
                && (d["crew_id"].is_null() || id(&d["crew_id"]))
                && (d["local_date"].is_null() || date(&d["local_date"])),
        )?;
        strings(&d["details"])?;
    }
    for o in array(&v["options"], 3)? {
        object(
            o,
            &[
                "option_id",
                "start_date",
                "finish_date",
                "proposal_fingerprint",
                "validation_status",
                "applyable",
                "publishable",
                "plans",
            ],
        )?;
        check(
            id(&o["option_id"])
                && date(&o["start_date"])
                && date(&o["finish_date"])
                && hash(&o["proposal_fingerprint"], false),
        )?;
        let plans = array(&o["plans"], 64)?;
        check(plans.len() == affected.len())?;
        let mut plan_ids = std::collections::HashSet::new();
        for p in plans {
            object(
                p,
                &[
                    "work_item_id",
                    "project_id",
                    "original_crew_id",
                    "proposed_crew_id",
                    "confirmed_remaining_days",
                    "previous_confirmed_remaining_days",
                    "before",
                    "proposed",
                    "start_date",
                    "finish_date",
                    "dependency_reasons",
                    "skipped_dates",
                    "checks",
                ],
            )?;
            check(
                affected.contains(&p["work_item_id"])
                    && plan_ids.insert(p["work_item_id"].as_u64().ok_or(ERROR)?),
            )?;
            let n = input_nodes
                .iter()
                .find(|n| n["work_item_id"] == p["work_item_id"])
                .ok_or(ERROR)?;
            check(
                n["expected_project_id"] == p["project_id"]
                    && n["original_crew_id"] == p["original_crew_id"]
                    && n["remaining"]["days"] == p["confirmed_remaining_days"]
                    && n["previous_remaining"]["days"] == p["previous_confirmed_remaining_days"]
                    && n["choices"]
                        .as_array()
                        .is_some_and(|cs| cs.iter().any(|c| c["crew_id"] == p["proposed_crew_id"])),
            )?;
            check(
                id(&p["work_item_id"])
                    && id(&p["project_id"])
                    && id(&p["original_crew_id"])
                    && id(&p["proposed_crew_id"])
                    && id(&p["confirmed_remaining_days"])
                    && (p["previous_confirmed_remaining_days"].is_null()
                        || id(&p["previous_confirmed_remaining_days"]))
                    && date(&p["start_date"])
                    && date(&p["finish_date"]),
            )?;
            records(&p["before"])?;
            records(&p["proposed"])?;
            strings(&p["dependency_reasons"])?;
            for s in array(&p["skipped_dates"], 366)? {
                object(s, &["local_date", "reasons"])?;
                check(date(&s["local_date"]))?;
                strings(&s["reasons"])?;
            }
            for c in array(&p["checks"], 366)? {
                object(c, &["local_date", "checks"])?;
                check(date(&c["local_date"]))?;
                for x in array(&c["checks"], 100)? {
                    object(x, &["check", "state", "reasons"])?;
                    check(
                        text(&x["check"], 100)
                            && matches!(
                                x["state"].as_str(),
                                Some("Satisfied" | "Blocked" | "Pending")
                            ),
                    )?;
                    strings(&x["reasons"])?;
                }
            }
        }
    }
    Ok(())
}

#[cfg(test)]
mod tests {
    use super::*;
    use serde_json::json;
    #[test]
    fn paths_never_accept_writers_or_paths() {
        for a in ["apply", "restore", "publish", "../preview"] {
            assert!(path(a, &json!({})).is_err());
        }
        assert!(path("context", &json!({"path":"secret"})).is_err());
        assert_eq!(
            path("context", &json!({})).unwrap(),
            "/chain-preview/context"
        );
    }
    #[test]
    fn response_requires_exact_flags_identity_and_shape() {
        let v = json!({"format":"rigarus-chain-desktop-v2","validation_status":"Pending","applyable":false,"publishable":false,"database_identity":"994f49a4-f255-498c-986e-9317d9294cd5"});
        assert!(response("context", &json!({}), &v).is_ok());
        for (k, x) in [
            ("applyable", json!(true)),
            ("validation_status", json!("Passed")),
            ("database_identity", json!("bad")),
            ("extra", json!(0)),
        ] {
            let mut changed = v.clone();
            changed[k] = x;
            assert!(response("context", &json!({}), &changed).is_err());
        }
    }
    #[test]
    fn dates_and_recursive_budgets_fail_closed() {
        assert!(date(&json!("2028-02-29")));
        assert!(!date(&json!("2026-02-29")));
        assert!(!date(&json!("0000-01-01")));
        assert!(tree(&json!({"database_path":"hidden"}), 0, &mut 0).is_err());
        assert!(tree(&json!("x".repeat(4001)), 0, &mut 0).is_err());
    }
    #[test]
    fn real_python_projection_and_changed_nested_proof_fail_closed() {
        use std::{
            io::Read,
            process::{Command, Stdio},
            time::{Duration, Instant},
        };
        let backend =
            std::path::Path::new(env!("CARGO_MANIFEST_DIR")).join("../../Rigarus.Backend");
        let mut child = Command::new(backend.join(".venv/Scripts/python.exe"))
            .arg("tests/desktop_chain_fixture.py")
            .current_dir(&backend)
            .stdin(Stdio::null())
            .stdout(Stdio::piped())
            .stderr(Stdio::piped())
            .spawn()
            .unwrap();
        let stdout = child.stdout.take().unwrap();
        let stderr = child.stderr.take().unwrap();
        let output = std::thread::spawn(move || {
            let mut b = Vec::new();
            stdout
                .take((OUTPUT_LIMIT + 1) as u64)
                .read_to_end(&mut b)
                .unwrap();
            b
        });
        let errors = std::thread::spawn(move || {
            let mut b = Vec::new();
            stderr.take(128_000).read_to_end(&mut b).unwrap();
            b
        });
        let start = Instant::now();
        let status = loop {
            if let Some(s) = child.try_wait().unwrap() {
                break s;
            }
            if start.elapsed() > Duration::from_secs(45) {
                let _ = child.kill();
                let _ = child.wait();
                panic!("Synthetic chain contract exceeded45s");
            }
            std::thread::sleep(Duration::from_millis(20));
        };
        let bytes = output.join().unwrap();
        let err = errors.join().unwrap();
        assert!(status.success(), "{}", String::from_utf8_lossy(&err));
        assert!(bytes.len() <= OUTPUT_LIMIT);
        let wire: Value = serde_json::from_slice(&bytes).unwrap();
        let input = &wire["query"];
        let value = &wire["response"];
        path("preview", input).unwrap();
        response("preview", input, value).unwrap();
        for (pointer, x) in [
            ("/review_id", json!("00000000-0000-4000-8000-000000000002")),
            ("/input_fingerprint", json!("0".repeat(64))),
            ("/options/0/proposal_fingerprint", json!("0".repeat(64))),
            (
                "/options/0/plans/0/proposed/0/local_date",
                json!("2026-11-01"),
            ),
            (
                "/options/0/plans/0/proposed/0/employee_ids",
                json!([999999]),
            ),
            (
                "/options/0/plans/0/proposed/0/rig/actual_rig_id",
                json!(999999),
            ),
            ("/applyable", json!(true)),
            (
                "/database_identity",
                json!("994f49a4-f255-498c-986e-9317d9294cd5"),
            ),
            ("/options/0/plans/0/proposed/0/record_id", json!(false)),
            (
                "/options/0/plans/0/checks/0/checks/0/state",
                json!("Passed"),
            ),
            ("/options/0/publishable", json!(true)),
        ] {
            let mut bad = value.clone();
            *bad.pointer_mut(pointer).unwrap() = x;
            assert!(response("preview", input, &bad).is_err(), "{pointer}");
        }
        let mut bad = value.clone();
        bad["options"][0]["plans"].as_array_mut().unwrap().pop();
        assert!(response("preview", input, &bad).is_err());
    }
    #[test]
    fn freshness_seal_binds_original_request_and_each_field() {
        let input = json!({"review_id":"00000000-0000-4000-8000-000000000002","input_fingerprint":"a".repeat(64)});
        let mut v = json!({"format":"rigarus-chain-desktop-v2","validation_status":"Pending","applyable":false,"publishable":false,"review_id":input["review_id"],"input_fingerprint":input["input_fingerprint"],"status":"Current","reason":"MATCHED","request_fingerprint":canonical_hash(&input)});
        v["response_fingerprint"] = json!(canonical_hash(&v));
        response("freshness", &input, &v).unwrap();
        for key in [
            "review_id",
            "input_fingerprint",
            "request_fingerprint",
            "response_fingerprint",
            "status",
        ] {
            let mut bad = v.clone();
            bad[key] = json!("wrong");
            assert!(response("freshness", &input, &bad).is_err());
        }
        let wrong = json!({"review_id":"00000000-0000-4000-8000-000000000003","input_fingerprint":"a".repeat(64)});
        assert!(response("freshness", &wrong, &v).is_err());
    }
    #[test]
    fn oversized_wire_is_rejected_before_content() {
        assert!(
            response(
                "preview",
                &json!({}),
                &json!({"padding":"x".repeat(OUTPUT_LIMIT)})
            )
            .is_err()
        );
    }
}
