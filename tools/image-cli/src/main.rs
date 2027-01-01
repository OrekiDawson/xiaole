mod age;
mod artwork;
mod batch;
mod cache;
mod directories;
mod prompt;
mod provider;
mod reliability;
mod service;

use anyhow::{Context, Result, bail, ensure};
use artwork::{Output, Prepared, Reference, ReferenceSnapshots, Role};
use cache::{Cache, CacheAction};
use clap::{Args, Parser, Subcommand, ValueEnum};
use prompt::*;
use provider::Providers;
use serde::Deserialize;
use std::{
    num::{NonZeroU8, NonZeroU16},
    path::{Path, PathBuf},
    process::ExitCode,
};

const HELP: &str = "{about-with-newline}\n用法：{usage}\n\n{all-args}{after-help}";
const MANUAL: &str = include_str!("../help.txt");
const TASK_HELP: &str =
    "用 --print-prompt 离线查看完整提示词。参数组合及双平台示例见 xiaole-image --help。";

#[derive(Parser)]
#[command(version, about = "跨平台生图、精修与批处理工具", help_template = HELP, after_long_help = MANUAL, disable_help_subcommand = true, disable_help_flag = true)]
struct Cli {
    /// 显示完整的简体中文帮助。
    #[arg(short = 'h', long, global = true, action = clap::ArgAction::HelpLong)]
    help: Option<bool>,
    /// 可选路径基准。默认使用当前目录，发现绘本项目配置时沿用项目根目录。
    #[arg(long, global = true)]
    repo: Option<PathBuf>,
    /// 可选绘本项目配置 JSON。
    #[arg(long, global = true)]
    project: Option<PathBuf>,
    /// UTF-8 提示词模板。通用模式作为前缀，绘本模式覆盖项目分段模板。
    #[arg(long, global = true)]
    template: Option<PathBuf>,
    /// 输出目录，默认路径基准下的 tmp/seedream。
    #[arg(long, global = true)]
    output: Option<PathBuf>,
    /// 本机 Provider 配置（JSON、YAML 或 TOML），默认 xiaole-image/providers.json。
    #[arg(long, global = true)]
    config: Option<PathBuf>,
    /// 覆盖 Provider 名称。
    #[arg(long, global = true)]
    provider: Option<String>,
    /// 覆盖模型别名或方舟模型 ID。
    #[arg(long, global = true)]
    model: Option<String>,
    /// 覆盖兼容模型的构图复杂度，独立于图像质量。
    #[arg(long, global = true)]
    complexity: Option<String>,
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
    #[arg(long, global = true, num_args = 0..=1, require_equals = true, default_missing_value = "true")]
    no_cache: Option<bool>,
    /// 单项任务最多额外重试的次数，0 表示关闭。
    #[arg(long, global = true)]
    retries: Option<u8>,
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
    /// 按轮执行 UTF-8 JSON 任务数组。
    #[command(help_template = HELP, after_long_help = batch::HELP)]
    Batch(batch::Options),
    /// 检查或同步《目录结构》中的 Git 跟踪目录和文件。
    #[command(help_template = HELP)]
    Directories {
        #[command(subcommand)]
        action: directories::Action,
    },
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

#[derive(Clone, Copy, ValueEnum, Deserialize)]
#[serde(rename_all = "kebab-case")]
enum SizeProfile {
    Object,
    PersonFullBody,
    HorizontalStory,
    VerticalStory,
    #[value(alias = "wide-scene")]
    #[serde(alias = "wide-scene")]
    FixedScene,
}

impl SizeProfile {
    fn for_task(task: &Task) -> Self {
        match task.creation {
            Some(Creation::CharacterPortrait | Creation::CharacterDesign) => Self::PersonFullBody,
            Some(Creation::Illustration) => Self::HorizontalStory,
            Some(Creation::BackgroundPlate) => Self::FixedScene,
            None if task.scope == Scope::Character => Self::HorizontalStory,
            _ => Self::Object,
        }
    }

    fn dimensions(self) -> &'static str {
        match self {
            Self::Object => "2048x2048",
            Self::PersonFullBody => "2304x3456",
            Self::HorizontalStory => "2496x1664",
            Self::VerticalStory => "1664x2496",
            Self::FixedScene => "3840x2160",
        }
    }
}

#[derive(Args, Deserialize)]
#[serde(deny_unknown_fields)]
struct Task {
    /// 提示词文件，新建文件默认 UTF-8。
    #[arg(long)]
    prompt: PathBuf,
    /// 显式指定无 BOM 提示词文件的编码，如 GBK、GB18030 或 UTF-16LE。
    #[arg(long)]
    prompt_encoding: Option<String>,
    /// 负向提示词文件，须由所选模型声明支持。
    #[arg(long)]
    negative_prompt: Option<PathBuf>,
    /// 显式指定无 BOM 负向提示词文件的编码。
    #[arg(long, requires = "negative_prompt")]
    negative_prompt_encoding: Option<String>,
    /// 新文件名，不含路径、空格或扩展名。
    #[arg(long)]
    name: String,
    /// character 加入正式原画，assets 用于独立素材。
    #[arg(long, value_enum)]
    scope: Scope,
    /// 儿童场景 children 或普通场景 ordinary，角色任务必填。
    #[arg(long, value_enum)]
    scene: Option<Scene>,
    /// 选择项目配置中的角色阶段。省略时使用项目默认阶段。
    #[arg(long)]
    age_stage: Option<String>,
    /// 同框的其他正式角色阶段，可重复填写。
    #[arg(long = "co-age-stage")]
    #[serde(default)]
    co_age_stages: Vec<String>,
    /// 同框角色的年龄、位置、动作及可选服装绑定，接受 JSON 对象，可重复。
    #[arg(long = "co-character", value_parser = age::CoCharacter::parse)]
    #[serde(default)]
    co_characters: Vec<age::CoCharacter>,
    /// 显式启用所选阶段的场景条件，例如 campus 或 dorm，可重复。
    #[arg(long = "stage-context")]
    #[serde(default)]
    stage_contexts: Vec<String>,
    /// 当前累计年级。初一至初三用 7～9，高一至高三用 10～12。
    #[arg(long)]
    school_grade: Option<NonZeroU8>,
    /// 当前队员状态：not-joined、member 或 left。
    #[arg(long, value_enum)]
    pioneer_status: Option<age::PioneerStatus>,
    /// 选择所用阶段的正式身份参考机位。
    #[arg(long)]
    identity_view: Option<String>,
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
    /// 图像尺寸按模型配置；Seedream 5.5 支持 1K/1.5K/2K 或符合接口范围的 WxH。
    #[arg(long)]
    size: Option<String>,
    /// 火山方舟任务尺寸预设，如 vertical-story 或 fixed-scene。
    #[arg(long, value_enum, conflicts_with = "size")]
    size_profile: Option<SizeProfile>,
    /// 图像质量及默认值按兼容模型配置，原生方舟省略。
    #[arg(long)]
    quality: Option<String>,
    #[arg(skip)]
    complexity: Option<String>,
    /// 显式沿用既有 DSH KimiArena 渠道凭据。
    #[arg(long, conflicts_with = "use_kimiarena_env")]
    #[serde(default)]
    use_active_kimiarena_channel: bool,
    /// 使用 KIMIARENA_API_KEY（KimiArena 默认）。
    #[arg(long)]
    #[serde(default)]
    use_kimiarena_env: bool,
}

struct Entry {
    action: Action,
    task: Task,
    network: Option<service::Network>,
}

fn locate_root(explicit: Option<&Path>, cwd: &Path) -> Result<PathBuf> {
    let root = explicit.unwrap_or_else(|| {
        cwd.ancestors()
            .find(|dir| dir.join(PROJECT_FILE).is_file())
            .unwrap_or(cwd)
    });
    let root = root.canonicalize().context("无法打开路径基准。")?;
    ensure!(root.is_dir(), "路径基准须为目录。");
    Ok(root)
}

fn parse_document<T: serde::de::DeserializeOwned>(path: &Path, content: &str) -> Result<T> {
    let content = content.trim_start_matches('\u{feff}');
    match path
        .extension()
        .and_then(|value| value.to_str())
        .map(str::to_ascii_lowercase)
        .as_deref()
    {
        Some("yaml" | "yml") => {
            serde_yaml_ng::from_str(content).map_err(|_| anyhow::anyhow!("YAML 文件结构无效。"))
        }
        Some("toml") => toml::from_str(content).map_err(|_| anyhow::anyhow!("TOML 文件结构无效。")),
        _ => serde_json::from_str(content).map_err(|error| {
            anyhow::anyhow!(
                "JSON 文件结构无效（第 {} 行，第 {} 列）。",
                error.line(),
                error.column()
            )
        }),
    }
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
    let stages = templates.resolve_stages(root, task)?;
    let output = Output::new(out, &task.name)?;
    let prompt_path = inputs.join(&task.prompt);
    ensure!(!prompt_path.is_dir(), "无法读取提示词。指定路径是目录。");
    let prompt_encoding = task
        .prompt_encoding
        .as_deref()
        .map(str::parse)
        .transpose()?;
    let text = xiaole_text::Text::read_as(&prompt_path, prompt_encoding)?.content;
    ensure!(
        task.negative_prompt_encoding.is_none() || task.negative_prompt.is_some(),
        "指定负向提示词编码时也须提供负向提示词文件。"
    );
    let mut references = task
        .references
        .iter()
        .map(|reference| Reference::parse(reference, inputs))
        .collect::<Result<Vec<_>>>()?;
    if let Some(id) = &task.wardrobe_id {
        let project = templates
            .project
            .as_ref()
            .context("款式编号需要绘本项目配置，通用模式可直接使用 wardrobe=。")?;
        ensure!(
            task.scope == Scope::Character
                && !references
                    .iter()
                    .any(|reference| reference.role == Role::Wardrobe),
            "--wardrobe-id 仅用于角色，并与 wardrobe= 参考互斥。"
        );
        let registry = match stages.first() {
            Some(stage) => stage
                .config
                .wardrobe_registry
                .as_deref()
                .context("当前阶段未登记正式衣柜，可使用适用的 wardrobe= 参考。")?,
            None => &project.wardrobe_registry,
        };
        references.push(Reference::wardrobe(root, project, registry, id, cache)?);
    }
    for stage in &stages {
        if let Some(id) = stage
            .binding
            .and_then(|binding| binding.wardrobe_id.as_deref())
        {
            let registry = stage
                .config
                .wardrobe_registry
                .as_deref()
                .with_context(|| format!("角色阶段 {} 未登记正式衣柜。", stage.id))?;
            let project = templates.project.as_ref().context("需要绘本项目配置。")?;
            let mut reference = Reference::wardrobe(root, project, registry, id, cache)?;
            reference.age_stage = Some(stage.id.to_owned());
            references.push(reference);
        }
    }
    let editing = references
        .iter()
        .any(|reference| reference.role == Role::Edit);
    if matches!(entry.action, Action::Edit | Action::Refine) && !editing {
        bail!("编辑及精修须用 edit= 指定目标图。");
    }
    let default_provider = if matches!(entry.action, Action::Generate) {
        "ark"
    } else {
        "kimiarena"
    };
    let mut spec = providers.resolve(
        task,
        default_provider,
        editing,
        references.len() + templates.identity_count(task, &stages),
    )?;
    if let Some(path) = &task.negative_prompt {
        ensure!(spec.negative_prompt, "所选模型未声明支持独立负向提示词。");
        let encoding = task
            .negative_prompt_encoding
            .as_deref()
            .map(str::parse)
            .transpose()?;
        let negative = xiaole_text::Text::read_as(&inputs.join(path), encoding)?.content;
        let negative = negative.trim_start_matches('\u{feff}').trim();
        ensure!(!negative.is_empty(), "负向提示词不能为空。");
        spec.fields["negative_prompt"] = serde_json::json!(negative);
    }
    let stage_negative = stages
        .iter()
        .filter_map(|stage| stage.negative.as_deref())
        .collect::<Vec<_>>();
    if spec.negative_prompt && stages.len() == 1 && !stage_negative.is_empty() {
        let explicit = spec.fields["negative_prompt"].as_str();
        let negative = stage_negative
            .into_iter()
            .chain(explicit)
            .collect::<Vec<_>>()
            .join("\n\n");
        spec.fields["negative_prompt"] = serde_json::json!(negative);
    }
    let request = artwork::prepare(
        root, task, spec, &text, references, templates, &stages, cache, snapshots,
    )?;
    Ok((request, output))
}

async fn run(cli: Cli) -> Result<()> {
    if let Command::Directories { action } = cli.command {
        return directories::run(cli.repo.as_deref(), action);
    }
    ensure!(
        !(cli.execute && cli.print_prompt),
        "--execute 和 --print-prompt 不能同时使用。"
    );
    ensure!(
        !cli.no_cache.unwrap_or(false) || cli.execute,
        "--no-cache 须同时指定 --execute。"
    );
    let cache = if cli.print_prompt {
        Cache::preview()
    } else {
        Cache::new(cli.cache_dir.clone())?
    };
    cache.recover_codex_sessions().await?;
    if let Command::Batch(options) = &cli.command {
        return batch::run(options, &cli).await;
    }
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
    let root = locate_root(cli.repo.as_deref(), &cwd)?;
    let output = cli.output.unwrap_or_else(|| root.join("tmp/seedream"));
    let providers = Providers::load(cli.config.as_deref())?;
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
        Command::Batch(_) | Command::Cache { .. } | Command::Directories { .. } => unreachable!(),
    };
    for entry in &mut entries {
        if let Some(value) = &cli.provider {
            entry.task.provider = Some(value.clone());
        }
        if let Some(value) = &cli.model {
            entry.task.model = Some(value.clone());
        }
        if let Some(value) = &cli.complexity {
            entry.task.complexity = Some(value.clone());
        }
    }
    let template_task = &entries.first().context("缺少生图任务。")?.task;
    let templates = Templates::load_for_task(
        &root,
        cli.project.as_deref(),
        cli.template.as_deref(),
        Some(template_task),
    )?;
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
                request.print_prompt();
            } else {
                out.check_unused(None)?;
                request.print_preflight(&out.name);
            }
        }
        return Ok(());
    }
    let circuits = reliability::Circuits::default();
    for ((job, out), entry) in jobs.into_iter().zip(entries) {
        let mut retries =
            service::Retries::new(cli.retries.unwrap_or(3), providers.reliability(&job.spec));
        submit(
            &cache,
            &job,
            &out,
            cli.network.or(entry.network),
            &circuits,
            cli.no_cache.unwrap_or(false),
            &mut retries,
            None,
        )
        .await?;
    }
    Ok(())
}

async fn submit(
    cache: &Cache,
    job: &Prepared,
    out: &Output,
    network: Option<service::Network>,
    circuits: &reliability::Circuits,
    no_cache: bool,
    retries: &mut service::Retries,
    slots: Option<&service::RequestSlots>,
) -> Result<()> {
    let request = cache.request(&job.cache_key, &out.path("attempt"))?;
    let resume_key = request.is_recovery().then_some(job.cache_key.as_str());
    out.check_unused(resume_key)?;
    let connection = if request.needs_network(no_cache) {
        Some(service::connect(
            job,
            network,
            circuits,
            retries.policy,
            slots,
        )?)
    } else {
        None
    };
    // 排队期间只占用本机请求身份，拿到请求许可后才登记可能计费的尝试。
    let initial = match slots.filter(|_| connection.is_some()) {
        Some(slots) => Some(slots.acquire(retries).await?),
        None => None,
    };
    out.submit(job, resume_key, async {
        let (bytes, cache_hit, codex_session) = request
            .get_or_generate(no_cache, connection, job, retries, initial)
            .await?;
        Ok((bytes, cache_hit, retries.events.clone(), codex_session))
    })
    .await?;
    request.finish()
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
        Ok(cli) => tokio::runtime::Builder::new_current_thread()
            .enable_all()
            .build()
            .context("无法初始化网络运行环境。")
            .and_then(|runtime| runtime.block_on(run(cli))),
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
