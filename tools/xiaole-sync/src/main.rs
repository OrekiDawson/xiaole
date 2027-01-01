mod git;
mod mirror;
mod windows;

use clap::Parser;
use std::{path::PathBuf, process::ExitCode};

#[derive(Parser)]
#[command(
    version,
    about = "将小乐绘本从 GitHub main 单向同步到 Google Drive 本地镜像"
)]
struct Options {
    /// 已存在的小乐 Git 仓库路径，用于获取 origin/main 和读取其提交对象。
    #[arg(long)]
    repository: PathBuf,
    /// 目标「小乐」目录。省略时读取 Windows Google Drive 的本地镜像位置。
    #[arg(long)]
    destination: Option<PathBuf>,
    /// 专用于同步的本机状态及暂存目录。
    #[arg(long)]
    state_dir: Option<PathBuf>,
    /// 在 Windows 后台常驻，启动时以及每十分钟同步一次。
    #[arg(long, conflicts_with = "watch")]
    background: bool,
    #[arg(long, hide = true)]
    watch: bool,
}

fn main() -> ExitCode {
    match windows::run(&Options::parse()) {
        Ok(()) => ExitCode::SUCCESS,
        Err(error) => {
            eprintln!("{}", windows::short_error(&error));
            ExitCode::FAILURE
        }
    }
}
