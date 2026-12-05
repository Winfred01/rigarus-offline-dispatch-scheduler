// Standalone qualification only. Never linked into the dispatch application.
mod diagnostic;
use serde::{Deserialize, Serialize};
use serde_json::{Value, json};
use sha2::{Digest, Sha256};
use std::{
    fs::{self, OpenOptions},
    io::Write,
    path::{Path, PathBuf},
    process::{Child, Command, Stdio},
    sync::mpsc,
    time::{Duration, Instant},
};
use tauri::{Manager, RunEvent, WebviewUrl, WebviewWindowBuilder};
use webview2_com::{
    BrowserProcessExitedEventHandler, CoTaskMemPWSTR, CoreWebView2EnvironmentOptions,
    CreateCoreWebView2ControllerCompletedHandler as ControllerHandler,
    CreateCoreWebView2EnvironmentCompletedHandler, ExecuteScriptCompletedHandler,
    Microsoft::Web::WebView2::Win32::*,
};
use windows::{
    Win32::{
        Foundation::{CloseHandle, HANDLE, HWND, WAIT_OBJECT_0},
        System::{
            Com::{COINIT_APARTMENTTHREADED, CoInitializeEx, CoUninitialize},
            Threading::{
                OpenProcess, PROCESS_QUERY_LIMITED_INFORMATION, PROCESS_SYNCHRONIZE,
                WaitForSingleObject,
            },
        },
        UI::WindowsAndMessaging::{
            CreateWindowExW, DestroyWindow, DispatchMessageW, MSG, PM_REMOVE, PeekMessageW,
            TranslateMessage, WS_OVERLAPPEDWINDOW,
        },
    },
    core::{IUnknown, Interface, PCWSTR, PWSTR},
};

const BUDGET: Duration = Duration::from_secs(45);
const EXPECTED_DENIAL: &str = "0x8007139F"; // HRESULT_FROM_WIN32(ERROR_INVALID_STATE)
const ORIGIN: &str = "http://tauri.localhost";

#[derive(Debug, Deserialize, Serialize)]
#[serde(deny_unknown_fields)]
struct Marker {
    format: String,
    session: String,
    profile_a: String,
    profile_b: String,
}

fn nonce() -> String {
    let mut b = [0u8; 16];
    getrandom::fill(&mut b).expect("OS random");
    b.iter().map(|x| format!("{x:02x}")).collect()
}

fn require(ok: bool, reason: &str) -> Result<(), String> {
    if ok { Ok(()) } else { Err(reason.to_owned()) }
}

fn profile_matches(name: &str, path: &Path, udf: &Path) -> bool {
    (name.is_empty() || name.eq_ignore_ascii_case("Default"))
        && path == udf.join("EBWebView").join("Default")
}

fn put(path: &Path, value: &Value) -> Result<(), String> {
    let bytes = serde_json::to_vec_pretty(value).map_err(|e| e.to_string())?;
    let mut f = OpenOptions::new()
        .create_new(true)
        .write(true)
        .open(path)
        .map_err(|e| e.to_string())?;
    f.write_all(&bytes).map_err(|e| e.to_string())?;
    f.sync_all().map_err(|e| e.to_string())
}

fn read(path: &Path) -> Result<Value, String> {
    let meta = fs::metadata(path).map_err(|e| e.to_string())?;
    require(meta.len() <= 65536, "Oversize test evidence")?;
    serde_json::from_slice(&fs::read(path).map_err(|e| e.to_string())?).map_err(|e| e.to_string())
}

fn no_reparse(path: &Path) -> Result<(), String> {
    use std::os::windows::fs::MetadataExt;
    for p in path.ancestors().filter(|p| p.exists()) {
        require(
            fs::symlink_metadata(p)
                .map_err(|e| e.to_string())?
                .file_attributes()
                & 0x400
                == 0,
            "Reparse path rejected",
        )?;
    }
    Ok(())
}

fn validate(root: &Path, session: &str, phase: &str) -> Result<(Marker, &'static str), String> {
    no_reparse(root)?;
    require(
        session.len() == 32 && session.bytes().all(|b| b.is_ascii_hexdigit()),
        "Invalid session",
    )?;
    let path = root.join("c2a-owner.json");
    no_reparse(&path)?;
    require(
        fs::metadata(&path).map_err(|e| e.to_string())?.len() <= 4096,
        "Oversize ownership marker",
    )?;
    let m: Marker = serde_json::from_slice(&fs::read(&path).map_err(|e| e.to_string())?)
        .map_err(|e| e.to_string())?;
    require(
        m.format == "rigarus-c2a-fresh-v1" && m.session == session,
        "Not this owned synthetic root",
    )?;
    let pair = match phase {
        "a-first" | "a-contender" | "a-reopen" | "d-occupied" | "d-released" => "a",
        "b-first" | "b-reopen" | "d-free" => "b",
        _ => return Err("Unknown fixed phase".into()),
    };
    require(
        m.profile_a != m.profile_b
            && [&m.profile_a, &m.profile_b]
                .iter()
                .all(|id| id.len() == 32 && id.bytes().all(|b| b.is_ascii_hexdigit())),
        "Invalid profile identity",
    )?;
    no_reparse(&root.join(pair))?;
    Ok((m, pair))
}

fn pump() {
    unsafe {
        let mut msg = MSG::default();
        while PeekMessageW(&mut msg, None, 0, 0, PM_REMOVE).as_bool() {
            let _ = TranslateMessage(&msg);
            DispatchMessageW(&msg);
        }
    }
    std::thread::yield_now();
}

fn environment(udf: &Path) -> Result<ICoreWebView2Environment, String> {
    let options = CoreWebView2EnvironmentOptions::default();
    unsafe {
        options.set_exclusive_user_data_folder_access(true);
    }
    require(
        unsafe { options.exclusive_user_data_folder_access() },
        "Option not set",
    )?;
    let options: ICoreWebView2EnvironmentOptions = options.into();
    let udf = CoTaskMemPWSTR::from(udf.to_str().ok_or("Non-UTF8 test path")?);
    let (tx, rx) = mpsc::channel();
    let handler =
        CreateCoreWebView2EnvironmentCompletedHandler::create(Box::new(move |hr, env| {
            let value = hr
                .map_err(|e| format!("0x{:08X}", e.code().0 as u32))
                .and_then(|_| env.ok_or("Missing Environment".into()));
            let _ = tx.send(value);
            Ok(())
        }));
    unsafe {
        CreateCoreWebView2EnvironmentWithOptions(
            PCWSTR::null(),
            *udf.as_ref().as_pcwstr(),
            &options,
            &handler,
        )
        .map_err(|e| format!("0x{:08X}", e.code().0 as u32))?;
    }
    let deadline = Instant::now() + BUDGET;
    loop {
        if let Ok(result) = rx.try_recv() {
            return result;
        }
        require(Instant::now() < deadline, "Environment callback timeout")?;
        pump();
    }
}

struct BrowserHandle(HANDLE);
impl Drop for BrowserHandle {
    fn drop(&mut self) {
        unsafe {
            let _ = CloseHandle(self.0);
        }
    }
}

struct Apartment;
impl Drop for Apartment {
    fn drop(&mut self) {
        unsafe {
            CoUninitialize();
        }
    }
}

struct OwnedWindow(HWND);
impl Drop for OwnedWindow {
    fn drop(&mut self) {
        unsafe {
            let _ = DestroyWindow(self.0);
        }
    }
}

fn child(root: &Path, session: &str, phase: &str) -> Result<Value, String> {
    if phase.starts_with("d-") {
        return diagnostic::peer(root, session, phase);
    }
    let (marker, pair) = validate(root, session, phase)?;
    let profile = if pair == "a" {
        &marker.profile_a
    } else {
        &marker.profile_b
    };
    let udf = root.join(pair).join("webview");
    no_reparse(&udf)?;
    unsafe {
        CoInitializeEx(None, COINIT_APARTMENTTHREADED)
            .ok()
            .map_err(|e| format!("COM:{e:?}"))?;
    }
    let _apartment = Apartment;
    let env = match environment(&udf) {
        Ok(env) => env,
        Err(code) => {
            return Ok(
                json!({"state":"EnvironmentRejected","hresult":code,"phase":phase,"profile":profile}),
            );
        }
    };
    if phase == "a-contender" {
        // Environment construction alone need not connect to the browser.
        // Attempt a controller on our exact owned HWND and retain native HRESULT.
        let window = OwnedWindow(unsafe {
            CreateWindowExW(
                Default::default(),
                windows::core::w!("STATIC"),
                windows::core::w!("C2-A Owned Synthetic Contender"),
                WS_OVERLAPPEDWINDOW,
                0,
                0,
                640,
                480,
                None,
                None,
                None,
                None,
            )
            .map_err(|e| format!("Contender HWND:{e:?}"))?
        });
        let (tx, rx) = mpsc::channel();
        let handler = ControllerHandler::create(Box::new(move |hr, controller| {
            let value = hr
                .map(|_| controller)
                .map_err(|e| format!("0x{:08X}", e.code().0 as u32));
            let _ = tx.send(value);
            Ok(())
        }));
        let start = unsafe { env.CreateCoreWebView2Controller(window.0, &handler) };
        let result = if let Err(e) = start {
            Err(format!("0x{:08X}", e.code().0 as u32))
        } else {
            let deadline = Instant::now() + BUDGET;
            loop {
                if let Ok(result) = rx.try_recv() {
                    break result;
                }
                require(Instant::now() < deadline, "Contender controller timeout")?;
                pump();
            }
        };
        if let Ok(Some(controller)) = &result {
            unsafe {
                controller.Close().map_err(|e| e.to_string())?;
            }
        }
        return Ok(match result {
            Err(code) => {
                json!({"state":"ControllerRejected","hresult":code,"phase":phase,"profile":profile})
            }
            Ok(_) => json!({"state":"UnexpectedControllerSuccess","phase":phase,"profile":profile}),
        });
    }
    let native_env7: ICoreWebView2Environment7 =
        env.cast().map_err(|e| format!("Environment7:{e:?}"))?;
    let mut ptr = PWSTR::null();
    unsafe {
        native_env7
            .UserDataFolder(&mut ptr)
            .map_err(|e| format!("UDF:{e:?}"))?;
    }
    let native_udf = CoTaskMemPWSTR::from(ptr).to_string();
    require(
        fs::canonicalize(&native_udf).map_err(|e| e.to_string())?
            == fs::canonicalize(&udf).map_err(|e| e.to_string())?,
        "Native UDF mismatch",
    )?;
    let mut version = PWSTR::null();
    unsafe {
        env.BrowserVersionString(&mut version)
            .map_err(|e| format!("Runtime:{e:?}"))?;
    }
    let version = CoTaskMemPWSTR::from(version).to_string();
    let native_env_id = env
        .cast::<IUnknown>()
        .map_err(|e| format!("COM identity:{e:?}"))?
        .as_raw() as usize;
    let env5: ICoreWebView2Environment5 = env.cast().map_err(|e| format!("Environment5:{e:?}"))?;
    let (exit_tx, exit_rx) = mpsc::channel();
    let exit_handler = BrowserProcessExitedEventHandler::create(Box::new(move |sender, args| {
        let mut pid = 0;
        let mut kind = COREWEBVIEW2_BROWSER_PROCESS_EXIT_KIND::default();
        if let (Some(sender), Some(args)) = (sender, args) {
            unsafe {
                args.BrowserProcessId(&mut pid)?;
                args.BrowserProcessExitKind(&mut kind)?;
            }
            let _ = exit_tx.send((
                pid,
                sender.cast::<IUnknown>()?.as_raw() as usize == native_env_id,
                kind.0,
            ));
        }
        Ok(())
    }));
    let mut exit_token = 0;
    unsafe {
        env5.add_BrowserProcessExited(&exit_handler, &mut exit_token)
            .map_err(|e| format!("Exit registration:{e:?}"))?;
    }
    let (load_tx, load_rx) = mpsc::channel();
    let (deny_tx, deny_rx) = mpsc::channel();
    let popup_tx = deny_tx.clone();
    let mut app = tauri::Builder::default()
        .build(tauri::generate_context!())
        .map_err(|e| format!("App:{e:?}"))?;
    let window = WebviewWindowBuilder::new(&app, "c2a", WebviewUrl::App("index.html".into()))
        .title("Rigarus C2-A Synthetic Qualification Only")
        .inner_size(640.0, 480.0)
        .data_directory(udf.clone())
        .with_environment(env.clone())
        .on_navigation(move |url| {
            if url.host_str() == Some("c2a-denied.invalid") {
                let _ = deny_tx.send("navigation");
            }
            url.as_str() == "http://tauri.localhost/"
        })
        .on_new_window(move |url, _| {
            if url.host_str() == Some("c2a-denied.invalid") {
                let _ = popup_tx.send("new-window");
            }
            tauri::webview::NewWindowResponse::Deny
        })
        .on_page_load(move |_, payload| {
            if payload.event() == tauri::webview::PageLoadEvent::Finished {
                let _ = load_tx.send(());
            }
        })
        .build()
        .map_err(|e| format!("Window:{e:?}"))?;
    let tick = |app: &mut tauri::App| {
        app.run_iteration(|_, event| {
            if let RunEvent::ExitRequested { api, .. } = event {
                api.prevent_exit();
            }
        });
    };
    let deadline = Instant::now() + BUDGET;
    while load_rx.try_recv().is_err() {
        require(Instant::now() < deadline, "Page load timeout")?;
        tick(&mut app);
    }
    let (tx, rx) = mpsc::channel();
    let profile_owned = profile.to_owned();
    let expected_udf = fs::canonicalize(&udf).map_err(|e| e.to_string())?;
    window.with_webview(move |native| {
        let result = (|| -> windows::core::Result<()> {
            let native_env = native.environment();
            let actual_env_id = native_env.cast::<IUnknown>()?.as_raw() as usize;
            eprintln!(
                "C2A_NATIVE_ENV {}",
                json!({"expected":native_env_id,"actual":actual_env_id,"matched":actual_env_id == native_env_id})
            );
            require(actual_env_id == native_env_id, "Injected Environment mismatch")
                .map_err(|_| windows::core::Error::from_hresult(windows::core::HRESULT(0x80004005u32 as i32)))?;
            let core = unsafe { native.controller().CoreWebView2()? };
            let mut source = PWSTR::null();
            let mut pid = 0;
            unsafe { core.Source(&mut source)?; core.BrowserProcessId(&mut pid)?; }
            let source = CoTaskMemPWSTR::from(source).to_string();
            let native_profile = unsafe { core.cast::<ICoreWebView2_13>()?.Profile()? };
            let mut name = PWSTR::null();
            let mut path = PWSTR::null();
            unsafe { native_profile.ProfileName(&mut name)?; native_profile.ProfilePath(&mut path)?; }
            let native_name = CoTaskMemPWSTR::from(name).to_string();
            let native_path = CoTaskMemPWSTR::from(path).to_string();
            let resolved = fs::canonicalize(&native_path);
            let contained = resolved.as_ref().is_ok_and(|p| p.starts_with(&expected_udf));
            let exact_profile = resolved
                .as_ref()
                .is_ok_and(|p| profile_matches(&native_name, p, &expected_udf));
            eprintln!(
                "C2A_NATIVE_PROFILE {}",
                json!({"name":native_name,"path":native_path,"expected_udf":expected_udf,"resolved":format!("{resolved:?}"),"contained":contained})
            );
            require(contained && exact_profile, "Native browser Profile mismatch")
                .map_err(|_| windows::core::Error::from_hresult(windows::core::HRESULT(0x80004005u32 as i32)))?;
            let native_profile = json!({"name":native_name,"path_within_udf":contained,"exact_default_path":exact_profile});
            let value = serde_json::to_string(&profile_owned).unwrap();
            let script = format!("(()=>{{const old=localStorage.getItem('rigarus.c2a.synthetic');localStorage.setItem('rigarus.c2a.synthetic',{value});return {{old,current:localStorage.getItem('rigarus.c2a.synthetic'),origin:location.origin}};}})()");
            let script = CoTaskMemPWSTR::from(script.as_str());
            let result_tx = tx.clone();
            let handler = ExecuteScriptCompletedHandler::create(Box::new(move |hr, output| {
                let v = hr.map_err(|e| format!("Script:{e:?}")).and_then(|_| serde_json::from_str::<Value>(&output).map_err(|e| e.to_string()));
                let _ = result_tx.send(v.map(|v| (pid, source, v, native_profile)));
                Ok(())
            }));
            unsafe { core.ExecuteScript(*script.as_ref().as_pcwstr(), &handler)?; }
            Ok(())
        })();
        if let Err(e) = result { let _ = tx.send(Err(format!("Native read:{e:?}"))); }
    }).map_err(|e| format!("Native access:{e:?}"))?;
    let deadline = Instant::now() + BUDGET;
    let (pid, source, storage, native_profile) = loop {
        if let Ok(value) = rx.try_recv() {
            break value?;
        }
        require(Instant::now() < deadline, "Native source/script timeout")?;
        tick(&mut app);
    };
    require(source == format!("{ORIGIN}/"), "Native Source mismatch")?;
    require(
        storage["origin"] == ORIGIN && storage["current"] == *profile,
        "Synthetic storage mismatch",
    )?;
    require(
        if phase.ends_with("reopen") {
            storage["old"] == *profile
        } else {
            storage["old"].is_null()
        },
        "Unexpected prior storage",
    )?;
    let browser = BrowserHandle(unsafe {
        OpenProcess(
            PROCESS_QUERY_LIMITED_INFORMATION | PROCESS_SYNCHRONIZE,
            false,
            pid,
        )
        .map_err(|e| format!("Owned browser handle:{e:?}"))?
    });
    let (guard_tx, guard_rx) = mpsc::channel();
    window
        .with_webview(move |native| {
            let result = (|| -> windows::core::Result<()> {
                let core = unsafe { native.controller().CoreWebView2()? };
                let script =
                    CoTaskMemPWSTR::from("window.open('http://c2a-denied.invalid/popup','_blank')");
                let callback = ExecuteScriptCompletedHandler::create(Box::new(move |hr, _| hr));
                unsafe {
                    core.ExecuteScript(*script.as_ref().as_pcwstr(), &callback)?;
                }
                let denied = CoTaskMemPWSTR::from("http://c2a-denied.invalid/navigation");
                unsafe {
                    core.Navigate(*denied.as_ref().as_pcwstr())?;
                }
                Ok(())
            })();
            let _ = guard_tx.send(result.map_err(|e| format!("Guard request:{e:?}")));
        })
        .map_err(|e| format!("Guard native access:{e:?}"))?;
    let deadline = Instant::now() + BUDGET;
    let mut denied_events = Vec::new();
    let mut requests_sent = false;
    while !(requests_sent
        && denied_events.contains(&"navigation")
        && denied_events.contains(&"new-window"))
    {
        if let Ok(result) = guard_rx.try_recv() {
            result?;
            requests_sent = true;
        }
        while let Ok(kind) = deny_rx.try_recv() {
            denied_events.push(kind);
        }
        require(
            Instant::now() < deadline,
            "Navigation/new-window denial not observed",
        )?;
        tick(&mut app);
    }
    require(
        app.webview_windows().len() == 1
            && window.url().map_err(|e| e.to_string())?.as_str() == source,
        "Denied request changed window/source",
    )?;
    put(
        &root.join(format!("ready-{phase}.json")),
        &json!({"phase":phase,"pid":pid,"profile":profile,"source":source,"runtime":version,"native_profile":native_profile}),
    )?;
    let deadline = Instant::now() + BUDGET + BUDGET + BUDGET;
    while !root.join(format!("close-{phase}.json")).exists() {
        require(
            unsafe { WaitForSingleObject(browser.0, 0) } != WAIT_OBJECT_0,
            "Browser exited before requested close",
        )?;
        require(Instant::now() < deadline, "Controller close deadline")?;
        tick(&mut app);
    }
    window.close().map_err(|e| format!("Close:{e:?}"))?;
    let deadline = Instant::now() + BUDGET;
    let (exit_pid, sender_match, exit_kind) = loop {
        if let Ok(value) = exit_rx.try_recv() {
            break value;
        }
        require(Instant::now() < deadline, "BrowserProcessExited timeout")?;
        tick(&mut app);
    };
    require(exit_pid == pid && sender_match, "Exit identity mismatch")?;
    require(
        exit_kind == COREWEBVIEW2_BROWSER_PROCESS_EXIT_KIND_NORMAL.0,
        "Browser failed rather than completing normal shutdown",
    )?;
    require(
        unsafe { WaitForSingleObject(browser.0, 0) } == WAIT_OBJECT_0,
        "Browser still alive after callback",
    )?;
    unsafe {
        env5.remove_BrowserProcessExited(exit_token)
            .map_err(|e| format!("Remove exit handler:{e:?}"))?;
    }
    Ok(
        json!({"state":"PASS","phase":phase,"profile":profile,"runtime":version,"source":source,"storage":storage,"native_profile":native_profile,"denied_events":denied_events,"browser_pid":pid,"exit_pid":exit_pid,"exit_kind":exit_kind,"exit_sender_match":sender_match,"browser_handle_signalled":true,"injected_environment_match":true}),
    )
}

fn spawn(root: &Path, session: &str, phase: &str) -> Result<Child, String> {
    let out = OpenOptions::new()
        .create_new(true)
        .write(true)
        .open(root.join(format!("stdout-{phase}.log")))
        .map_err(|e| e.to_string())?;
    let err = OpenOptions::new()
        .create_new(true)
        .write(true)
        .open(root.join(format!("stderr-{phase}.log")))
        .map_err(|e| e.to_string())?;
    Command::new(std::env::current_exe().map_err(|e| e.to_string())?)
        .args(["child", root.to_str().ok_or("UTF8 root")?, session, phase])
        .stdout(Stdio::from(out))
        .stderr(Stdio::from(err))
        .spawn()
        .map_err(|e| e.to_string())
}

fn wait(child: &mut Child) -> Result<i32, String> {
    let deadline = Instant::now() + BUDGET + BUDGET;
    loop {
        if let Some(status) = child.try_wait().map_err(|e| e.to_string())? {
            return Ok(status.code().unwrap_or(-1));
        }
        if Instant::now() >= deadline {
            // Only this retained exact child handle; never process-name cleanup.
            let _ = child.kill();
            let _ = child.wait();
            return Err("Owned child deadline; retained evidence, qualification failed".into());
        }
        std::thread::sleep(Duration::from_millis(10));
    }
}

fn ready(root: &Path, phase: &str, child: &mut Child) -> Result<Value, String> {
    let deadline = Instant::now() + BUDGET + BUDGET;
    loop {
        let path = root.join(format!("ready-{phase}.json"));
        if path.exists() {
            if let Ok(v) = read(&path) {
                return Ok(v);
            }
        }
        require(
            child.try_wait().map_err(|e| e.to_string())?.is_none(),
            "Child exited before native ready; see result/log",
        )?;
        require(Instant::now() < deadline, "Native ready deadline")?;
        std::thread::sleep(Duration::from_millis(10));
    }
}

fn close(root: &Path, phase: &str) -> Result<(), String> {
    let p = root.join(format!("close-{phase}.json"));
    if !p.exists() {
        put(&p, &json!({"close":phase}))?;
    }
    Ok(())
}

fn valid_denial(value: &Value, code: i32, profile: &str) -> bool {
    code == 0
        && (value["state"] == "EnvironmentRejected" || value["state"] == "ControllerRejected")
        && value["hresult"] == EXPECTED_DENIAL
        && value["phase"] == "a-contender"
        && value["profile"] == profile
}

fn qualify(root: &Path) -> Result<Value, String> {
    no_reparse(root)?;
    fs::create_dir(root).map_err(|e| format!("Fresh root required:{e}"))?;
    let root = fs::canonicalize(root).map_err(|e| e.to_string())?;
    let marker = Marker {
        format: "rigarus-c2a-fresh-v1".into(),
        session: nonce(),
        profile_a: nonce(),
        profile_b: nonce(),
    };
    put(
        &root.join("c2a-owner.json"),
        &serde_json::to_value(&marker).unwrap(),
    )?;
    fs::create_dir(root.join("a")).map_err(|e| e.to_string())?;
    fs::create_dir(root.join("b")).map_err(|e| e.to_string())?;
    // Environment creation can report UDF before the first controller creates it.
    // Own the fresh directories before querying canonical native identity.
    for pair in ["a", "b"] {
        fs::create_dir(root.join(pair).join("webview")).map_err(|e| e.to_string())?;
    }
    let mut a = spawn(&root, &marker.session, "a-first")?;
    let mut exits = Vec::new();
    let outcome = (|| -> Result<Value, String> {
        let a_ready = ready(&root, "a-first", &mut a)?;
        let mut contender = spawn(&root, &marker.session, "a-contender")?;
        let contender_exit = wait(&mut contender)?;
        exits.push(json!({"phase":"a-contender","worker_exit":contender_exit}));
        let denial = read(&root.join("result-a-contender.json"))?;
        require(
            valid_denial(&denial, contender_exit, &marker.profile_a),
            "Same-UDF contender not rejected with expected HRESULT and identity",
        )?;
        let mut b = spawn(&root, &marker.session, "b-first")?;
        let b_observed = ready(&root, "b-first", &mut b);
        let _ = close(&root, "b-first");
        let b_exit = wait(&mut b)?;
        exits.push(json!({"phase":"b-first","worker_exit":b_exit}));
        let b_ready = b_observed?;
        require(
            a.try_wait().map_err(|e| e.to_string())?.is_none(),
            "A not alive during distinct Store test",
        )?;
        require(
            b_exit == 0 && read(&root.join("result-b-first.json"))?["state"] == "PASS",
            "Distinct Store failed",
        )?;
        require(
            a_ready["pid"] != b_ready["pid"],
            "Different stores shared browser process",
        )?;
        close(&root, "a-first")?;
        let a_exit = wait(&mut a)?;
        exits.push(json!({"phase":"a-first","worker_exit":a_exit}));
        require(
            a_exit == 0 && read(&root.join("result-a-first.json"))?["state"] == "PASS",
            "A close failed",
        )?;
        for phase in ["a-reopen", "b-reopen"] {
            let mut p = spawn(&root, &marker.session, phase)?;
            let observed = ready(&root, phase, &mut p);
            let _ = close(&root, phase);
            let code = wait(&mut p)?;
            exits.push(json!({"phase":phase,"worker_exit":code}));
            observed?;
            require(
                code == 0 && read(&root.join(format!("result-{phase}.json")))?["state"] == "PASS",
                "Reopen failed",
            )?;
        }
        Ok(json!({"same_udf_hresult":denial["hresult"],"a_ready":a_ready,"b_ready":b_ready}))
    })();
    let _ = close(&root, "a-first");
    let cleanup = wait(&mut a);
    let exe =
        fs::read(std::env::current_exe().map_err(|e| e.to_string())?).map_err(|e| e.to_string())?;
    let report = json!({"state":if outcome.is_ok() && cleanup.is_ok() {"PASS"} else {"FAIL"},"source_commit":env!("C2A_BUILD_COMMIT"),"exe_sha256":format!("{:x}",Sha256::digest(exe)),"profiles":[marker.profile_a,marker.profile_b],"observation":outcome.as_ref().ok(),"failure":outcome.err(),"worker_exits":exits,"owner_exit":cleanup.ok(),"migration_allowed":false,"preparation_allowed":false,"verified_quiescent":false});
    put(&root.join("qualification.json"), &report)?;
    Ok(report)
}

fn main() {
    let args: Vec<String> = std::env::args().collect();
    if args.len() == 2 && args[1] == "identity" {
        println!(
            "{}",
            json!({"source_commit":env!("C2A_BUILD_COMMIT"),"migration_allowed":false,"preparation_allowed":false})
        );
        return;
    }
    let result = if args.len() == 3 && args[1] == "qualify" {
        qualify(&PathBuf::from(&args[2]))
    } else if args.len() == 3 && args[1] == "diagnose" {
        diagnostic::run(&PathBuf::from(&args[2]))
    } else if args.len() == 5 && args[1] == "child" {
        let root = Path::new(&args[2]);
        let result = child(root, &args[3], &args[4]);
        // Never write into an unvalidated supplied root, including on failure.
        if validate(root, &args[3], &args[4]).is_ok() {
            let v = result
                .as_ref()
                .cloned()
                .unwrap_or_else(|e| json!({"state":"FAIL","error":e}));
            if let Err(e) = put(&root.join(format!("result-{}.json", args[4])), &v) {
                eprintln!("{e}");
                std::process::exit(2);
            }
        }
        result
    } else {
        Err("Use identity | qualify <new-owned-root>; no business operations".into())
    };
    match result {
        Ok(v) => {
            println!("{v}");
            if v["state"] != "PASS"
                && v["state"] != "EnvironmentRejected"
                && v["state"] != "ControllerRejected"
            {
                std::process::exit(2);
            }
        }
        Err(e) => {
            eprintln!("{e}");
            std::process::exit(2);
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn default_profile_identity_requires_exact_owned_path_not_nonempty_label() {
        let udf = Path::new(r"C:\C2A-Synthetic\a\webview");
        let path = udf.join("EBWebView").join("Default");
        assert!(profile_matches("", &path, udf));
        assert!(profile_matches("Default", &path, udf));
        assert!(!profile_matches("Other", &path, udf));
        assert!(!profile_matches("", &udf.join("Other"), udf));
        assert!(!profile_matches(
            "",
            &path,
            Path::new(r"C:\C2A-Synthetic\b")
        ));
    }
    #[test]
    fn unknown_marker_fields_are_rejected() {
        assert!(
            serde_json::from_value::<Marker>(
                json!({"format":"x","session":"s","profile_a":"a","profile_b":"b","ready":true})
            )
            .is_err()
        );
    }
    #[test]
    fn missing_marker_is_not_ownership() {
        assert!(serde_json::from_value::<Marker>(json!({})).is_err());
    }
    #[test]
    fn denial_requires_exact_hresult_process_outcome_and_identity() {
        let good = json!({"state":"EnvironmentRejected","hresult":EXPECTED_DENIAL,"phase":"a-contender","profile":"a"});
        assert!(valid_denial(&good, 0, "a"));
        let mut controller = good.clone();
        controller["state"] = json!("ControllerRejected");
        assert!(valid_denial(&controller, 0, "a"));
        assert!(!valid_denial(&good, 2, "a"));
        assert!(!valid_denial(&good, 0, "b"));
        for (field, value) in [
            ("hresult", "0x80004005"),
            ("hresult", "Environment callback timeout"),
            ("state", "PASS"),
            ("phase", "b-first"),
        ] {
            let mut bad = good.clone();
            bad[field] = json!(value);
            assert!(!valid_denial(&bad, 0, "a"));
        }
    }
    fn fixture() -> (PathBuf, String) {
        let root = std::env::temp_dir().join(format!("Rigarus-C2A-Unit-{}", nonce()));
        fs::create_dir(&root).unwrap();
        fs::create_dir(root.join("a")).unwrap();
        fs::create_dir(root.join("b")).unwrap();
        let session = nonce();
        put(&root.join("c2a-owner.json"), &json!({"format":"rigarus-c2a-fresh-v1","session":session,"profile_a":nonce(),"profile_b":nonce()})).unwrap();
        (root, session)
    }
    #[test]
    fn owned_root_accepts_only_exact_session_and_fixed_phase() {
        let (root, session) = fixture();
        assert_eq!(validate(&root, &session, "a-first").unwrap().1, "a");
        assert_eq!(validate(&root, &session, "b-reopen").unwrap().1, "b");
        assert!(validate(&root, &nonce(), "a-first").is_err());
        assert!(validate(&root, &session, "../../other").is_err());
    }
    #[test]
    fn duplicate_ownership_fields_are_not_silently_collapsed() {
        assert!(
            serde_json::from_str::<Marker>(
                r#"{"format":"x","format":"y","session":"s","profile_a":"a","profile_b":"b"}"#
            )
            .is_err()
        );
    }
    #[test]
    fn existing_root_and_existing_evidence_cannot_be_overwritten() {
        let (root, _) = fixture();
        let before = fs::read(root.join("c2a-owner.json")).unwrap();
        assert!(qualify(&root).is_err());
        assert!(put(&root.join("c2a-owner.json"), &json!({"replace":true})).is_err());
        assert_eq!(before, fs::read(root.join("c2a-owner.json")).unwrap());
    }
    #[test]
    fn oversized_evidence_is_rejected_before_json_parse() {
        let (root, _) = fixture();
        fs::write(root.join("oversize.json"), vec![b' '; 65537]).unwrap();
        assert!(
            read(&root.join("oversize.json"))
                .unwrap_err()
                .contains("Oversize")
        );
    }
    #[test]
    fn damaged_owned_marker_is_retained_and_rejected() {
        let (root, session) = fixture();
        fs::write(root.join("c2a-owner.json"), b"{broken").unwrap();
        assert!(validate(&root, &session, "a-first").is_err());
        assert_eq!(fs::read(root.join("c2a-owner.json")).unwrap(), b"{broken");
    }
}
