// Diagnostic-only raw COM boundaries. No product code or migration authority.
use super::*;
use std::cell::{Cell, RefCell};
use std::rc::Rc;
use windows_core::{HRESULT, Ref, implement};

type Trace = Rc<RefCell<fs::File>>;

fn code(hr: HRESULT) -> String {
    format!("0x{:08X}", hr.0 as u32)
}

fn event(trace: &Trace, value: Value) -> Result<(), String> {
    let mut file = trace.borrow_mut();
    serde_json::to_writer(&mut *file, &value).map_err(|e| e.to_string())?;
    file.write_all(b"\n").map_err(|e| e.to_string())?;
    file.sync_all().map_err(|e| e.to_string())
}

#[implement(ICoreWebView2CreateCoreWebView2ControllerCompletedHandler)]
struct RawCompleted {
    tx: mpsc::Sender<(HRESULT, Option<ICoreWebView2Controller>, u32, bool)>,
    observed_calls: Rc<Cell<u32>>,
    trace: Trace,
}

impl ICoreWebView2CreateCoreWebView2ControllerCompletedHandler_Impl for RawCompleted_Impl {
    fn Invoke(
        &self,
        hr: HRESULT,
        controller: Ref<ICoreWebView2Controller>,
    ) -> windows_core::Result<()> {
        let controller = controller.cloned();
        let thread = unsafe { windows::Win32::System::Threading::GetCurrentThreadId() };
        self.observed_calls.set(self.observed_calls.get() + 1);
        let logged = event(
            &self.trace,
            json!({"event":"controller_callback","hresult":code(hr),"controller_non_null":controller.is_some(),"thread":thread,"count":self.observed_calls.get()}),
        )
        .is_ok();
        let _ = self.tx.send((hr, controller, thread, logged));
        Ok(())
    }
}

struct CloseOnce(Option<ICoreWebView2Controller>);
impl Drop for CloseOnce {
    fn drop(&mut self) {
        if let Some(controller) = self.0.take() {
            unsafe {
                let _ = controller.Close();
            }
        }
    }
}

fn lifecycle(
    mut controller: CloseOnce,
    udf: &Path,
    env_id: usize,
    exit_rx: &mpsc::Receiver<(u32, bool, i32, u32)>,
    trace: &Trace,
) -> Result<Value, String> {
    let metadata = (|| -> windows_core::Result<(u32, usize, String, String)> {
        let core = unsafe { controller.0.as_ref().unwrap().CoreWebView2()? };
        let mut pid = 0;
        unsafe { core.BrowserProcessId(&mut pid)? };
        let actual_env = unsafe { core.cast::<ICoreWebView2_2>()?.Environment()? };
        let actual_env = actual_env.cast::<IUnknown>()?.as_raw() as usize;
        let profile = unsafe { core.cast::<ICoreWebView2_13>()?.Profile()? };
        let mut path = PWSTR::null();
        let mut name = PWSTR::null();
        unsafe {
            profile.ProfilePath(&mut path)?;
            profile.ProfileName(&mut name)?;
        }
        Ok((
            pid,
            actual_env,
            CoTaskMemPWSTR::from(path).to_string(),
            CoTaskMemPWSTR::from(name).to_string(),
        ))
    })()
    .map_err(|e| format!("Core metadata:{e:?}"))?;
    let (pid, actual_env, path, name) = metadata;
    let path = fs::canonicalize(path).map_err(|e| e.to_string())?;
    event(
        trace,
        json!({"event":"non_null_controller","browser_pid":pid,"actual_environment":actual_env,"profile_path":path,"profile_name":name}),
    )?;
    require(
        pid != 0 && actual_env == env_id,
        "Core environment/PID mismatch",
    )?;
    require(profile_matches(&name, &path, udf), "Core profile mismatch")?;
    let browser = BrowserHandle(unsafe {
        OpenProcess(
            PROCESS_QUERY_LIMITED_INFORMATION | PROCESS_SYNCHRONIZE,
            false,
            pid,
        )
        .map_err(|e| format!("Browser handle:{e:?}"))?
    });
    let close_result = unsafe { controller.0.as_ref().unwrap().Close() };
    // Remove the controller before waiting; Drop never calls Close a second time.
    drop(controller.0.take());
    event(
        trace,
        json!({"event":"controller_close","succeeded":close_result.is_ok()}),
    )?;
    close_result.map_err(|e| format!("Controller Close:{e:?}"))?;
    let deadline = Instant::now() + BUDGET;
    let (exit_pid, sender_match, kind, callback_thread) = loop {
        if let Ok(value) = exit_rx.try_recv() {
            break value;
        }
        require(Instant::now() < deadline, "Diagnostic browser exit timeout")?;
        pump();
    };
    let signalled = unsafe { WaitForSingleObject(browser.0, 0) } == WAIT_OBJECT_0;
    event(
        trace,
        json!({"event":"browser_exit","pid":exit_pid,"sender_match":sender_match,"kind":kind,"handle_signalled":signalled,"thread":callback_thread}),
    )?;
    require(
        exit_pid == pid && sender_match && kind == 0 && signalled,
        "Diagnostic normal browser exit mismatch",
    )?;
    Ok(
        json!({"verified":true,"browser_pid":pid,"exit_pid":exit_pid,"exit_kind":kind,"exit_sender_match":sender_match,"browser_handle_signalled":signalled,"exit_callback_thread":callback_thread,"native_profile":path,"profile_name":name,"actual_environment":actual_env}),
    )
}

pub(super) fn peer(root: &Path, session: &str, phase: &str) -> Result<Value, String> {
    let (marker, pair) = validate(root, session, phase)?;
    require(
        matches!(phase, "d-occupied" | "d-free" | "d-released"),
        "Not a fixed diagnostic phase",
    )?;
    let udf = fs::canonicalize(root.join(pair).join("webview")).map_err(|e| e.to_string())?;
    no_reparse(&udf)?;
    let profile = if pair == "a" {
        marker.profile_a
    } else {
        marker.profile_b
    };
    let trace = Rc::new(RefCell::new(
        OpenOptions::new()
            .create_new(true)
            .write(true)
            .open(root.join(format!("native-{phase}.jsonl")))
            .map_err(|e| e.to_string())?,
    ));
    let thread = unsafe { windows::Win32::System::Threading::GetCurrentThreadId() };
    let co_hr = unsafe { CoInitializeEx(None, COINIT_APARTMENTTHREADED) };
    event(
        &trace,
        json!({"event":"com_init","hresult":code(co_hr),"thread":thread,"coinit_apartmentthreaded":true}),
    )?;
    co_hr.ok().map_err(|e| format!("COM:{e:?}"))?;
    let _apartment = Apartment;
    let env = environment(&udf)?;
    let env_id = env.cast::<IUnknown>().map_err(|e| e.to_string())?.as_raw() as usize;
    let env7: ICoreWebView2Environment7 = env.cast().map_err(|e| e.to_string())?;
    let mut ptr = PWSTR::null();
    unsafe {
        env7.UserDataFolder(&mut ptr).map_err(|e| e.to_string())?;
    }
    let native_udf = CoTaskMemPWSTR::from(ptr).to_string();
    require(
        fs::canonicalize(&native_udf).map_err(|e| e.to_string())? == udf,
        "Diagnostic native UDF mismatch",
    )?;
    let mut version = PWSTR::null();
    unsafe {
        env.BrowserVersionString(&mut version)
            .map_err(|e| e.to_string())?;
    }
    let runtime = CoTaskMemPWSTR::from(version).to_string();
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
        .map_err(|e| format!("Diagnostic HWND:{e:?}"))?
    });
    let mut window_pid = 0;
    let window_thread = unsafe {
        windows::Win32::UI::WindowsAndMessaging::GetWindowThreadProcessId(
            window.0,
            Some(&mut window_pid),
        )
    };
    require(
        window_thread == thread && window_pid == std::process::id(),
        "Diagnostic HWND ownership mismatch",
    )?;
    let (exit_tx, exit_rx) = mpsc::channel();
    let exit_handler = BrowserProcessExitedEventHandler::create(Box::new(move |sender, args| {
        if let (Some(sender), Some(args)) = (sender, args) {
            let mut pid = 0;
            let mut kind = COREWEBVIEW2_BROWSER_PROCESS_EXIT_KIND::default();
            unsafe {
                args.BrowserProcessId(&mut pid)?;
                args.BrowserProcessExitKind(&mut kind)?;
            }
            let matched = sender.cast::<IUnknown>()?.as_raw() as usize == env_id;
            let callback_thread =
                unsafe { windows::Win32::System::Threading::GetCurrentThreadId() };
            let _ = exit_tx.send((pid, matched, kind.0, callback_thread));
        }
        Ok(())
    }));
    let env5: ICoreWebView2Environment5 = env.cast().map_err(|e| e.to_string())?;
    let mut exit_token = 0;
    unsafe {
        env5.add_BrowserProcessExited(&exit_handler, &mut exit_token)
            .map_err(|e| e.to_string())?;
    }
    let (tx, rx) = mpsc::channel();
    let count = Rc::new(Cell::new(0));
    let handler: ICoreWebView2CreateCoreWebView2ControllerCompletedHandler = RawCompleted {
        tx,
        observed_calls: count.clone(),
        trace: trace.clone(),
    }
    .into();
    event(
        &trace,
        json!({"event":"before_controller","hwnd":window.0.0 as usize,"thread":thread,"window_thread":window_thread,"window_pid":window_pid,"environment":env_id,"native_udf":native_udf,"exclusive_checked":true,"runtime":runtime}),
    )?;
    // Same generated ABI slot/arguments as the original wrapper, retaining HRESULT.
    let sync_hr = unsafe {
        (env.vtable().CreateCoreWebView2Controller)(env.as_raw(), window.0, handler.as_raw())
    };
    event(
        &trace,
        json!({"event":"controller_return","hresult":code(sync_hr)}),
    )?;
    let callback = if sync_hr.is_ok() {
        let deadline = Instant::now() + BUDGET;
        loop {
            if let Ok(value) = rx.try_recv() {
                break Some(value);
            }
            require(
                Instant::now() < deadline,
                "Diagnostic controller callback timeout",
            )?;
            pump();
        }
    } else {
        pump();
        rx.try_recv().ok()
    };
    let mut result = json!({"state":"FAIL","phase":phase,"profile":profile,"source_commit":env!("C2A_BUILD_COMMIT"),"coinit_hresult":code(co_hr),"thread":thread,"window_thread":window_thread,"window_pid":window_pid,"hwnd":window.0.0 as usize,"environment":env_id,"native_udf":native_udf,"runtime":runtime,"exclusive_option_checked":true,"sync_hresult":code(sync_hr),"callback_called":callback.is_some(),"callback_hresult":null,"callback_thread":null,"controller_non_null":false,"browser_lifecycle":{"verified":false,"reason":"NoController"},"migration_allowed":false,"preparation_allowed":false,"verified_quiescent":false});
    if let Some((hr, controller, callback_thread, logged)) = callback {
        result["callback_hresult"] = json!(code(hr));
        result["callback_thread"] = json!(callback_thread);
        result["controller_non_null"] = json!(controller.is_some());
        require(
            logged && callback_thread == thread,
            "Callback trace/thread mismatch",
        )?;
        if let Some(controller) = controller {
            let observed = lifecycle(CloseOnce(Some(controller)), &udf, env_id, &exit_rx, &trace);
            match observed {
                Ok(value) => result["browser_lifecycle"] = value,
                Err(error) => result["browser_lifecycle"] = json!({"verified":false,"error":error}),
            }
        }
        if sync_hr.is_err() || hr.is_err() {
            result["state"] = json!("ControllerRejected");
        } else if result["controller_non_null"] == true
            && result["browser_lifecycle"]["verified"] == true
        {
            result["state"] = json!("PASS");
        }
    } else if sync_hr.is_err() {
        result["state"] = json!("ControllerRejected");
    }
    result["callback_count"] = json!(count.get());
    if result["state"] == "PASS" && !positive(&result) {
        result["state"] = json!("FAIL");
    }
    unsafe {
        env5.remove_BrowserProcessExited(exit_token)
            .map_err(|e| e.to_string())?;
    }
    event(&trace, json!({"event":"finished","result":result}))?;
    Ok(result)
}

fn positive(value: &Value) -> bool {
    value["sync_hresult"] == "0x00000000"
        && value["callback_called"] == true
        && value["callback_count"] == 1
        && value["callback_hresult"] == "0x00000000"
        && value["controller_non_null"] == true
        && value["browser_lifecycle"]["verified"] == true
}

fn strict_denial(value: &Value, exit: i32) -> bool {
    exit == 0
        && value["state"] == "ControllerRejected"
        && value["controller_non_null"] == false
        && ((value["sync_hresult"] == EXPECTED_DENIAL && value["callback_called"] == false)
            || (value["sync_hresult"] == "0x00000000"
                && value["callback_called"] == true
                && value["callback_count"] == 1
                && value["callback_hresult"] == EXPECTED_DENIAL))
}

pub(super) fn run(root: &Path) -> Result<Value, String> {
    no_reparse(root)?;
    fs::create_dir(root).map_err(|e| format!("Fresh diagnostic root required:{e}"))?;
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
    for pair in ["a", "b"] {
        fs::create_dir_all(root.join(pair).join("webview")).map_err(|e| e.to_string())?;
    }
    let mut owner = spawn(&root, &marker.session, "a-first")?;
    let mut rows = Vec::new();
    let outcome = (|| -> Result<bool, String> {
        ready(&root, "a-first", &mut owner)?;
        for phase in ["d-occupied", "d-free"] {
            let mut process = spawn(&root, &marker.session, phase)?;
            let exit = wait(&mut process)?;
            let value = read(&root.join(format!("result-{phase}.json")))?;
            rows.push(json!({"phase":phase,"worker_exit":exit,"result":value}));
            require(
                owner.try_wait().map_err(|e| e.to_string())?.is_none(),
                "Reference owner exited early",
            )?;
        }
        close(&root, "a-first")?;
        require(wait(&mut owner)? == 0, "Reference owner exit failed")?;
        let old = read(&root.join("result-a-first.json"))?;
        require(
            old["state"] == "PASS"
                && old["exit_kind"] == 0
                && old["exit_sender_match"] == true
                && old["browser_handle_signalled"] == true,
            "Reference browser release not verified",
        )?;
        let mut process = spawn(&root, &marker.session, "d-released")?;
        let exit = wait(&mut process)?;
        rows.push(json!({"phase":"d-released","worker_exit":exit,"result":read(&root.join("result-d-released.json"))?}));
        Ok(strict_denial(
            &rows[0]["result"],
            rows[0]["worker_exit"].as_i64().unwrap_or(-1) as i32,
        ) && rows[1]["worker_exit"] == 0
            && positive(&rows[1]["result"])
            && rows[2]["worker_exit"] == 0
            && positive(&rows[2]["result"]))
    })();
    let _ = close(&root, "a-first");
    let owner_exit = wait(&mut owner).ok();
    let exe =
        fs::read(std::env::current_exe().map_err(|e| e.to_string())?).map_err(|e| e.to_string())?;
    let report = json!({"format":"rigarus-c2a-a04-diagnostic-v1","state":if outcome == Ok(true) && owner_exit == Some(0) {"PASS"} else {"FAIL"},"source_commit":env!("C2A_BUILD_COMMIT"),"exe_sha256":format!("{:x}",Sha256::digest(exe)),"error":outcome.err(),"owner_exit":owner_exit,"cases":rows,"migration_allowed":false,"preparation_allowed":false,"verified_quiescent":false});
    put(&root.join("diagnostic.json"), &report)?;
    Ok(report)
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn raw_hresult_preserves_success_and_failure_values() {
        assert_eq!(code(HRESULT(1)), "0x00000001");
        assert_eq!(code(HRESULT(0x8000FFFFu32 as i32)), "0x8000FFFF");
    }

    #[test]
    fn actual_raw_callback_preserves_success_code_and_null_result() {
        let path = std::env::temp_dir().join(format!("Rigarus-C2A-Callback-{}", nonce()));
        let trace = Rc::new(RefCell::new(fs::File::create_new(path).unwrap()));
        let (tx, rx) = mpsc::channel();
        let count = Rc::new(Cell::new(0));
        let handler: ICoreWebView2CreateCoreWebView2ControllerCompletedHandler = RawCompleted {
            tx,
            observed_calls: count.clone(),
            trace,
        }
        .into();
        unsafe { handler.Invoke(HRESULT(1), None::<&ICoreWebView2Controller>) }.unwrap();
        let (hr, controller, _, logged) = rx.recv_timeout(Duration::from_secs(1)).unwrap();
        assert_eq!(hr.0, 1);
        assert!(controller.is_none());
        assert!(logged);
        assert_eq!(count.get(), 1);
    }

    #[test]
    fn denial_does_not_merge_sync_and_callback_or_accept_generic_error() {
        let good = json!({"state":"ControllerRejected","controller_non_null":false,"sync_hresult":"0x00000000","callback_called":true,"callback_count":1,"callback_hresult":EXPECTED_DENIAL});
        assert!(strict_denial(&good, 0));
        for field in ["sync_hresult", "callback_hresult"] {
            let mut bad = good.clone();
            bad[field] = json!("0x8000FFFF");
            assert!(!strict_denial(&bad, 0));
        }
        let mut bad = good.clone();
        bad["controller_non_null"] = json!(true);
        assert!(!strict_denial(&bad, 0));
        assert!(!strict_denial(&good, 2));
        assert!(!strict_denial(&json!({}), 0));
    }

    #[test]
    fn positive_requires_non_null_controller_callback_and_verified_exit() {
        let good = json!({"sync_hresult":"0x00000000","callback_called":true,"callback_count":1,"callback_hresult":"0x00000000","controller_non_null":true,"browser_lifecycle":{"verified":true}});
        assert!(positive(&good));
        for field in ["callback_called", "controller_non_null"] {
            let mut bad = good.clone();
            bad[field] = json!(false);
            assert!(!positive(&bad));
        }
        let mut bad = good.clone();
        bad["browser_lifecycle"]["verified"] = json!(false);
        assert!(!positive(&bad));
        bad = good.clone();
        bad["callback_count"] = json!(2);
        assert!(!positive(&bad));
        assert!(!positive(&json!({})));
    }
}
