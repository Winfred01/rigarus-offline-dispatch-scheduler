fn main() {
    // Stamp the exact checkout used by both native and frozen sidecar builds.
    let git = |args: &[&str]| {
        let out = std::process::Command::new("git")
            .args(args)
            .output()
            .expect("Git build identity required");
        assert!(out.status.success(), "Git build identity required");
        String::from_utf8(out.stdout)
            .expect("UTF-8 Git identity")
            .trim()
            .to_owned()
    };
    let commit = git(&["rev-parse", "HEAD"]);
    assert!(
        commit.len() == 40 && commit.bytes().all(|b| b.is_ascii_hexdigit()),
        "Exact commit required"
    );
    println!("cargo:rustc-env=RIGARUS_BUILD_COMMIT={commit}");
    for file in [
        git(&["rev-parse", "--git-path", "HEAD"]),
        git(&["rev-parse", "--git-path", "packed-refs"]),
    ] {
        println!("cargo:rerun-if-changed={file}");
    }
    let head = git(&["rev-parse", "--symbolic-full-name", "HEAD"]);
    println!(
        "cargo:rerun-if-changed={}",
        git(&["rev-parse", "--git-path", &head])
    );
    tauri_build::build();
}
