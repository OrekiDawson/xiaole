use anyhow::{Context, Result, ensure};
use std::{os::windows::process::CommandExt, path::Path, process::Command};

const GITHUB_PROXY: &str = "http://127.0.0.1:7897";

pub(crate) fn process(directory: &Path) -> Command {
    let mut command = Command::new("git");
    command.current_dir(directory).env("GIT_NO_LAZY_FETCH", "1");
    // A hidden worker must also launch Git's subprocesses without new consoles.
    command.creation_flags(0x0800_0000);
    command
}

pub(crate) fn fetch(directory: &Path) -> Command {
    let mut command = process(directory);
    command.env_remove("NO_PROXY").args([
        "-c",
        &format!("http.proxy={GITHUB_PROXY}"),
        "-c",
        &format!("remote.origin.proxy={GITHUB_PROXY}"),
        "fetch",
    ]);
    command
}

pub(crate) fn output(directory: &Path, args: &[&str]) -> Result<Vec<u8>> {
    capture(process(directory), args)
}

pub(crate) fn capture(mut command: Command, args: &[&str]) -> Result<Vec<u8>> {
    let result = command.args(args).output().context("无法运行 Git")?;
    ensure!(
        result.status.success(),
        "git {} 失败：{}",
        args.join(" "),
        stderr_summary(&result.stderr)
    );
    Ok(result.stdout)
}

pub(crate) fn records(output: &[u8]) -> Result<impl Iterator<Item = &str>> {
    Ok(std::str::from_utf8(output)
        .context("Git 跟踪路径须为 UTF-8")?
        .split('\0')
        .filter(|record| !record.is_empty()))
}

/// Keep Git's first substantive diagnostic instead of dumping subprocess output.
pub(crate) fn stderr_summary(output: &[u8]) -> String {
    let output = String::from_utf8_lossy(output);
    output
        .lines()
        .map(str::trim)
        .find(|line| line.starts_with("fatal:") || line.starts_with("error:"))
        .or_else(|| output.lines().map(str::trim).find(|line| !line.is_empty()))
        .unwrap_or("无错误详情")
        .chars()
        .take(320)
        .collect()
}
