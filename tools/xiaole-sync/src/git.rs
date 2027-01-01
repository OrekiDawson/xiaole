use anyhow::{Context, Result, bail};
use std::{os::windows::process::CommandExt, path::Path, process::Command};
use xiaole_text::{Text, configured_encoding};

const GITHUB_PROXY: &str = "http://127.0.0.1:7897";

pub(crate) fn process(directory: &Path) -> Command {
    let mut command = Command::new("git");
    command.current_dir(directory).env("GIT_NO_LAZY_FETCH", "1");
    // A hidden worker must also launch Git's subprocesses without new consoles.
    command.creation_flags(0x0800_0000);
    command
}

fn fetch_process(directory: &Path) -> Command {
    let mut command = process(directory);
    command.env_remove("NO_PROXY").args([
        "-c",
        &format!("http.proxy={GITHUB_PROXY}"),
        "-c",
        &format!("remote.origin.proxy={GITHUB_PROXY}"),
    ]);
    command
}

pub(crate) fn fetch(directory: &Path) -> Command {
    let mut command = fetch_process(directory);
    command.arg("fetch");
    command
}

pub(crate) fn fetch_blobs(directory: &Path) -> Command {
    let mut command = fetch_process(directory);
    command.args([
        "-c",
        "fetch.negotiationAlgorithm=noop",
        "-c",
        "fetch.writeCommitGraph=false",
        "fetch",
    ]);
    command
}

pub(crate) fn output(directory: &Path, args: &[&str]) -> Result<Vec<u8>> {
    capture(process(directory), args)
}

pub(crate) fn capture(mut command: Command, args: &[&str]) -> Result<Vec<u8>> {
    let result = command.args(args).output().context("无法运行 Git")?;
    if !result.status.success() {
        let summary = stderr_summary(&result.stderr)?;
        bail!("git {} 失败：{summary}", args.join(" "));
    }
    Ok(result.stdout)
}

pub(crate) fn records(output: &[u8]) -> Result<impl Iterator<Item = &str>> {
    Ok(std::str::from_utf8(output)
        .context("Git 跟踪路径须为 UTF-8")?
        .split('\0')
        .filter(|record| !record.is_empty()))
}

/// Keep Git's first substantive diagnostic instead of dumping subprocess output.
pub(crate) fn stderr_summary(output: &[u8]) -> Result<String> {
    let declared = configured_encoding("XIAOLE_GIT_OUTPUT_ENCODING")?;
    let output = Text::decode(output, declared)
        .context("Git 诊断输出无法解码；可用 XIAOLE_GIT_OUTPUT_ENCODING 指定实际编码")?;
    let output = output.content;
    Ok(output
        .lines()
        .map(str::trim)
        .find(|line| line.starts_with("fatal:") || line.starts_with("error:"))
        .or_else(|| output.lines().map(str::trim).find(|line| !line.is_empty()))
        .unwrap_or("无错误详情")
        .chars()
        .take(320)
        .collect())
}
