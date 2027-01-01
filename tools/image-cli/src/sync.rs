use anyhow::Result;
use clap::Args;
use std::path::PathBuf;

#[cfg(windows)]
mod mirror;
#[cfg(windows)]
mod windows;

#[derive(Args)]
pub(crate) struct Options {
    /// 目标「小乐」目录。省略时读取 Windows Google Drive 的本地镜像位置。
    #[arg(long)]
    destination: Option<PathBuf>,
    /// 专用于同步的本机 Git 缓存及状态目录。
    #[arg(long)]
    state_dir: Option<PathBuf>,
    /// 在 Windows 后台常驻，启动时以及每十分钟同步一次。
    #[arg(long, conflicts_with = "watch")]
    background: bool,
    #[arg(long, hide = true)]
    watch: bool,
}

pub(crate) fn run(options: &Options) -> Result<()> {
    #[cfg(windows)]
    return windows::run(options);
    #[cfg(not(windows))]
    {
        let _ = options;
        anyhow::bail!("Google Drive 镜像同步在 Windows 上运行");
    }
}
