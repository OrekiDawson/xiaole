mod artwork;
mod cache;
mod prompt;
mod provider;
mod service;

use anyhow::{Context, Result, bail, ensure};
use artwork::{Output, Prepared, Reference, ReferenceSnapshots, Role};
use cache::{Cache, CacheAction};
use clap::{Args, Parser, Subcommand, ValueEnum};
use prompt::*;
use provider::Providers;
use serde::Deserialize;
use std::{
    collections::HashSet,
    fs,
    num::NonZeroU16,
    path::{Path, PathBuf},
    process::ExitCode,
};

const HELP: &str = "{about-with-newline}\n用法：{usage}\n\n{all-args}{after-help}";
const MANUAL: &str = include_str!("../help.txt");
const TASK_HELP: &str =
    "用 --print-prompt 离线查看完整提示词。参数组合及双平台示例见 xiaole-image --help。";

#[derive(Parser)]
#[command(version, about = "小乐绘本的统一生图与精修工具", help_template = HELP, after_long_help = MANUAL, disable_help_subcommand = true, disable_help_flag = true)]
struct Cli {
    /// 显示完整的简体中文帮助。
    #[arg(short = 'h', long, global = true, action = clap::ArgAction::HelpLong)]
    help: Option<bool>,
    /// 仓库根目录，默认从当前目录向上查找。
    #[arg(long, global = true)]
    repo: Option<PathBuf>,
    /// 输出目录，默认仓库内 tmp/seedream。
    #[arg(long, global = true)]
    output: Option<PathBuf>,
    /// 本机 Provider JSON，默认系统配置目录下的 xiaole-image/providers.json。
    #[arg(long, global = true)]
    config: Option<PathBuf>,
    /// 覆盖 Provider 名称。
    #[arg(long, global = true)]
    provider: Option<String>,
    /// 覆盖模型别名或方舟模型 ID。
    #[arg(long, global = true)]
    model: Option<String>,
    /// 指定本机缓存目录。
    #[arg(long, global = true)]
    cache_dir: Option<PathBuf>,
    /// 提交真实请求或复用完整结果，省略时只预检。
    #[arg(long, global = true)]
    execute: bool,
    /// 离线输出实际完整提示词，与 --execute 互斥。
    #[arg(long, global = true)]
    print_prompt: bool,
    /// 生成新候选，仍受待核实保护。
    #[arg(long, global = true)]
    no_cache: bool,
    /// 覆盖网络策略，direct 直连，proxy 用本机代理。
    #[arg(long, global = true, value_enum)]
    network: Option<service::Network>,
    #[command(subcommand)]
    command: Command,
}

#[derive(Subcommand)]
enum Command {
    /// 生成单张原图，默认使用原生 Seedream。
    #[command(help_template = HELP, after_long_help = TASK_HELP)]
    Generate(Task),
    /// 编辑已有原图，须提供 edit=。
    #[command(help_template = HELP, after_long_help = TASK_HELP)]
    Edit(Task),
    /// 精修已有原图，须提供 edit=。
    #[command(help_template = HELP, after_long_help = TASK_HELP)]
    Refine(Task),
    /// 读 UTF-8 JSON 任务数组，按清单顺序处理。
    #[command(help_template = HELP, after_long_help = "每项填写 action（generate、edit 或 refine）及该子命令的字段。路径相对清单目录。完整说明见 xiaole-image --help。")]
    Batch { manifest: PathBuf },
    /// 查看、列出或清理本机缓存。
    #[command(help_template = HELP, after_long_help = "清理保留创作交付及待核实计费记录。用 --cache-dir 指定位置。")]
    Cache {
        #[command(subcommand)]
        action: CacheAction,
    },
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

#[derive(Args, Deserialize)]
#[serde(deny_unknown_fields)]
struct Task {
    /// UTF-8 提示词文件。
    #[arg(long)]
    prompt: PathBuf,
    /// 新文件名，不含路径、空格或扩展名。
    #[arg(long)]
    name: String,
    /// character 加入正式原画，assets 用于独立素材。
    #[arg(long, value_enum)]
    scope: Scope,
    /// 儿童场景 children 或普通场景 ordinary，角色任务必填。
    #[arg(long, value_enum)]
    scene: Option<Scene>,
    /// 覆盖默认视觉身高，单位为厘米，使用正整数。
    #[arg(long)]
    visual_height: Option<NonZeroU16>,
    /// 创作类型，可选绘本、姿态、服装及独立素材类型。
    #[arg(long, value_enum)]
    creation: Option<Creation>,
    /// 季节，省略时沿用任务正文。
    #[arg(long, value_enum)]
    season: Option<Season>,
    /// 具体地点，填写单行文字。
    #[arg(long)]
    location: Option<String>,
    /// 时段，省略时沿用任务正文。
    #[arg(long, value_enum)]
    time_of_day: Option<TimeOfDay>,
    /// 正式衣柜款式编号，与 wardrobe= 手动参考择一。
    #[arg(long)]
    wardrobe_id: Option<String>,
    /// 人物活动，可重复。
    #[arg(long = "activity", value_enum)]
    #[serde(default)]
    activities: Vec<Activity>,
    /// 表情，省略时沿用任务正文。
    #[arg(long, value_enum)]
    expression: Option<Expression>,
    /// 景别，省略时沿用任务正文。
    #[arg(long, value_enum)]
    shot: Option<Shot>,
    /// 配饰，可重复。手表默认长期佩戴，佩戴及摘下互斥。
    #[arg(long = "accessory", value_enum)]
    #[serde(default)]
    accessories: Vec<Accessory>,
    /// 手表情境例外：睡眠、洗澡或不宜佩戴的运动。
    #[arg(long, value_enum)]
    watch_context: Option<WatchContext>,
    /// 固定配角、群众演员或两者同场。
    #[arg(long, value_enum)]
    cast: Option<Cast>,
    /// 固定同学或家庭成员名称，可重复填写。
    #[arg(long = "fixed-character")]
    #[serde(default)]
    fixed_characters: Vec<String>,
    /// 场景、纸面或透明层画法。透明需实看核验。
    #[arg(long, value_enum)]
    background: Option<Background>,
    /// 编辑范围，带 edit= 时默认 local。
    #[arg(long, value_enum)]
    edit_mode: Option<EditMode>,
    /// 用途=路径，可重复。用途为 edit、prop、device、pose、wardrobe 或 cast。
    #[arg(long = "reference", value_name = "用途=路径")]
    #[serde(default)]
    references: Vec<String>,
    #[arg(skip)]
    provider: Option<String>,
    #[arg(skip)]
    model: Option<String>,
    /// 图像尺寸按模型配置，原生方舟可用 2K（默认）或 3K。
    #[arg(long)]
    size: Option<String>,
    /// 图像质量及默认值按兼容模型配置，原生方舟省略。
    #[arg(long)]
    quality: Option<String>,
    /// 历史 KimiArena 入口使用 DSH_TUI_CODEX_CHANNEL_TOKEN。
    #[arg(long, conflicts_with = "use_kimiarena_env")]
    #[serde(default)]
    use_active_kimiarena_channel: bool,
    /// 历史 KimiArena 入口使用 KIMIARENA_API_KEY（默认）。
    #[arg(long)]
    #[serde(default)]
    use_kimiarena_env: bool,
}

struct Entry {
    action: Action,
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

fn manifest_entries(path: &Path) -> Result<Vec<Entry>> {
    let text = fs::read_to_string(path).context("无法读取批量任务文件。")?;
    let rows: Vec<serde_json::Map<String, serde_json::Value>> =
        serde_json::from_str(text.trim_start_matches('\u{feff}'))
            .map_err(|error| anyhow::anyhow!("批量任务 JSON 无效（第 {} 行）。", error.line()))?;
    ensure!(!rows.is_empty(), "批量任务不能为空。");
    rows.into_iter()
        .enumerate()
        .map(|(index, mut row)| {
            let action = row
                .remove("action")
                .and_then(|value| serde_json::from_value(value).ok())
                .with_context(|| format!("批量任务第 {} 项须指定有效 action。", index + 1))?;
            let network = serde_json::from_value(row.remove("network").unwrap_or_default())
                .map_err(|_| anyhow::anyhow!("批量任务第 {} 项的网络策略无效。", index + 1))?;
            let task = serde_json::from_value(serde_json::Value::Object(row)).map_err(|_| {
                anyhow::anyhow!(
                    "批量任务第 {} 项的字段未知、缺失或取值无效，请查子命令帮助。",
                    index + 1
                )
            })?;
            Ok(Entry {
                action,
                task,
                network,
            })
        })
        .collect()
}

fn preflight(
    entry: &Entry,
    root: &Path,
    inputs: &Path,
    out: &Path,
    providers: &Providers,
    templates: &Templates,
    cache: &Cache,
    snapshots: &mut ReferenceSnapshots,
) -> Result<(Prepared, Output)> {
    let task = &entry.task;
    let output = Output::new(out, &task.name)?;
    output.check_unused()?;
    let prompt_path = inputs.join(&task.prompt);
    ensure!(
        !prompt_path.is_dir(),
        "无法读取 UTF-8 提示词。指定路径是目录。"
    );
    let text = fs::read_to_string(prompt_path).context("无法读取 UTF-8 提示词。")?;
    let mut references = task
        .references
        .iter()
        .map(|reference| Reference::parse(reference, inputs))
        .collect::<Result<Vec<_>>>()?;
    if let Some(id) = &task.wardrobe_id {
        ensure!(
            task.scope == Scope::Character
                && !references
                    .iter()
                    .any(|reference| reference.role == Role::Wardrobe),
            "--wardrobe-id 仅用于角色，并与 wardrobe= 参考互斥。"
        );
        references.push(Reference::wardrobe(root, id, cache)?);
    }
    let editing = references
        .iter()
        .any(|reference| reference.role == Role::Edit);
    if matches!(entry.action, Action::Edit | Action::Refine) && !editing {
        bail!("编辑及精修须用 edit= 指定目标图。");
    }
    let default_provider = if matches!(entry.action, Action::Refine) {
        "kimiarena"
    } else {
        "ark"
    };
    let spec = providers.resolve(
        task,
        default_provider,
        editing,
        references.len() + usize::from(task.scope == Scope::Character),
    )?;
    let request = artwork::prepare(
        root, task, spec, &text, references, templates, cache, snapshots,
    )?;
    Ok((request, output))
}

fn run(cli: Cli) -> Result<()> {
    ensure!(
        !(cli.execute && cli.print_prompt),
        "--execute 和 --print-prompt 不能同时使用。"
    );
    ensure!(
        !cli.no_cache || cli.execute,
        "--no-cache 须同时指定 --execute。"
    );
    let cache = Cache::new(cli.cache_dir)?;
    let command = match cli.command {
        Command::Cache { action } => {
            ensure!(
                !(cli.execute || cli.print_prompt),
                "缓存管理不使用 --execute 或 --print-prompt。"
            );
            return cache.manage(action);
        }
        command => command,
    };
    let cwd = std::env::current_dir().context("无法打开当前目录。")?;
    let root = locate_repo(cli.repo.as_deref(), &cwd)?;
    let output = cli.output.unwrap_or_else(|| root.join("tmp/seedream"));
    let providers = Providers::load(cli.config.as_deref())?;
    let templates = Templates::load(&root)?;
    let (mut entries, inputs) = match command {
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
            (
                manifest_entries(&manifest)?,
                manifest.parent().context("清单缺少目录。")?.to_path_buf(),
            )
        }
        Command::Cache { .. } => unreachable!(),
    };
    let mut names = HashSet::new();
    for entry in &mut entries {
        ensure!(
            names.insert(entry.task.name.to_ascii_lowercase()),
            "批次内有重复输出名。"
        );
        if let Some(value) = &cli.provider {
            entry.task.provider = Some(value.clone());
        }
        if let Some(value) = &cli.model {
            entry.task.model = Some(value.clone());
        }
    }
    let mut snapshots = ReferenceSnapshots::default();
    let jobs = entries
        .iter()
        .map(|entry| {
            preflight(
                entry,
                &root,
                &inputs,
                &output,
                &providers,
                &templates,
                &cache,
                &mut snapshots,
            )
        })
        .collect::<Result<Vec<_>>>()?;
    if !cli.execute {
        let multiple = jobs.len() > 1;
        for (request, out) in jobs {
            if cli.print_prompt {
                if multiple {
                    println!("\n=== {} ===", out.name);
                }
                println!("{}", request.prompt);
            } else {
                println!(
                    "预检通过 {} · {} · {} 张参考图",
                    out.name,
                    request.spec.model,
                    request.references.len()
                );
            }
        }
        return Ok(());
    }
    // 计量前检查网络及凭据，已有完整结果时可离线复用。
    let connections = jobs
        .iter()
        .zip(&entries)
        .map(|((job, _), entry)| {
            if !cli.no_cache && cache.result(&job.cache_key).is_some() {
                Ok(None)
            } else {
                Ok(Some(service::connect(job, cli.network.or(entry.network))?))
            }
        })
        .collect::<Result<Vec<_>>>()?;
    for ((job, out), connection) in jobs.into_iter().zip(connections) {
        let request = cache.request(&job.cache_key)?;
        if let Some(connection) = connection {
            out.submit(&job, || {
                request.get_or_generate(cli.no_cache, &out.path("attempt"), || {
                    connection.generate(&job)
                })
            })?;
        } else {
            let bytes = cache
                .result(&job.cache_key)
                .context("缓存已被清理，请重新预检后运行。")?;
            out.submit(&job, || Ok((bytes, true)))?;
        }
    }
    Ok(())
}

fn print_runtime_error(error: &anyhow::Error) {
    use std::io::ErrorKind;
    let detail = error
        .chain()
        .find_map(|cause| cause.downcast_ref::<std::io::Error>())
        .map(|cause| {
            let kind = match cause.kind() {
                ErrorKind::NotFound => "文件或目录不存在",
                ErrorKind::PermissionDenied => "没有访问权限",
                ErrorKind::IsADirectory => "指定路径是目录",
                ErrorKind::NotADirectory => "路径组成部分不是目录",
                ErrorKind::InvalidData => "文件内容或编码无效",
                ErrorKind::AlreadyExists => "目标已存在",
                ErrorKind::StorageFull => "磁盘空间不足",
                ErrorKind::TimedOut => "操作超时",
                _ => "系统读写失败",
            };
            cause.raw_os_error().map_or_else(
                || kind.to_owned(),
                |code| format!("{kind}（系统错误 {code}）"),
            )
        });
    if let Some(detail) = detail {
        eprintln!("{error:#}。{detail}。");
    } else {
        eprintln!("{error:#}");
    }
}

fn main() -> ExitCode {
    let mut args: Vec<_> = std::env::args_os().collect();
    if cfg!(windows) {
        for arg in args.iter_mut().skip(1) {
            if arg == "/h" {
                *arg = "--help".into();
            }
        }
    }
    if args.len() == 1 {
        args.push("--help".into());
    }
    let result = match Cli::try_parse_from(args) {
        Ok(cli) => run(cli),
        Err(error) => {
            use clap::error::{ContextKind as Kind, ErrorKind};
            if matches!(
                error.kind(),
                ErrorKind::DisplayHelp | ErrorKind::DisplayVersion
            ) {
                let help = error
                    .to_string()
                    .replace("Commands:", "子命令：")
                    .replace("Options:", "选项：")
                    .replace("Arguments:", "参数：")
                    .replace("Possible values:", "可选值：")
                    .replace("possible values:", "可选值：")
                    .replace("[default:", "[默认：")
                    .replace("Print version", "显示版本");
                print!("{help}");
                return ExitCode::SUCCESS;
            }
            let message = match error.kind() {
                ErrorKind::InvalidSubcommand => "子命令无效",
                ErrorKind::UnknownArgument => "未知参数",
                ErrorKind::MissingRequiredArgument | ErrorKind::MissingSubcommand => {
                    "缺少必填参数或子命令"
                }
                ErrorKind::ArgumentConflict => "参数不能同时使用",
                ErrorKind::InvalidValue | ErrorKind::ValueValidation => "参数取值无效",
                _ => "命令参数有误",
            };
            let option = error
                .get(Kind::InvalidArg)
                .map(|argument| format!("（{argument}）"))
                .unwrap_or_default();
            eprintln!("{message}{option}。请用 --help 查看允许的参数和用法。");
            return ExitCode::from(2);
        }
    };
    match result {
        Ok(()) => ExitCode::SUCCESS,
        Err(error) => {
            print_runtime_error(&error);
            ExitCode::FAILURE
        }
    }
}
