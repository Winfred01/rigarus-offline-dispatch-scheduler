fn main() {
    let output = std::process::Command::new("git")
        .args(["rev-parse", "HEAD"])
        .output()
        .expect("Git identity");
    assert!(output.status.success());
    let commit = String::from_utf8(output.stdout).expect("UTF8");
    println!("cargo:rustc-env=C2A_BUILD_COMMIT={}", commit.trim());
    tauri_build::build();
}
