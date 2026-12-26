mod artwork;
mod service;

use std::collections::HashSet;
use std::fs;
use std::path::{Path, PathBuf};

use anyhow::{Context, Result, bail, ensure};
use clap::{Args, Parser, Subcommand, ValueEnum};
use serde::Deserialize;

use artwork::{Output, OutputLock, Prepared, Reference};
use service::Provider;

#[derive(Parser)]
#[command(version, about = "小乐的 Seedream 与 GPT Image 生图工具")]
struct Cli {
    /// 小乐仓库根目录。默认从当前目录向上查找。
    #[arg(long, global = true)]
    repo: Option<PathBuf>,
    /// 本次输出目录。默认为仓库内 tmp/seedream。
    #[arg(long, global = true)]
    output: Option<PathBuf>,
    /// 提交真实请求。省略时只执行本地预检。
    #[arg(long, global = true)]
    execute: bool,
    /// 临时覆盖渠道默认网络策略。
    #[arg(long, global = true, value_enum)]
    network: Option<service::Network>,
    #[command(subcommand)]
    command: Command,
}

#[derive(Subcommand)]
enum Command {
    /// 文生图或带参考图的 Seedream 生成。
    Generate(Task),
    /// 使用 edit= 指定原图，默认走 Seedream。
    Edit(Task),
    /// 局部精修，默认走 KimiArena GPT Image。
    Refine(Task),
    /// 预检 JSON 任务，按文件中的顺序逐项提交。
    Batch { manifest: PathBuf },
}

#[derive(Clone, Copy, Deserialize)]
#[serde(rename_all = "kebab-case")]
enum Action {
    Generate,
    Edit,
    Refine,
}

#[derive(Clone, Copy, PartialEq, ValueEnum, Deserialize)]
#[serde(rename_all = "kebab-case")]
enum Scope {
    Character,
    Assets,
}

impl Scope {
    fn label(self) -> &'static str {
        match self {
            Self::Character => "character",
            Self::Assets => "assets",
        }
    }
}

#[derive(Clone, Copy, Default, ValueEnum, Deserialize)]
#[serde(rename_all = "kebab-case")]
enum Quality {
    #[default]
    Low,
    Medium,
    High,
}

impl Quality {
    fn label(self) -> &'static str {
        match self {
            Self::Low => "low",
            Self::Medium => "medium",
            Self::High => "high",
        }
    }
}

#[derive(Args, Deserialize)]
struct Task {
    /// UTF-8 提示词文件。
    #[arg(long)]
    prompt: PathBuf,
    /// 新文件名，不含路径或扩展名。
    #[arg(long)]
    name: String,
    /// character 自动加入正式原画。assets 用于独立素材。
    #[arg(long, value_enum)]
    scope: Scope,
    /// edit、prop、device 或 pose，用 用途=路径 登记，可重复。
    #[arg(long = "reference", value_name = "用途=路径")]
    #[serde(default, rename = "references")]
    references: Vec<String>,
    /// 选择现有授权渠道。
    #[arg(long, value_enum)]
    provider: Option<Provider>,
    /// KimiArena 编辑质量。
    #[arg(long, value_enum, default_value = "low")]
    #[serde(default)]
    quality: Quality,
    /// 使用进程已有的 KimiArena 渠道令牌。
    #[arg(long, conflicts_with = "use_kimiarena_env")]
    #[serde(default)]
    use_active_kimiarena_channel: bool,
    /// 使用本机的 KIMIARENA_API_KEY。
    #[arg(long)]
    #[serde(default)]
    use_kimiarena_env: bool,
}

#[derive(Deserialize)]
struct Entry {
    action: Action,
    #[serde(flatten)]
    task: Task,
    network: Option<service::Network>,
}

fn locate_repo(explicit: Option<&Path>, cwd: &Path) -> Result<PathBuf> {
    const MARKER: &str = "docs/制作规范.md";
    let repo = if let Some(repo) = explicit {
        ensure!(
            repo.join(MARKER).is_file(),
            "--repo 必须指向小乐仓库根目录。"
        );
        repo
    } else {
        cwd.ancestors()
            .find(|dir| dir.join(MARKER).is_file())
            .context("找不到小乐仓库，请切到仓库内或使用 --repo。")?
    };
    repo.canonicalize().context("无法打开仓库。")
}

fn preflight(
    entry: Entry,
    root: &Path,
    inputs: &Path,
    out: &Path,
) -> Result<(Prepared, Output, Option<service::Network>)> {
    let task = entry.task;
    let provider = task.provider.unwrap_or(match entry.action {
        Action::Generate | Action::Edit => Provider::Ark,
        Action::Refine => Provider::Kimiarena,
    });
    ensure!(
        !matches!(
            (entry.action, provider),
            (Action::Generate, Provider::Kimiarena)
        ),
        "现有 GPT Image 渠道用于编辑。请使用 edit 或 refine。"
    );
    ensure!(
        !(task.use_active_kimiarena_channel && task.use_kimiarena_env),
        "KimiArena 凭据来源只能选一种。"
    );
    let key_name = match (task.use_active_kimiarena_channel, task.use_kimiarena_env) {
        (true, _) => Some("DSH_TUI_CODEX_CHANNEL_TOKEN"),
        (_, true) => Some("KIMIARENA_API_KEY"),
        _ => None,
    };
    ensure!(
        provider == Provider::Kimiarena || key_name.is_none(),
        "KimiArena 凭据参数只用于 KimiArena。"
    );
    let out = Output::new(out, &task.name)?;
    out.check_unused()?;
    let prompt =
        fs::read_to_string(inputs.join(&task.prompt)).context("无法读取 UTF-8 提示词。")?;
    let references = task
        .references
        .iter()
        .map(|reference| Reference::parse(reference, inputs))
        .collect::<Result<Vec<_>>>()?;
    let has_edit = references
        .iter()
        .any(|reference| reference.role == artwork::Role::Edit);
    if matches!(entry.action, Action::Edit | Action::Refine) && !has_edit {
        bail!("编辑及精修须用 edit= 指定目标图。");
    }
    let request = artwork::prepare(
        root,
        task.scope,
        provider,
        task.quality,
        &prompt,
        references,
        key_name,
    )?;
    Ok((request, out, entry.network))
}

fn run(cli: Cli) -> Result<()> {
    let cwd = std::env::current_dir().context("无法打开当前目录。")?;
    let root = locate_repo(cli.repo.as_deref(), &cwd)?;
    let output = cli.output.unwrap_or_else(|| root.join("tmp/seedream"));
    let (entries, inputs) = match cli.command {
        Command::Generate(task) => (
            vec![Entry {
                action: Action::Generate,
                task,
                network: None,
            }],
            cwd,
        ),
        Command::Edit(task) => (
            vec![Entry {
                action: Action::Edit,
                task,
                network: None,
            }],
            cwd,
        ),
        Command::Refine(task) => (
            vec![Entry {
                action: Action::Refine,
                task,
                network: None,
            }],
            cwd,
        ),
        Command::Batch { manifest } => {
            let manifest = manifest.canonicalize().context("找不到批量任务文件。")?;
            let contents = fs::read_to_string(&manifest).context("无法读取批量任务文件。")?;
            let entries: Vec<Entry> = serde_json::from_str(contents.trim_start_matches('\u{feff}'))
                .map_err(|error| {
                    anyhow::anyhow!("批量任务 JSON 无效（第 {} 行）。", error.line())
                })?;
            ensure!(!entries.is_empty(), "批量任务不能为空。");
            (
                entries,
                manifest
                    .parent()
                    .context("批量任务文件缺少目录。")?
                    .to_path_buf(),
            )
        }
    };
    let mut names = HashSet::new();
    for entry in &entries {
        ensure!(
            names.insert(entry.task.name.to_ascii_lowercase()),
            "批次内有重复输出名。"
        );
    }
    let jobs = entries
        .into_iter()
        .map(|entry| preflight(entry, &root, &inputs, &output))
        .collect::<Result<Vec<_>>>()?;
    if !cli.execute {
        for (request, out, _) in jobs {
            println!(
                "预检通过 {} · {} · {} 张参考图",
                out.name,
                request.provider.model(),
                request.references.len()
            );
        }
        return Ok(());
    }
    // 整批先校验授权配置，之后才开始计量调用。
    let connections = jobs
        .iter()
        .map(|(job, _, network)| service::connect(job, cli.network.or(*network)))
        .collect::<Result<Vec<_>>>()?;
    let _output_lock = OutputLock::acquire(&output)?;
    for ((request, out, _), connection) in jobs.into_iter().zip(connections) {
        out.submit(&request, || connection.generate(&request))
            .with_context(|| format!("任务 {} 未完成，后续任务未提交。", out.name))?;
    }
    Ok(())
}

fn main() -> std::process::ExitCode {
    match run(Cli::parse()) {
        Ok(()) => std::process::ExitCode::SUCCESS,
        Err(error) => {
            eprintln!("{error:#}");
            std::process::ExitCode::FAILURE
        }
    }
}
