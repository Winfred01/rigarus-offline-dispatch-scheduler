//! One synthetic FullDayCreate path. Never migration or Store attestation.
use serde::{Deserialize, Serialize};
use serde_json::{Value, json};
use sha2::{Digest, Sha256};
use std::{
    collections::BTreeMap,
    fs::{self, File, OpenOptions},
    io::{Read, Write},
    os::windows::{
        fs::{MetadataExt, OpenOptionsExt},
        io::AsRawHandle,
    },
    path::{Path, PathBuf},
    sync::{Mutex, OnceLock},
    time::{Duration, Instant, SystemTime, UNIX_EPOCH},
};

pub const WIRE_LIMIT: usize = 64_000;
pub const PROOF_LIMIT: usize = 1_048_576;
const INTENT_LIMIT: usize = 262_144;
const ERROR: &str = "C2B Blocked: preserve the original request and files; no retry or cleanup.";
static INSTANCE: OnceLock<String> = OnceLock::new();

pub fn new_id() -> String {
    let mut b = [0u8; 16];
    getrandom::fill(&mut b).expect("Native instance entropy is unavailable");
    b[6] = (b[6] & 15) | 64;
    b[8] = (b[8] & 63) | 128;
    let h: String = b.iter().map(|v| format!("{v:02x}")).collect();
    format!(
        "{}-{}-{}-{}-{}",
        &h[..8],
        &h[8..12],
        &h[12..16],
        &h[16..20],
        &h[20..]
    )
}
pub fn instance() -> &'static str {
    INSTANCE.get_or_init(new_id)
}
pub fn enabled() -> bool {
    std::env::var("RIGARUS_C2B_TEST").as_deref() == Ok("1")
}
fn check(ok: bool) -> Result<(), String> {
    if ok { Ok(()) } else { Err(ERROR.into()) }
}
fn sha(bytes: &[u8]) -> String {
    format!("{:x}", Sha256::digest(bytes))
}
fn encoded(v: &impl Serialize) -> Result<Vec<u8>, String> {
    serde_json::to_vec(v).map_err(|_| ERROR.into())
}
fn stamp() -> u64 {
    SystemTime::now()
        .duration_since(UNIX_EPOCH)
        .unwrap_or_default()
        .as_millis() as u64
}
fn uuid(s: &str) -> bool {
    s.len() == 36
        && s.bytes().enumerate().all(|(i, b)| {
            if [8, 13, 18, 23].contains(&i) {
                b == b'-'
            } else {
                b.is_ascii_digit() || (b'a'..=b'f').contains(&b)
            }
        })
}
fn identity(v: &Value) -> Result<&str, String> {
    v.as_str().filter(|s| uuid(s)).ok_or(ERROR.into())
}
fn positive(v: &Value) -> bool {
    v.as_u64()
        .is_some_and(|n| n > 0 && n <= 9_007_199_254_740_991)
}
fn local_date(v: &Value) -> bool {
    let Some(s) = v.as_str() else {
        return false;
    };
    if s.len() != 10 || !s.is_ascii() || &s[4..5] != "-" || &s[7..8] != "-" {
        return false;
    }
    let (Ok(y), Ok(m), Ok(d)) = (
        s[..4].parse::<u32>(),
        s[5..7].parse::<u32>(),
        s[8..].parse::<u32>(),
    ) else {
        return false;
    };
    let leap = y % 4 == 0 && (y % 100 != 0 || y % 400 == 0);
    let days = match m {
        1 | 3 | 5 | 7 | 8 | 10 | 12 => 31,
        4 | 6 | 9 | 11 => 30,
        2 => {
            if leap {
                29
            } else {
                28
            }
        }
        _ => 0,
    };
    y >= 1 && d >= 1 && d <= days
}
pub fn validate_create(r: &Value, profile: &str) -> Result<(), String> {
    check(r.is_object() && encoded(r)?.len() <= WIRE_LIMIT)?;
    let keys = [
        "profile_id",
        "request_id",
        "action",
        "work_item_id",
        "expected_project_id",
        "crew_id",
        "local_date",
        "notes",
        "employee_ids",
        "staffing_confirmed",
    ];
    check(
        r.as_object()
            .unwrap()
            .keys()
            .all(|k| keys.contains(&k.as_str())),
    )?;
    check(r["profile_id"] == profile && r["action"] == "Create" && uuid(profile))?;
    identity(&r["request_id"])?;
    check(
        positive(&r["work_item_id"])
            && positive(&r["expected_project_id"])
            && positive(&r["crew_id"])
            && local_date(&r["local_date"]),
    )?;
    if let Some(n) = r.get("notes") {
        check(
            n.as_str()
                .is_some_and(|s| s.chars().count() <= 2000 && !s.contains('\0')),
        )?;
    }
    if let Some(b) = r.get("staffing_confirmed") {
        check(b.is_boolean())?;
    }
    if let Some(ids) = r.get("employee_ids").filter(|v| !v.is_null()) {
        let a = ids.as_array().ok_or(ERROR)?;
        check(a.len() <= 1000 && a.iter().all(positive))?;
        let mut sorted: Vec<_> = a.iter().map(|v| v.as_u64().unwrap()).collect();
        sorted.sort();
        sorted.dedup();
        check(sorted.len() == a.len())?;
    }
    Ok(())
}
fn normalized(r: &Value) -> Value {
    let mut n = r.clone();
    let o = n.as_object_mut().unwrap();
    o.entry("notes").or_insert(json!(""));
    o.entry("employee_ids").or_insert(Value::Null);
    o.entry("staffing_confirmed").or_insert(json!(false));
    o.insert("id".into(), Value::Null);
    o.insert("expected_revision".into(), Value::Null);
    n
}

// Bounded recursive deserialization rejects duplicate keys instead of silently replacing them.
struct Seed(usize);
impl<'de> serde::de::DeserializeSeed<'de> for Seed {
    type Value = Value;
    fn deserialize<D: serde::Deserializer<'de>>(self, d: D) -> Result<Value, D::Error> {
        if self.0 > 16 {
            return Err(serde::de::Error::custom("C2B JSON depth"));
        }
        d.deserialize_any(self)
    }
}
impl<'de> serde::de::Visitor<'de> for Seed {
    type Value = Value;
    fn expecting(&self, f: &mut std::fmt::Formatter) -> std::fmt::Result {
        f.write_str("bounded unique JSON")
    }
    fn visit_bool<E: serde::de::Error>(self, v: bool) -> Result<Value, E> {
        Ok(json!(v))
    }
    fn visit_i64<E: serde::de::Error>(self, v: i64) -> Result<Value, E> {
        Ok(json!(v))
    }
    fn visit_u64<E: serde::de::Error>(self, v: u64) -> Result<Value, E> {
        Ok(json!(v))
    }
    fn visit_f64<E: serde::de::Error>(self, v: f64) -> Result<Value, E> {
        serde_json::Number::from_f64(v)
            .map(Value::Number)
            .ok_or(E::custom("number"))
    }
    fn visit_str<E: serde::de::Error>(self, v: &str) -> Result<Value, E> {
        Ok(json!(v))
    }
    fn visit_string<E: serde::de::Error>(self, v: String) -> Result<Value, E> {
        Ok(json!(v))
    }
    fn visit_unit<E: serde::de::Error>(self) -> Result<Value, E> {
        Ok(Value::Null)
    }
    fn visit_none<E: serde::de::Error>(self) -> Result<Value, E> {
        Ok(Value::Null)
    }
    fn visit_seq<A: serde::de::SeqAccess<'de>>(self, mut a: A) -> Result<Value, A::Error> {
        let mut v = Vec::new();
        while let Some(x) = a.next_element_seed(Seed(self.0 + 1))? {
            if v.len() >= 10000 {
                return Err(serde::de::Error::custom("array limit"));
            }
            v.push(x);
        }
        Ok(Value::Array(v))
    }
    fn visit_map<A: serde::de::MapAccess<'de>>(self, mut a: A) -> Result<Value, A::Error> {
        let mut v = serde_json::Map::new();
        while let Some(k) = a.next_key::<String>()? {
            if v.len() >= 128 || v.contains_key(&k) {
                return Err(serde::de::Error::custom("duplicate/oversized object"));
            }
            v.insert(k, a.next_value_seed(Seed(self.0 + 1))?);
        }
        Ok(Value::Object(v))
    }
}
pub fn parse(raw: &[u8], limit: usize) -> Result<Value, String> {
    use serde::de::DeserializeSeed;
    check(raw.len() <= limit)?;
    let mut d = serde_json::Deserializer::from_slice(raw);
    let v = Seed(0).deserialize(&mut d).map_err(|_| ERROR)?;
    d.end().map_err(|_| ERROR)?;
    Ok(v)
}

#[derive(Clone, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
struct Marker {
    format: String,
    synthetic_only: bool,
    profile_id: String,
    fixture_id: String,
}
#[derive(Clone, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
struct Intent {
    format: String,
    operation: String,
    profile_id: String,
    fixture_id: String,
    native_instance: String,
    native_session: String,
    generation: u64,
    schema_version: u32,
    application_version: String,
    build_commit: String,
    database_identity: String,
    created_unix_ms: u64,
    request: Value,
    field_names: Vec<String>,
    payload_sha256: String,
}
#[derive(Clone, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
struct Attempt {
    format: String,
    intent_sha256: String,
    native_session: String,
    generation: u64,
    attempt: u32,
}
#[derive(Clone, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
struct Terminal {
    format: String,
    intent_sha256: String,
    proof: Value,
}

#[repr(C)]
#[derive(Default)]
struct FileInfo {
    attributes: u32,
    times: [u32; 6],
    volume: u32,
    size_high: u32,
    size_low: u32,
    links: u32,
    index_high: u32,
    index_low: u32,
}
#[link(name = "kernel32")]
unsafe extern "system" {
    fn GetFileInformationByHandle(h: *mut std::ffi::c_void, info: *mut FileInfo) -> i32;
}
fn file_identity(f: &File) -> Result<String, String> {
    let mut i = FileInfo::default();
    check(unsafe { GetFileInformationByHandle(f.as_raw_handle(), &mut i) } != 0)?;
    Ok(format!(
        "{:08x}:{:08x}{:08x}",
        i.volume, i.index_high, i.index_low
    ))
}
fn pin(path: &Path, dir: bool) -> Result<File, String> {
    let m = fs::symlink_metadata(path).map_err(|_| ERROR)?;
    check(m.file_attributes() & 0x400 == 0 && m.is_dir() == dir)?;
    let f = OpenOptions::new()
        .read(true)
        .share_mode(if dir { 3 } else { 1 })
        .custom_flags(0x0020_0000 | if dir { 0x0200_0000 } else { 0 })
        .open(path)
        .map_err(|_| ERROR)?;
    let observed = f.metadata().map_err(|_| ERROR)?;
    check(observed.file_attributes() & 0x400 == 0 && observed.is_dir() == dir)?;
    Ok(f)
}
fn read(path: &Path, limit: usize) -> Result<Value, String> {
    let mut f = pin(path, false)?;
    let mut b = Vec::new();
    Read::by_ref(&mut f)
        .take((limit + 1) as u64)
        .read_to_end(&mut b)
        .map_err(|_| ERROR)?;
    parse(&b, limit)
}
fn write_new(path: &Path, v: &impl Serialize, limit: usize) -> Result<(), String> {
    write_synced(path, v, limit, File::sync_all)
}
fn write_synced(
    path: &Path,
    v: &impl Serialize,
    limit: usize,
    sync: fn(&File) -> std::io::Result<()>,
) -> Result<(), String> {
    let b = encoded(v)?;
    check(b.len() <= limit)?;
    let mut f = OpenOptions::new()
        .write(true)
        .read(true)
        .create_new(true)
        .share_mode(1)
        .open(path)
        .map_err(|_| ERROR)?;
    f.write_all(&b).and_then(|_| sync(&f)).map_err(|_| ERROR)?;
    // Same handle readback cannot be substituted by another file.
    use std::io::{Seek, SeekFrom};
    f.seek(SeekFrom::Start(0)).map_err(|_| ERROR)?;
    let mut observed = Vec::new();
    f.take((limit + 1) as u64)
        .read_to_end(&mut observed)
        .map_err(|_| ERROR)?;
    check(observed == b && parse(&observed, limit)? == serde_json::to_value(v).map_err(|_| ERROR)?)
}

#[derive(Clone)]
struct Entry {
    intent: Intent,
    digest: String,
    state: &'static str,
    server: Option<String>,
    evidence_conflict: bool,
    deadline: Option<Instant>,
    claimed: bool,
}
struct State {
    phase: &'static str,
    generation: u64,
    entries: BTreeMap<String, Entry>,
    active: Option<String>,
    posts: u64,
    observed_submit_posts: Option<u64>,
    freeze_requested: bool,
}
pub struct Coordinator {
    folder: PathBuf,
    profile: String,
    fixture: String,
    session: String,
    instance: String,
    db_identity: String,
    _pins: Vec<File>,
    _guard: File,
    state: Mutex<State>,
}
impl Coordinator {
    pub fn open(root: &Path, profile: &str, native_instance: &str) -> Result<Self, String> {
        check(
            uuid(profile)
                && uuid(native_instance)
                && root.is_absolute()
                && !root.to_string_lossy().starts_with("\\\\"),
        )?;
        check(
            !root
                .components()
                .any(|c| matches!(c, std::path::Component::ParentDir)),
        )?;
        let mut pins = Vec::new();
        for p in root.ancestors().collect::<Vec<_>>().into_iter().rev() {
            pins.push(pin(p, true)?);
        }
        pins.push(pin(&root.join("data"), true)?);
        let marker_file = pin(&root.join("c2b-scope.json"), false)?;
        let marker: Marker =
            serde_json::from_value(read(&root.join("c2b-scope.json"), 4096)?).map_err(|_| ERROR)?;
        check(
            marker.format == "rigarus-c2b-scope-v1"
                && marker.synthetic_only
                && marker.profile_id == profile
                && uuid(&marker.fixture_id),
        )?;
        pins.push(marker_file);
        // Presence-only refusal in this task-owned root; never inspect/retire old recovery files.
        for relative in [
            "data/draft-recovery",
            "db-recovery",
            "compatibility",
            "attachments",
        ] {
            check(
                matches!(fs::symlink_metadata(root.join(relative)),Err(e) if e.kind()==std::io::ErrorKind::NotFound),
            )?;
        }
        // Database remains writable by SQLite, but cannot be renamed underneath the scope.
        let db = OpenOptions::new()
            .read(true)
            .share_mode(3)
            .custom_flags(0x0020_0000)
            .open(root.join("data/rigarus.db"))
            .map_err(|_| ERROR)?;
        check(db.metadata().map_err(|_| ERROR)?.file_attributes() & 0x400 == 0)?;
        let db_identity = file_identity(&db)?;
        pins.push(db);
        let base = root.join("c2b-full-day");
        if !base.exists() {
            fs::create_dir(&base).map_err(|_| ERROR)?;
        }
        pins.push(pin(&base, true)?);
        let folder = base.join(profile);
        if !folder.exists() {
            fs::create_dir(&folder).map_err(|_| ERROR)?;
        }
        pins.push(pin(&folder, true)?);
        let siblings = fs::read_dir(&base)
            .map_err(|_| ERROR)?
            .collect::<Result<Vec<_>, _>>()
            .map_err(|_| ERROR)?;
        check(siblings.len() == 1 && siblings[0].file_name() == std::ffi::OsStr::new(profile))?;
        let guard = OpenOptions::new()
            .read(true)
            .write(true)
            .create(true)
            .truncate(false)
            .share_mode(0)
            .custom_flags(0x0020_0000)
            .open(folder.join("guard.lock"))
            .map_err(|_| ERROR)?;
        let guard_meta = guard.metadata().map_err(|_| ERROR)?;
        check(
            guard_meta.is_file()
                && guard_meta.file_attributes() & 0x400 == 0
                && guard_meta.len() == 0,
        )?;
        let mut this = Self {
            folder,
            profile: profile.into(),
            fixture: marker.fixture_id,
            session: new_id(),
            instance: native_instance.into(),
            db_identity,
            _pins: pins,
            _guard: guard,
            state: Mutex::new(State {
                phase: "Running",
                generation: 1,
                entries: BTreeMap::new(),
                active: None,
                posts: 0,
                observed_submit_posts: None,
                freeze_requested: false,
            }),
        };
        this.load()?;
        Ok(this)
    }
    fn load(&mut self) -> Result<(), String> {
        let mut entries = BTreeMap::new();
        for d in fs::read_dir(&self.folder).map_err(|_| ERROR)? {
            let d = d.map_err(|_| ERROR)?;
            let id = d.file_name().into_string().map_err(|_| ERROR)?;
            if id == "guard.lock" {
                continue;
            }
            check(uuid(&id) && entries.len() < 16)?;
            let _dir = pin(&d.path(), true)?;
            let names = fs::read_dir(d.path())
                .map_err(|_| ERROR)?
                .map(|x| x.map(|e| e.file_name()))
                .collect::<Result<Vec<_>, _>>()
                .map_err(|_| ERROR)?;
            check(
                names.len() <= 3
                    && names.iter().all(|n| {
                        ["intent.json", "dispatch-attempt.json", "terminal.json"]
                            .iter()
                            .any(|s| n == std::ffi::OsStr::new(s))
                    }),
            )?;
            let raw = read(&d.path().join("intent.json"), INTENT_LIMIT)?;
            let intent: Intent = serde_json::from_value(raw.clone()).map_err(|_| ERROR)?;
            self.validate_intent(&intent, &id)?;
            let digest = sha(&encoded(&raw)?);
            let attempted = d.path().join("dispatch-attempt.json").exists();
            if attempted {
                let a: Attempt =
                    serde_json::from_value(read(&d.path().join("dispatch-attempt.json"), 4096)?)
                        .map_err(|_| ERROR)?;
                check(
                    a.format == "rigarus-c2b-attempt-v1"
                        && a.intent_sha256 == digest
                        && a.native_session == intent.native_session
                        && a.generation == intent.generation
                        && a.attempt == 1,
                )?;
            }
            let mut entry = Entry {
                intent,
                digest,
                state: "Unknown",
                server: None,
                evidence_conflict: false,
                deadline: None,
                claimed: attempted,
            };
            if d.path().join("terminal.json").exists() {
                let t: Terminal =
                    serde_json::from_value(read(&d.path().join("terminal.json"), PROOF_LIMIT)?)
                        .map_err(|_| ERROR)?;
                check(t.format == "rigarus-c2b-terminal-v1" && t.intent_sha256 == entry.digest)?;
                let (outcome, _) = validate_proof(&entry.intent.request, &t.proof, &self.profile)?;
                check(matches!(outcome.as_str(), "Committed" | "Rejected"))?;
                // A new process must independently query the authoritative receipt again.
                entry.server = Some(outcome);
            }
            entries.insert(id, entry);
        }
        let s = self.state.get_mut().map_err(|_| ERROR)?;
        if entries.values().any(|e| e.state != "TerminalConfirmed") {
            s.phase = "Blocked";
        }
        s.entries = entries;
        Ok(())
    }
    fn validate_intent(&self, i: &Intent, id: &str) -> Result<(), String> {
        validate_create(&i.request, &self.profile)?;
        let fields: Vec<String> = i.request.as_object().unwrap().keys().cloned().collect();
        check(
            i.format == "rigarus-c2b-full-day-intent-v1"
                && i.operation == "FullDayCreate"
                && i.profile_id == self.profile
                && i.fixture_id == self.fixture
                && i.database_identity == self.db_identity
                && i.request["request_id"] == id
                && uuid(&i.native_instance)
                && uuid(&i.native_session)
                && i.generation > 0
                && i.schema_version == 21
                && i.application_version == env!("CARGO_PKG_VERSION")
                && i.build_commit == option_env!("GITHUB_SHA").unwrap_or("local-unqualified")
                && i.payload_sha256 == sha(&encoded(&i.request)?)
                && fields == i.field_names,
        )
    }
    pub fn status(&self) -> Result<Value, String> {
        let s = self.state.lock().map_err(|_| ERROR)?;
        let requests:Vec<_>=s.entries.iter().map(|(id,e)|json!({"request_id":id,"request":e.intent.request,"request_state":e.state,"server_outcome":e.server,"evidence_conflict":e.evidence_conflict,"dispatch_claimed":e.claimed,"origin_session":e.intent.native_session})).collect();
        Ok(
            json!({"enabled":true,"profile_id":self.profile,"native_instance":self.instance,"native_session":self.session,"generation":s.generation,"phase":s.phase,"requests":requests,"dispatch_claims":s.posts,"observed_submit_posts":s.observed_submit_posts,
            "scope":"FullDayCreateOnly","store_state":"Unsupported","migration_allowed":false,"preparation_allowed":false,"verified_quiescent":false}),
        )
    }
    pub fn freeze(&self) -> Result<Value, String> {
        {
            let mut s = self.state.lock().map_err(|_| ERROR)?;
            if !s.freeze_requested {
                s.generation += 1;
                s.freeze_requested = true;
                if s.phase == "Running" {
                    s.phase = "FreezeRequested";
                }
            }
            if s.phase == "FreezeRequested"
                && s.entries.values().all(|e| e.state == "TerminalConfirmed")
            {
                s.phase = "Frozen";
            }
        }
        self.status()
    }
    pub fn register(
        &self,
        request: &Value,
        session: &str,
        generation: u64,
    ) -> Result<bool, String> {
        validate_create(request, &self.profile)?;
        let id = identity(&request["request_id"])?;
        let intent = Intent {
            format: "rigarus-c2b-full-day-intent-v1".into(),
            operation: "FullDayCreate".into(),
            profile_id: self.profile.clone(),
            fixture_id: self.fixture.clone(),
            native_instance: self.instance.clone(),
            native_session: self.session.clone(),
            generation,
            schema_version: 21,
            application_version: env!("CARGO_PKG_VERSION").into(),
            build_commit: option_env!("GITHUB_SHA")
                .unwrap_or("local-unqualified")
                .into(),
            database_identity: self.db_identity.clone(),
            created_unix_ms: stamp(),
            request: request.clone(),
            field_names: request.as_object().unwrap().keys().cloned().collect(),
            payload_sha256: sha(&encoded(request)?),
        };
        let digest = sha(&encoded(
            &serde_json::to_value(&intent).map_err(|_| ERROR)?,
        )?);
        {
            let mut s = self.state.lock().map_err(|_| ERROR)?;
            check(session == self.session && generation == s.generation)?;
            if let Some(old) = s.entries.get(id) {
                check(old.intent.request == *request)?;
                return Ok(false);
            }
            check(
                s.phase == "Running"
                    && s.active.is_none()
                    && s.entries.len() < 16
                    && session == self.session
                    && generation == s.generation
                    && s.entries.values().all(|e| e.state == "TerminalConfirmed"),
            )?;
            s.active = Some(id.into());
            s.entries.insert(
                id.into(),
                Entry {
                    intent: intent.clone(),
                    digest,
                    state: "Registering",
                    server: None,
                    evidence_conflict: false,
                    deadline: Some(Instant::now() + Duration::from_secs(150)),
                    claimed: false,
                },
            );
        }
        let folder = self.folder.join(id);
        let result = (|| {
            fs::create_dir(&folder).map_err(|_| ERROR)?;
            let _dir = pin(&folder, true)?;
            write_new(&folder.join("intent.json"), &intent, INTENT_LIMIT)
        })();
        let mut s = self.state.lock().map_err(|_| ERROR)?;
        s.entries.get_mut(id).unwrap().state = if result.is_ok() {
            "DurableQueued"
        } else {
            "Blocked"
        };
        if result.is_err() {
            s.phase = "Blocked";
        }
        result?;
        Ok(true)
    }
    pub fn original(&self, id: &str) -> Result<Value, String> {
        let s = self.state.lock().map_err(|_| ERROR)?;
        Ok(s.entries.get(id).ok_or(ERROR)?.intent.request.clone())
    }
    // Caller holds the actual existing sidecar slot. Disk I/O never holds state lock.
    pub fn claim(&self, id: &str) -> Result<bool, String> {
        let result = self.claim_inner(id, || {});
        if result.is_err() {
            self.unknown(id, true, None)?;
        }
        result
    }
    fn claim_inner(&self, id: &str, after_attempt: impl FnOnce()) -> Result<bool, String> {
        let entry = {
            let s = self.state.lock().map_err(|_| ERROR)?;
            let e = s.entries.get(id).ok_or(ERROR)?;
            if s.phase != "Running"
                || e.state != "DurableQueued"
                || e.intent.native_session != self.session
                || e.deadline.is_none_or(|d| Instant::now() >= d)
            {
                return Ok(false);
            }
            e.clone()
        };
        let folder = self.folder.join(id);
        let _dir = pin(&folder, true)?;
        let members = fs::read_dir(&folder)
            .map_err(|_| ERROR)?
            .collect::<Result<Vec<_>, _>>()
            .map_err(|_| ERROR)?;
        check(members.len() == 1 && members[0].file_name() == std::ffi::OsStr::new("intent.json"))?;
        let actual: Intent =
            serde_json::from_value(read(&folder.join("intent.json"), INTENT_LIMIT)?)
                .map_err(|_| ERROR)?;
        self.validate_intent(&actual, id)?;
        check(
            sha(&encoded(
                &serde_json::to_value(&actual).map_err(|_| ERROR)?,
            )?) == entry.digest,
        )?;
        let a = Attempt {
            format: "rigarus-c2b-attempt-v1".into(),
            intent_sha256: entry.digest,
            native_session: self.session.clone(),
            generation: entry.intent.generation,
            attempt: 1,
        };
        if let Err(e) = write_new(&folder.join("dispatch-attempt.json"), &a, 4096) {
            self.unknown(id, true, None)?;
            return Err(e);
        }
        after_attempt();
        let mut s = self.state.lock().map_err(|_| ERROR)?;
        if s.phase != "Running"
            || s.generation != entry.intent.generation
            || entry.deadline.is_none_or(|d| Instant::now() >= d)
        {
            return Ok(false);
        }
        let e = s.entries.get_mut(id).ok_or(ERROR)?;
        check(e.state == "DurableQueued" && !e.claimed)?;
        e.state = "InFlight";
        e.claimed = true;
        s.posts += 1;
        Ok(true)
    }
    pub fn unknown(&self, id: &str, blocked: bool, server: Option<String>) -> Result<(), String> {
        let mut s = self.state.lock().map_err(|_| ERROR)?;
        let e = s.entries.get_mut(id).ok_or(ERROR)?;
        let confirmed = e.state == "TerminalConfirmed"
            || (e.state == "Blocked"
                && matches!(e.server.as_deref(), Some("Committed" | "Rejected")));
        if confirmed {
            // A previous receipt remains historical server evidence, not permission
            // to ignore a failed current identity/proof check or admit another write.
            e.state = "Blocked";
        } else {
            e.state = if blocked { "Blocked" } else { "Unknown" };
        }
        // First authority can survive a failed native write. Later unavailable
        // or contradictory evidence must never erase or replace that outcome.
        if e.server.is_none() {
            e.server = server;
        }
        s.phase = "Blocked";
        Ok(())
    }
    fn conflict(&self, id: &str) -> Result<Value, String> {
        {
            let mut s = self.state.lock().map_err(|_| ERROR)?;
            let e = s.entries.get_mut(id).ok_or(ERROR)?;
            e.state = "Blocked";
            e.evidence_conflict = true;
            s.phase = "Blocked";
        }
        self.status()
    }
    pub fn reconcile(&self, id: &str, proof: Result<Value, String>) -> Result<Value, String> {
        let entry = {
            let s = self.state.lock().map_err(|_| ERROR)?;
            s.entries.get(id).ok_or(ERROR)?.clone()
        };
        let p = match proof {
            Ok(v) => v,
            Err(_) => {
                self.unknown(id, false, None)?;
                return self.status();
            }
        };
        let (outcome, immutable) = match validate_proof(&entry.intent.request, &p, &self.profile) {
            Ok(v) => v,
            Err(_) => {
                self.unknown(id, true, None)?;
                return self.status();
            }
        };
        self.state.lock().map_err(|_| ERROR)?.observed_submit_posts =
            p["observed_submit_posts"].as_u64();
        if !matches!(outcome.as_str(), "Committed" | "Rejected") {
            self.unknown(id, outcome == "Blocked", None)?;
            return self.status();
        }
        if entry
            .server
            .as_deref()
            .is_some_and(|known| known != outcome)
        {
            return self.conflict(id);
        }
        let folder = self.folder.join(id);
        let _dir = pin(&folder, true)?;
        if read(&folder.join("intent.json"), INTENT_LIMIT)
            .and_then(|v| check(sha(&encoded(&v)?) == entry.digest))
            .is_err()
        {
            self.unknown(id, true, Some(outcome))?;
            return self.status();
        }
        let t = Terminal {
            format: "rigarus-c2b-terminal-v1".into(),
            intent_sha256: entry.digest,
            proof: immutable,
        };
        let path = folder.join("terminal.json");
        let saved = if path.exists() {
            match read(&path, PROOF_LIMIT) {
                Ok(v) if v != serde_json::to_value(&t).map_err(|_| ERROR)? => {
                    self.unknown(id, true, Some(outcome))?;
                    return self.conflict(id);
                }
                existing => existing.map(|_| ()),
            }
        } else {
            write_new(&path, &t, PROOF_LIMIT)
        };
        if saved.is_err() {
            self.unknown(id, true, Some(outcome))?;
            return self.status();
        }
        {
            let mut s = self.state.lock().map_err(|_| ERROR)?;
            let e = s.entries.get_mut(id).ok_or(ERROR)?;
            e.state = "TerminalConfirmed";
            e.server = Some(outcome);
            e.evidence_conflict = false;
            s.active = None;
            if s.entries.values().all(|e| e.state == "TerminalConfirmed") {
                s.phase = if s.freeze_requested {
                    "Frozen"
                } else {
                    "Running"
                };
            }
        }
        self.status()
    }
}

pub fn validate_proof(
    request: &Value,
    p: &Value,
    profile: &str,
) -> Result<(String, Value), String> {
    validate_create(request, profile)?;
    let keys = [
        "format",
        "operation",
        "database_identity",
        "request_id",
        "canonical_request",
        "payload_sha256",
        "receipt_payload_sha256",
        "outcome",
        "result",
        "observed_submit_posts",
    ];
    check(
        encoded(p)?.len() <= PROOF_LIMIT
            && p.as_object()
                .is_some_and(|o| o.keys().all(|k| keys.contains(&k.as_str()))),
    )?;
    check(
        p["format"] == "rigarus-c2b-create-proof-v1"
            && p["operation"] == "FullDayCreate"
            && p["database_identity"] == profile
            && p["request_id"] == request["request_id"],
    )?;
    let canonical = p["canonical_request"].as_str().ok_or(ERROR)?;
    check(
        canonical.is_ascii()
            && parse(canonical.as_bytes(), WIRE_LIMIT)? == normalized(request)
            && p["payload_sha256"] == sha(canonical.as_bytes()),
    )?;
    let outcome = p["outcome"].as_str().ok_or(ERROR)?.to_string();
    check(matches!(
        outcome.as_str(),
        "Committed" | "Rejected" | "Unknown" | "Blocked"
    ))?;
    if matches!(outcome.as_str(), "Committed" | "Rejected") {
        check(p["receipt_payload_sha256"] == p["payload_sha256"])?;
        validate_result(request, &p["result"], &outcome)?;
    } else {
        check(p["result"].is_null())?;
        if outcome == "Unknown" {
            check(p["receipt_payload_sha256"].is_null())?;
        } else if !p["receipt_payload_sha256"].is_null() {
            check(p["receipt_payload_sha256"].as_str().is_some_and(|s| {
                s.len() == 64
                    && s.bytes()
                        .all(|b| b.is_ascii_digit() || (b'a'..=b'f').contains(&b))
            }))?;
        }
    }
    if let Some(count) = p.get("observed_submit_posts") {
        check(count.as_u64().is_some())?;
    }
    let mut immutable = p.clone();
    immutable
        .as_object_mut()
        .unwrap()
        .remove("observed_submit_posts");
    Ok((outcome, immutable))
}
fn validate_result(q: &Value, r: &Value, outcome: &str) -> Result<(), String> {
    let keys = [
        "outcome",
        "request_id",
        "code",
        "message",
        "record",
        "observation",
        "validation_status",
        "applyable",
        "publishable",
    ];
    check(
        r.as_object()
            .is_some_and(|o| o.keys().all(|k| keys.contains(&k.as_str()))),
    )?;
    check(
        r["request_id"] == q["request_id"]
            && r["outcome"] == outcome
            && r["validation_status"] == "Pending"
            && r["applyable"] == false
            && r["publishable"] == false,
    )?;
    if outcome == "Rejected" {
        return check(r["code"].as_str().is_some_and(|s| {
            [
                "STALE_PROJECT",
                "STAFFING_RECONFIRM",
                "NOT_FOUND",
                "OCCUPANCY_OR_REVISION",
                "INVALID_DRAFT",
                "SQL_GUARD",
            ]
            .contains(&s)
        }));
    }
    let d = &r["record"];
    let expected = normalized(q);
    check(
        positive(&d["id"])
            && d["revision"] == 1
            && d["record_kind"] == "FullDayDraft"
            && d["scheduling_unit"] == "FullDay"
            && d["status"] == "Draft"
            && d["work_item_id"] == q["work_item_id"]
            && d["project_id"] == q["expected_project_id"]
            && d["crew_id"] == q["crew_id"]
            && d["local_date"] == q["local_date"]
            && d["notes"] == expected["notes"]
            && d["validation_status"] == "Pending"
            && d["applyable"] == false
            && d["publishable"] == false,
    )?;
    let mut ids = expected["employee_ids"].clone();
    if let Some(a) = ids.as_array_mut() {
        a.sort_by_key(|x| x.as_u64());
    }
    check(d["employee_ids"] == ids && d["staffing_configured"] == (!ids.is_null()))
}

/// Test-only native program using the shipped EXE and matching fixed sidecar.
/// No WebView is created and no Store qualification is asserted.
pub fn native_main() -> Result<(), String> {
    use std::io::BufRead;
    check(enabled())?;
    let root = PathBuf::from(std::env::var_os("RIGARUS_SMOKE_DATA_ROOT").ok_or(ERROR)?);
    check(root.is_absolute())?;
    let exe = std::env::current_exe().map_err(|_| ERROR)?;
    let service = crate::sidecar::Sidecar::start(
        exe.parent()
            .ok_or(ERROR)?
            .join("sidecar/Rigarus.Sidecar.exe"),
        root.join("data/rigarus.db"),
    )?;
    let status = service.day_editor("status", &json!({}))?;
    let profile = identity(&status["profile_id"])?;
    check(status["production_writes_enabled"] == false && status["test_writes_enabled"] == true)?;
    println!(
        "{}",
        json!({"event":"C2BSidecarOwned","sidecar_pid":service.process_id(),"native_instance":instance()})
    );
    std::io::stdout().flush().map_err(|_| ERROR)?;
    let co = Coordinator::open(&root, profile, instance())?;
    println!(
        "{}",
        json!({"event":"C2BNativeReady","sidecar_pid":service.process_id(),"status":co.status()?})
    );
    std::io::stdout().flush().map_err(|_| ERROR)?;
    let mut input = std::io::stdin().lock();
    for _ in 0..16 {
        let mut raw = Vec::new();
        Read::by_ref(&mut input)
            .take(131073)
            .read_until(b'\n', &mut raw)
            .map_err(|_| ERROR)?;
        if raw.is_empty() {
            return Ok(());
        }
        let command = parse(&raw, 131072)?;
        let action = command["action"].as_str().ok_or(ERROR)?;
        let allowed: &[&str] = match action {
            "submit" | "submit-exit-after-post" | "register-exit" => {
                &["action", "request", "native_session", "generation"]
            }
            "resolve" => &["action", "request_id"],
            "inspect-create" => &["action", "request"],
            _ => &["action"],
        };
        check(
            command
                .as_object()
                .ok_or(ERROR)?
                .keys()
                .all(|k| allowed.contains(&k.as_str())),
        )?;
        if action == "close" {
            return Ok(());
        }
        let result: Result<Value, String> = (|| {
            match action {
                "status" => co.status(),
                "freeze" => co.freeze(),
                "resolve" => {
                    let id = identity(&command["request_id"])?;
                    let q = co.original(id)?;
                    co.reconcile(id, service.c2b(false, &q))
                }
                "inspect-create" => {
                    // Native qualification only: observe the real HTTP counter without dispatch or terminalization.
                    let q = &command["request"];
                    validate_create(q, profile)?;
                    let proof = service.c2b(false, q)?;
                    validate_proof(q, &proof, profile)?;
                    Ok(json!({"native":co.status()?,"proof":proof}))
                }
                "submit" | "submit-exit-after-post" | "register-exit" => {
                    let q = &command["request"];
                    let id = identity(&q["request_id"])?;
                    let session = identity(&command["native_session"])?;
                    let generation = command["generation"].as_u64().ok_or(ERROR)?;
                    let registered = co.register(q, session, generation)?;
                    if action == "register-exit" && registered {
                        println!(
                            "{}",
                            json!({"event":"AfterIntentBeforeClaim","status":co.status()?})
                        );
                        std::io::stdout().flush().map_err(|_| ERROR)?;
                        std::process::exit(77);
                    }
                    if registered && co.claim(id)? {
                        // This synchronous call is the one irrevocable transport handoff.
                        let response = service.c2b(true, q);
                        if action == "submit-exit-after-post" {
                            let observed = service.c2b(false, q)?;
                            println!(
                                "{}",
                                json!({"event":"AfterPostBeforeNativeSettlement","request_id":id,"observed_submit_posts":observed["observed_submit_posts"],"server_outcome":observed["outcome"]})
                            );
                            std::io::stdout().flush().map_err(|_| ERROR)?;
                            std::process::exit(77);
                        }
                        if response.is_err() {
                            co.unknown(id, false, None)?;
                            if std::env::var("RIGARUS_C2B_FAULT_TEST").as_deref() == Ok("1") {
                                eprintln!(
                                    "{}",
                                    json!({"event":"C2BFaultUnknownAfterTransport", "status":co.status()?, "intent_exists":co.folder.join(id).join("intent.json").exists(), "attempt_exists":co.folder.join(id).join("dispatch-attempt.json").exists(), "terminal_exists":co.folder.join(id).join("terminal.json").exists()})
                                );
                            }
                        }
                        co.reconcile(id, service.c2b(false, q))
                    } else {
                        co.status()
                    }
                }
                _ => Err("C2B Unsupported operation; no dispatch".into()),
            }
        })();
        println!(
            "{}",
            match result {
                Ok(v) => json!({"ok":true,"status":v}),
                Err(e) => json!({"ok":false,"error":e}),
            }
        );
        std::io::stdout().flush().map_err(|_| ERROR)?;
    }
    Err("C2B native command budget exhausted".into())
}

#[cfg(test)]
mod tests {
    use super::*;
    use std::sync::{Arc, Barrier};
    const PROFILE: &str = "11111111-1111-4111-8111-111111111111";
    const REQUEST: &str = "22222222-2222-4222-8222-222222222222";

    fn python_fixture(action: &str, root: &Path, instance: &str) -> Value {
        use std::os::windows::process::CommandExt;
        use std::process::{Command, Stdio};
        let backend = Path::new(env!("CARGO_MANIFEST_DIR"))
            .parent()
            .unwrap()
            .parent()
            .unwrap()
            .join("Rigarus.Backend");
        let mut child = Command::new(backend.join(".venv/Scripts/python.exe"))
            .arg("tests/c2b_native_fixture.py")
            .arg(action)
            .arg(root)
            .arg(instance)
            .current_dir(&backend)
            .creation_flags(0x08000000)
            .stdin(Stdio::null())
            .stdout(Stdio::piped())
            .stderr(Stdio::piped())
            .spawn()
            .expect("Locked backend environment required");
        let out = child.stdout.take().unwrap();
        let err = child.stderr.take().unwrap();
        let out = std::thread::spawn(move || {
            let mut b = Vec::new();
            out.take((PROOF_LIMIT * 2) as u64)
                .read_to_end(&mut b)
                .unwrap();
            b
        });
        let err = std::thread::spawn(move || {
            let mut b = Vec::new();
            err.take(64000).read_to_end(&mut b).unwrap();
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
                panic!("C2B fixture exceeded unchanged45s budget");
            }
            std::thread::sleep(Duration::from_millis(20));
        };
        let bytes = out.join().unwrap();
        let errors = err.join().unwrap();
        assert!(
            status.success(),
            "Synthetic fixture failed: {}",
            String::from_utf8_lossy(&errors)
        );
        parse(&bytes, PROOF_LIMIT * 2).unwrap()
    }

    #[test]
    fn real_sqlite_receipt_and_exact_post_count_survive_two_native_core_reopens() {
        let root = std::env::temp_dir().join(format!("rigarus-c2b-api-{}", new_id()));
        let instance = new_id();
        let fixture = python_fixture("setup", &root, &instance);
        let profile = fixture["profile_id"].as_str().unwrap();
        let q = &fixture["request"];
        let id = q["request_id"].as_str().unwrap();
        let co = Coordinator::open(&root, profile, &instance).unwrap();
        assert!(register(&co, q));
        assert!(co.claim(id).unwrap());
        let commit = python_fixture("post", &root, &instance);
        assert_eq!(commit["proof"]["observed_submit_posts"], 1);
        assert_eq!(commit["proof"]["outcome"], "Committed");
        assert!(
            commit["changed_tables"]
                .as_array()
                .unwrap()
                .iter()
                .any(|v| v == "DayEditorReceipts")
        );
        // Intentionally discard result before native terminal persistence, as after an interruption.
        drop(co);
        for _ in 0..2 {
            let instance = new_id();
            let co = Coordinator::open(&root, profile, &instance).unwrap();
            assert_eq!(
                co.status().unwrap()["requests"][0]["request_state"],
                "Unknown"
            );
            let resolved = python_fixture("resolve", &root, &instance);
            assert_eq!(resolved["proof"]["observed_submit_posts"], 0);
            assert_eq!(resolved["before"], resolved["after"]);
            assert_eq!(
                resolved["after"]["logical_sha256"],
                commit["after"]["logical_sha256"]
            );
            let s = co.reconcile(id, Ok(resolved["proof"].clone())).unwrap();
            assert_eq!(s["requests"][0]["request_state"], "TerminalConfirmed");
            assert_eq!(s["dispatch_claims"], 0);
            assert!(!register(&co, q));
        }
    }

    #[test]
    fn real_backend_process_exit_inside_sql_transaction_remains_unknown_without_replay() {
        let root = std::env::temp_dir().join(format!("rigarus-c2b-exit-{}", new_id()));
        let instance = new_id();
        let f = python_fixture("setup", &root, &instance);
        let profile = f["profile_id"].as_str().unwrap();
        let q = &f["request"];
        let id = q["request_id"].as_str().unwrap();
        let co = Coordinator::open(&root, profile, &instance).unwrap();
        register(&co, q);
        assert!(co.claim(id).unwrap());
        let failed = python_fixture("kill-transaction", &root, &instance);
        assert_eq!(failed["interruption_witness"]["in_transaction"], true);
        assert_eq!(failed["interruption_witness"]["observed_submit_posts"], 1);
        assert_eq!(failed["before"], failed["after"]);
        assert_eq!(failed["proof"]["outcome"], "Unknown");
        let s = co
            .reconcile(id, Err("owned backend exited inside transaction".into()))
            .unwrap();
        assert_eq!(s["requests"][0]["request_state"], "Unknown");
        drop(co);
        for _ in 0..2 {
            let instance = new_id();
            let co = Coordinator::open(&root, profile, &instance).unwrap();
            let result = python_fixture("resolve", &root, &instance);
            assert_eq!(result["proof"]["observed_submit_posts"], 0);
            assert_eq!(result["before"], result["after"]);
            let s = co.reconcile(id, Ok(result["proof"].clone())).unwrap();
            assert_eq!(s["requests"][0]["request_state"], "Unknown");
            assert_eq!(s["dispatch_claims"], 0);
        }
    }
    fn fixture() -> (PathBuf, Coordinator, Value) {
        let root = std::env::temp_dir().join(format!("rigarus-c2b-unit-{}", new_id()));
        fs::create_dir(&root).unwrap();
        fs::create_dir(root.join("data")).unwrap();
        fs::write(
            root.join("data/rigarus.db"),
            b"native filesystem fixture, not a SQLite qualification",
        )
        .unwrap();
        fs::write(root.join("c2b-scope.json"),encoded(&json!({"format":"rigarus-c2b-scope-v1","synthetic_only":true,"profile_id":PROFILE,"fixture_id":new_id()})).unwrap()).unwrap();
        let co = Coordinator::open(&root, PROFILE, &new_id()).unwrap();
        let q = json!({"profile_id":PROFILE,"request_id":REQUEST,"action":"Create","work_item_id":1,"expected_project_id":2,"crew_id":3,"local_date":"2026-12-10","notes":"Synthetic exact note","employee_ids":null,"staffing_confirmed":false});
        (root, co, q)
    }
    fn register(co: &Coordinator, q: &Value) -> bool {
        let s = co.status().unwrap();
        co.register(
            q,
            s["native_session"].as_str().unwrap(),
            s["generation"].as_u64().unwrap(),
        )
        .unwrap()
    }
    fn proof(q: &Value) -> Value {
        let c = normalized(q).to_string();
        let h = sha(c.as_bytes());
        json!({"format":"rigarus-c2b-create-proof-v1","operation":"FullDayCreate","database_identity":PROFILE,"request_id":q["request_id"],"canonical_request":c,"payload_sha256":h,"receipt_payload_sha256":h,"outcome":"Committed","observed_submit_posts":1,
            "result":{"outcome":"Committed","request_id":q["request_id"],"validation_status":"Pending","applyable":false,"publishable":false,"record":{"id":1,"revision":1,"record_kind":"FullDayDraft","scheduling_unit":"FullDay","status":"Draft","work_item_id":q["work_item_id"],"project_id":q["expected_project_id"],"crew_id":q["crew_id"],"local_date":q["local_date"],"notes":q["notes"],"employee_ids":q["employee_ids"],"staffing_configured":!q["employee_ids"].is_null(),"validation_status":"Pending","applyable":false,"publishable":false}}})
    }
    #[test]
    fn original_is_synced_and_read_back_before_a_single_claim() {
        let (root, co, q) = fixture();
        assert!(register(&co, &q));
        let disk = read(
            &root.join(format!("c2b-full-day/{PROFILE}/{REQUEST}/intent.json")),
            INTENT_LIMIT,
        )
        .unwrap();
        assert_eq!(disk["request"], q);
        assert_eq!(
            co.state.lock().unwrap().entries[REQUEST].digest,
            sha(&encoded(&disk).unwrap())
        );
        assert!(
            !root
                .join(format!(
                    "c2b-full-day/{PROFILE}/{REQUEST}/dispatch-attempt.json"
                ))
                .exists()
        );
        assert!(co.claim(REQUEST).unwrap());
        assert!(!co.claim(REQUEST).unwrap());
        assert_eq!(co.status().unwrap()["dispatch_claims"], 1);
    }
    #[test]
    fn duplicate_id_returns_existing_state_without_another_attempt() {
        let (_, co, q) = fixture();
        assert!(register(&co, &q));
        assert!(!register(&co, &q));
        let mut changed = q.clone();
        changed["notes"] = json!("different");
        let s = co.status().unwrap();
        assert!(
            co.register(&changed, s["native_session"].as_str().unwrap(), 1)
                .is_err()
        );
        assert_eq!(co.original(REQUEST).unwrap(), q);
        assert_eq!(co.status().unwrap()["dispatch_claims"], 0);
    }
    #[test]
    fn freeze_wins_before_claim_and_leaves_original() {
        let (root, co, q) = fixture();
        register(&co, &q);
        co.freeze().unwrap();
        assert!(!co.claim(REQUEST).unwrap());
        assert_eq!(co.status().unwrap()["dispatch_claims"], 0);
        assert!(
            root.join(format!("c2b-full-day/{PROFILE}/{REQUEST}/intent.json"))
                .exists()
        );
    }

    #[test]
    fn freeze_during_attempt_persistence_is_rechecked_without_state_lock_io() {
        let (root, co, q) = fixture();
        register(&co, &q);
        assert!(
            !co.claim_inner(REQUEST, || {
                co.freeze().unwrap();
            })
            .unwrap()
        );
        assert_eq!(co.status().unwrap()["dispatch_claims"], 0);
        assert!(
            root.join(format!(
                "c2b-full-day/{PROFILE}/{REQUEST}/dispatch-attempt.json"
            ))
            .exists()
        );
    }

    #[test]
    fn existing_directory_and_unknown_files_fail_closed_without_dispatch() {
        let (root, co, q) = fixture();
        let folder = root.join(format!("c2b-full-day/{PROFILE}/{REQUEST}"));
        fs::create_dir(&folder).unwrap();
        fs::write(folder.join("retained-unknown.txt"), b"synthetic original").unwrap();
        let s = co.status().unwrap();
        assert!(
            co.register(&q, s["native_session"].as_str().unwrap(), 1)
                .is_err()
        );
        assert_eq!(co.status().unwrap()["phase"], "Blocked");
        assert_eq!(co.status().unwrap()["dispatch_claims"], 0);
        assert_eq!(
            fs::read(folder.join("retained-unknown.txt")).unwrap(),
            b"synthetic original"
        );
        drop(co);
        assert!(Coordinator::open(&root, PROFILE, &new_id()).is_err());
    }
    #[test]
    fn claimed_operation_settles_after_freeze_without_reopening_admission() {
        let (_, co, q) = fixture();
        register(&co, &q);
        assert!(co.claim(REQUEST).unwrap());
        assert_eq!(co.freeze().unwrap()["phase"], "FreezeRequested");
        let s = co.reconcile(REQUEST, Ok(proof(&q))).unwrap();
        assert_eq!(s["phase"], "Frozen");
        assert_eq!(s["requests"][0]["request_state"], "TerminalConfirmed");
        assert_eq!(s["dispatch_claims"], 1);
    }
    #[test]
    fn queued_worker_rechecks_after_actual_serialization_slot() {
        let (_, co, q) = fixture();
        let co = Arc::new(co);
        let slot = Arc::new(Mutex::new(()));
        let entered = Arc::new(Barrier::new(2));
        let held = slot.lock().unwrap();
        let worker = {
            let co = co.clone();
            let slot = slot.clone();
            let entered = entered.clone();
            std::thread::spawn(move || {
                register(&co, &q);
                entered.wait();
                let _slot = slot.lock().unwrap();
                co.claim(REQUEST).unwrap()
            })
        };
        entered.wait();
        co.freeze().unwrap();
        drop(held);
        assert!(!worker.join().unwrap());
        assert_eq!(co.status().unwrap()["dispatch_claims"], 0);
    }
    #[test]
    fn expired_registration_cannot_claim_after_a_late_worker_resumes() {
        let (_, co, q) = fixture();
        register(&co, &q);
        co.state
            .lock()
            .unwrap()
            .entries
            .get_mut(REQUEST)
            .unwrap()
            .deadline = Some(Instant::now() - Duration::from_secs(1));
        assert!(!co.claim(REQUEST).unwrap());
        assert_eq!(co.status().unwrap()["dispatch_claims"], 0);
    }
    #[test]
    fn write_flush_and_readback_failures_never_publish_success_or_remove_file() {
        let (root, _, _) = fixture();
        fn failed(_: &File) -> std::io::Result<()> {
            Err(std::io::Error::other("synthetic flush fault"))
        }
        fn changed(f: &File) -> std::io::Result<()> {
            f.set_len(0)?;
            f.sync_all()
        }
        let p = root.join("flush.json");
        assert!(write_synced(&p, &json!({"original":true}), 4096, failed).is_err());
        assert!(p.exists());
        let p = root.join("readback.json");
        assert!(write_synced(&p, &json!({"original":true}), 4096, changed).is_err());
        assert!(p.exists());
        assert!(write_new(&p, &json!({"replacement":true}), 4096).is_err());
    }
    #[test]
    fn corrupt_original_blocks_claim_and_preserves_changed_bytes() {
        let (root, co, q) = fixture();
        register(&co, &q);
        let p = root.join(format!("c2b-full-day/{PROFILE}/{REQUEST}/intent.json"));
        fs::write(&p, b"{}").unwrap();
        assert!(co.claim(REQUEST).is_err());
        assert_eq!(co.status().unwrap()["phase"], "Blocked");
        assert_eq!(fs::read(p).unwrap(), b"{}");
    }
    #[test]
    fn unknown_and_original_survive_two_new_native_sessions_without_claim() {
        let (root, co, q) = fixture();
        register(&co, &q);
        co.claim(REQUEST).unwrap();
        co.unknown(REQUEST, false, None).unwrap();
        let old_session = co.session.clone();
        drop(co);
        for _ in 0..2 {
            let reopened = Coordinator::open(&root, PROFILE, &new_id()).unwrap();
            let s = reopened.status().unwrap();
            assert_ne!(s["native_session"], old_session);
            assert_eq!(s["requests"][0]["request_id"], REQUEST);
            assert_eq!(s["requests"][0]["request_state"], "Unknown");
            assert_eq!(s["dispatch_claims"], 0);
            assert!(!register(&reopened, &q));
            assert!(!reopened.claim(REQUEST).unwrap());
        }
    }
    #[test]
    fn terminal_file_failure_distinguishes_real_server_commit() {
        let (root, co, q) = fixture();
        register(&co, &q);
        co.claim(REQUEST).unwrap();
        let path = root.join(format!("c2b-full-day/{PROFILE}/{REQUEST}/terminal.json"));
        fs::write(&path, b"partial").unwrap();
        let s = co.reconcile(REQUEST, Ok(proof(&q))).unwrap();
        assert_eq!(s["requests"][0]["server_outcome"], "Committed");
        assert_eq!(s["requests"][0]["request_state"], "Blocked");
        assert_eq!(fs::read(path).unwrap(), b"partial");
    }
    #[test]
    fn unknown_and_mismatching_proofs_do_not_terminalize() {
        let (_, co, q) = fixture();
        register(&co, &q);
        co.claim(REQUEST).unwrap();
        let s = co.reconcile(REQUEST, Err("service exited".into())).unwrap();
        assert_eq!(s["requests"][0]["request_state"], "Unknown");
        let mut p = proof(&q);
        p["result"]["record"]["crew_id"] = json!(99);
        let s = co.reconcile(REQUEST, Ok(p)).unwrap();
        assert_eq!(s["requests"][0]["request_state"], "Blocked");
    }
    #[test]
    fn failed_terminal_revalidation_blocks_admission_and_retains_known_commit() {
        for unavailable in [true, false] {
            let (root, co, q) = fixture();
            register(&co, &q);
            assert!(co.claim(REQUEST).unwrap());
            co.reconcile(REQUEST, Ok(proof(&q))).unwrap();
            let path = root.join(format!("c2b-full-day/{PROFILE}/{REQUEST}/terminal.json"));
            let original = fs::read(&path).unwrap();
            let mut mismatch = proof(&q);
            mismatch["database_identity"] = json!(new_id());
            let current = if unavailable {
                Err("unavailable".into())
            } else {
                Ok(mismatch)
            };
            let state = co.reconcile(REQUEST, current).unwrap();
            assert_eq!(state["phase"], "Blocked");
            assert_eq!(state["requests"][0]["request_state"], "Blocked");
            assert_eq!(state["requests"][0]["server_outcome"], "Committed");
            assert_eq!(state["dispatch_claims"], 1);
            let mut next = q.clone();
            next["request_id"] = json!(new_id());
            assert!(
                co.register(&next, state["native_session"].as_str().unwrap(), 1)
                    .is_err()
            );
            assert_eq!(fs::read(path).unwrap(), original);
        }
    }
    #[test]
    fn successive_unavailable_proofs_preserve_confirmed_outcome_and_files() {
        let (root, co, q) = fixture();
        register(&co, &q);
        assert!(co.claim(REQUEST).unwrap());
        co.reconcile(REQUEST, Ok(proof(&q))).unwrap();
        let path = root.join(format!("c2b-full-day/{PROFILE}/{REQUEST}/terminal.json"));
        let original = fs::read(&path).unwrap();
        for _ in 0..2 {
            let status = co
                .reconcile(REQUEST, Err("observed proof unavailable".into()))
                .unwrap();
            assert_eq!(status["phase"], "Blocked");
            assert_eq!(status["requests"][0]["request_state"], "Blocked");
            assert_eq!(status["requests"][0]["server_outcome"], "Committed");
            assert_eq!(status["dispatch_claims"], 1);
            assert_eq!(fs::read(&path).unwrap(), original);
        }
    }
    fn rejected_proof(q: &Value) -> Value {
        let mut p = proof(q);
        p["outcome"] = json!("Rejected");
        p["result"] = json!({"outcome":"Rejected","request_id":q["request_id"],"code":"SQL_GUARD","validation_status":"Pending","applyable":false,"publishable":false});
        p
    }
    fn journal_bytes(root: &Path) -> BTreeMap<String, Vec<u8>> {
        fs::read_dir(root.join(format!("c2b-full-day/{PROFILE}/{REQUEST}")))
            .unwrap()
            .map(|p| {
                let p = p.unwrap();
                (
                    p.file_name().into_string().unwrap(),
                    fs::read(p.path()).unwrap(),
                )
            })
            .collect()
    }
    fn assert_conflict(s: &Value, expected: &str, claims: u64) {
        assert_eq!(s["phase"], "Blocked");
        assert_eq!(s["requests"][0]["request_state"], "Blocked");
        assert_eq!(s["requests"][0]["server_outcome"], expected);
        assert_eq!(s["requests"][0]["evidence_conflict"], true);
        assert_eq!(s["dispatch_claims"], claims);
        for flag in [
            "migration_allowed",
            "preparation_allowed",
            "verified_quiescent",
        ] {
            assert_eq!(s[flag], false);
        }
    }
    #[test]
    fn conflicting_terminal_outcomes_preserve_first_authority_without_another_claim() {
        for committed_first in [true, false] {
            let (root, co, q) = fixture();
            register(&co, &q);
            assert!(co.claim(REQUEST).unwrap());
            let (first, opposite) = if committed_first {
                (proof(&q), rejected_proof(&q))
            } else {
                (rejected_proof(&q), proof(&q))
            };
            let expected = first["outcome"].as_str().unwrap();
            validate_proof(&q, &opposite, PROFILE).unwrap();
            co.reconcile(REQUEST, Ok(first.clone())).unwrap();
            let original = journal_bytes(&root);
            for _ in 0..2 {
                let s = co.reconcile(REQUEST, Ok(opposite.clone())).unwrap();
                assert_conflict(&s, expected, 1);
                assert!(!co.claim(REQUEST).unwrap());
                assert!(!register(&co, &q));
                assert_eq!(co.original(REQUEST).unwrap(), q);
                assert_eq!(journal_bytes(&root), original);
            }
            let s = co.reconcile(REQUEST, Ok(first)).unwrap();
            assert_eq!(s["requests"][0]["request_state"], "TerminalConfirmed");
            assert_eq!(s["requests"][0]["evidence_conflict"], false);
            assert_eq!(s["dispatch_claims"], 1);
            assert_eq!(journal_bytes(&root), original);
        }
    }
    #[test]
    fn same_outcome_but_conflicting_immutable_result_is_not_terminal_confirmation() {
        for committed in [true, false] {
            let (root, co, q) = fixture();
            register(&co, &q);
            co.claim(REQUEST).unwrap();
            let first = if committed {
                proof(&q)
            } else {
                rejected_proof(&q)
            };
            let mut conflict = first.clone();
            if committed {
                conflict["result"]["record"]["id"] = json!(2);
            } else {
                conflict["result"]["code"] = json!("NOT_FOUND");
            }
            validate_proof(&q, &conflict, PROFILE).unwrap();
            co.reconcile(REQUEST, Ok(first.clone())).unwrap();
            let original = journal_bytes(&root);
            for _ in 0..2 {
                let s = co.reconcile(REQUEST, Ok(conflict.clone())).unwrap();
                assert_conflict(&s, first["outcome"].as_str().unwrap(), 1);
                assert_eq!(journal_bytes(&root), original);
            }
        }
    }
    #[test]
    fn first_authority_survives_failed_terminal_persistence_and_later_contradictions() {
        for committed_first in [true, false] {
            let (root, co, q) = fixture();
            register(&co, &q);
            co.claim(REQUEST).unwrap();
            let (first, opposite) = if committed_first {
                (proof(&q), rejected_proof(&q))
            } else {
                (rejected_proof(&q), proof(&q))
            };
            let path = root.join(format!("c2b-full-day/{PROFILE}/{REQUEST}/terminal.json"));
            fs::write(&path, b"controlled partial terminal").unwrap();
            let s = co.reconcile(REQUEST, Ok(first.clone())).unwrap();
            assert_eq!(s["requests"][0]["server_outcome"], first["outcome"]);
            assert_eq!(s["requests"][0]["request_state"], "Blocked");
            let original = journal_bytes(&root);
            for _ in 0..2 {
                let s = co.reconcile(REQUEST, Ok(opposite.clone())).unwrap();
                assert_conflict(&s, first["outcome"].as_str().unwrap(), 1);
                assert_eq!(journal_bytes(&root), original);
            }
        }
    }
    #[test]
    fn historical_authority_requires_fresh_proof_across_two_reopens_with_conflict() {
        for committed_first in [true, false] {
            let (root, co, q) = fixture();
            register(&co, &q);
            co.claim(REQUEST).unwrap();
            let (mut first, opposite) = if committed_first {
                (proof(&q), rejected_proof(&q))
            } else {
                (rejected_proof(&q), proof(&q))
            };
            co.reconcile(REQUEST, Ok(first.clone())).unwrap();
            let original = journal_bytes(&root);
            drop(co);
            for _ in 0..2 {
                let co = Coordinator::open(&root, PROFILE, &new_id()).unwrap();
                let s = co.status().unwrap();
                assert_eq!(s["requests"][0]["request_state"], "Unknown");
                assert_eq!(s["requests"][0]["server_outcome"], first["outcome"]);
                let s = co
                    .reconcile(REQUEST, Err("proof unavailable".into()))
                    .unwrap();
                assert_eq!(s["requests"][0]["request_state"], "Unknown");
                assert_eq!(s["requests"][0]["server_outcome"], first["outcome"]);
                for _ in 0..2 {
                    let s = co.reconcile(REQUEST, Ok(opposite.clone())).unwrap();
                    assert_conflict(&s, first["outcome"].as_str().unwrap(), 0);
                    assert!(!co.claim(REQUEST).unwrap());
                }
                first["observed_submit_posts"] = json!(0);
                let s = co.reconcile(REQUEST, Ok(first.clone())).unwrap();
                assert_eq!(s["requests"][0]["request_state"], "TerminalConfirmed");
                assert_eq!(s["requests"][0]["evidence_conflict"], false);
                assert_eq!(s["dispatch_claims"], 0);
                assert_eq!(journal_bytes(&root), original);
            }
        }
    }
    #[test]
    fn unproven_and_invalid_proofs_never_invent_authority_or_conflict() {
        let (root, co, q) = fixture();
        register(&co, &q);
        co.claim(REQUEST).unwrap();
        let original = journal_bytes(&root);
        let s = co
            .reconcile(REQUEST, Err("proof unavailable".into()))
            .unwrap();
        assert_eq!(s["requests"][0]["request_state"], "Unknown");
        assert!(s["requests"][0]["server_outcome"].is_null());
        assert_eq!(s["requests"][0]["evidence_conflict"], false);
        let mut invalid = proof(&q);
        invalid["database_identity"] = json!(new_id());
        let s = co.reconcile(REQUEST, Ok(invalid)).unwrap();
        assert_eq!(s["requests"][0]["request_state"], "Blocked");
        assert!(s["requests"][0]["server_outcome"].is_null());
        let mut missing = proof(&q);
        missing["outcome"] = json!("Unknown");
        missing["receipt_payload_sha256"] = Value::Null;
        missing["result"] = Value::Null;
        let s = co.reconcile(REQUEST, Ok(missing)).unwrap();
        assert_eq!(s["requests"][0]["request_state"], "Unknown");
        assert!(s["requests"][0]["server_outcome"].is_null());
        assert_eq!(s["dispatch_claims"], 1);
        assert_eq!(journal_bytes(&root), original);
    }
    #[test]
    fn known_authority_without_a_terminal_is_not_replaced_by_a_conflicting_proof() {
        let (root, co, q) = fixture();
        register(&co, &q);
        co.claim(REQUEST).unwrap();
        let folder = root.join(format!("c2b-full-day/{PROFILE}/{REQUEST}"));
        fs::write(folder.join("intent.json"), b"controlled readback failure").unwrap();
        let s = co.reconcile(REQUEST, Ok(proof(&q))).unwrap();
        assert_eq!(s["requests"][0]["request_state"], "Blocked");
        assert_eq!(s["requests"][0]["server_outcome"], "Committed");
        assert!(!folder.join("terminal.json").exists());
        let original = journal_bytes(&root);
        for _ in 0..2 {
            let s = co.reconcile(REQUEST, Ok(rejected_proof(&q))).unwrap();
            assert_conflict(&s, "Committed", 1);
            assert_eq!(journal_bytes(&root), original);
        }
    }
    #[test]
    fn unsupported_payloads_and_wrong_generation_never_enter_registration() {
        let (_, co, q) = fixture();
        let s = co.status().unwrap();
        for action in ["Edit", "Cancel", "Employee", "Apply", "Restore"] {
            let mut other = q.clone();
            other["action"] = json!(action);
            assert!(
                co.register(&other, s["native_session"].as_str().unwrap(), 1)
                    .is_err()
            );
        }
        assert!(
            co.register(&q, s["native_session"].as_str().unwrap(), 2)
                .is_err()
        );
        let mut other = q;
        other["id"] = Value::Null;
        assert!(validate_create(&other, PROFILE).is_err());
    }
    #[test]
    fn strict_json_limits_duplicates_depth_and_trailing_bytes() {
        for raw in [b"{\"a\":1,\"a\":2}".as_slice(), b"{}{}", b"NaN"] {
            assert!(parse(raw, 1000).is_err());
        }
        let deep = format!("{}0{}", "[".repeat(18), "]".repeat(18));
        assert!(parse(deep.as_bytes(), 1000).is_err());
        assert!(parse(b"{}", 1).is_err());
    }
    #[test]
    fn second_coordinator_and_foreign_database_identity_refused() {
        let (root, co, q) = fixture();
        assert!(Coordinator::open(&root, PROFILE, &new_id()).is_err());
        register(&co, &q);
        drop(co);
        let db = root.join("data/rigarus.db");
        fs::rename(&db, root.join("data/retained-original.db")).unwrap();
        fs::write(&db, b"different file").unwrap();
        assert!(Coordinator::open(&root, PROFILE, &new_id()).is_err());
    }

    #[test]
    fn unrelated_pending_presence_is_preserved_and_blocks_scope() {
        let (root, co, _) = fixture();
        drop(co);
        let pending = root.join("data/draft-recovery");
        fs::create_dir(&pending).unwrap();
        fs::write(
            pending.join("owned-synthetic-pending.json"),
            b"retain exact original",
        )
        .unwrap();
        assert!(Coordinator::open(&root, PROFILE, &new_id()).is_err());
        assert_eq!(
            fs::read(pending.join("owned-synthetic-pending.json")).unwrap(),
            b"retain exact original"
        );
    }
    #[test]
    fn terminal_must_be_reconfirmed_after_restart_and_no_new_post() {
        let (root, co, q) = fixture();
        register(&co, &q);
        co.claim(REQUEST).unwrap();
        co.reconcile(REQUEST, Ok(proof(&q))).unwrap();
        drop(co);
        for _ in 0..2 {
            let reopened = Coordinator::open(&root, PROFILE, &new_id()).unwrap();
            assert_eq!(
                reopened.status().unwrap()["requests"][0]["request_state"],
                "Unknown"
            );
            let mut p = proof(&q);
            p["observed_submit_posts"] = json!(0);
            let s = reopened.reconcile(REQUEST, Ok(p)).unwrap();
            assert_eq!(s["requests"][0]["request_state"], "TerminalConfirmed");
            assert_eq!(s["dispatch_claims"], 0);
        }
    }
}
