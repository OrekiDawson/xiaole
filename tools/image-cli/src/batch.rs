use std::{
    collections::{BTreeMap, HashSet},
    ffi::OsString,
    fs::{self, OpenOptions},
    io::Write,
    num::NonZeroUsize,
    path::{Path, PathBuf},
    sync::Arc,
};

use anyhow::{Context, Result, anyhow, bail, ensure};
use clap::{Args, Parser};
use serde::{Deserialize, Serialize};
use serde_json::Value;
use tempfile::NamedTempFile;
use tokio::{sync::Semaphore, task::JoinSet};
use xiaole_text::{Encoding, Text};

use crate::{
    Action, Cli, Command, Entry,
    artwork::{Output, Prepared, ReferenceSnapshots},
    cache::Cache,
    preflight,
    prompt::Templates,
    provider::Providers,
    reliability::{Circuits, Policy},
    service::{Network, RequestSlots, Retries, RetryEvent},
    submit,
};

pub const HELP: &str = "传入 JSON 数组、YAML 列表、TOML [[tasks]]，或在 -- 后用 --task 分隔各组单图命令。清单可设 defaults，条目覆盖默认值。显式 CLI 渠道、模型和网络可覆盖清单。文件内路径相对清单目录。";
const MAX_ROUND_SIZE: usize = 5;

#[derive(Args)]
pub struct Options {
    /// JSON、YAML 或 TOML 清单。
    #[arg(required_unless_present = "task_args")]
    manifest: Option<PathBuf>,
    /// 用 --task 分隔的单图命令，须放在 -- 后。
    #[arg(last = true, conflicts_with = "manifest")]
    task_args: Vec<OsString>,
    /// 指定结果报告路径。清单默认使用同路径的 .results.json，命令行任务默认 batch.results.json。
    #[arg(long)]
    report: Option<PathBuf>,
    /// 指定现有无 BOM 报告的实际编码（如 GBK）。新建报告仍使用 UTF-8。
    #[arg(long)]
    report_encoding: Option<Encoding>,
    /// 每轮任务数，最多 5 项。整轮结束后自动启动下一轮。
    #[arg(long, default_value = "5")]
    round_size: NonZeroUsize,
    /// 本机轮内实际并发上限，最多 5，仍受各 Provider 分配额度限制。
    #[arg(long, default_value = "5")]
    max_concurrency: NonZeroUsize,
    /// 根据同一清单的上次报告重跑失败或尚未完成的任务。
    #[arg(long)]
    retry_failed: bool,
}

#[derive(Clone, Copy, PartialEq, Eq, Deserialize, Serialize)]
#[serde(rename_all = "snake_case")]
enum Status {
    Pending,
    Succeeded,
    Failed,
}

#[derive(Deserialize, Serialize)]
struct Row {
    name: Option<String>,
    round: usize,
    status: Status,
    detail: String,
    #[serde(default)]
    retries: Vec<RetryEvent>,
    #[serde(default)]
    completed: Option<Completion>,
    #[serde(default)]
    verify_previous_success: bool,
}

#[derive(Deserialize, Serialize)]
struct Completion {
    key: String,
    image: PathBuf,
}

impl Completion {
    fn read(key: String, out: &Output) -> Result<Self> {
        Ok(Self {
            key,
            image: out
                .path("png")
                .canonicalize()
                .context("找不到已保存的画稿。")?,
        })
    }
}

struct Job {
    index: usize,
    request: Prepared,
    out: Output,
    network: Option<Network>,
    limit: usize,
    provider_endpoint: reqwest::Url,
    policy: Policy,
    cache: Cache,
    no_cache: bool,
    retries: u8,
}

enum Item {
    Manifest(Value),
    Args(Vec<OsString>),
}

impl Item {
    fn name(&self) -> Option<String> {
        match self {
            Self::Manifest(value) => value.get("name").and_then(Value::as_str).map(str::to_owned),
            Self::Args(args) => args.iter().enumerate().find_map(|(index, arg)| {
                let arg = arg.to_str()?;
                if arg == "--name" {
                    args.get(index + 1)?.to_str().map(str::to_owned)
                } else {
                    arg.strip_prefix("--name=").map(str::to_owned)
                }
            }),
        }
    }
}

#[derive(Default, Deserialize)]
#[serde(default, deny_unknown_fields)]
struct Overrides {
    repo: Option<PathBuf>,
    project: Option<PathBuf>,
    template: Option<PathBuf>,
    output: Option<PathBuf>,
    config: Option<PathBuf>,
    cache_dir: Option<PathBuf>,
    no_cache: Option<bool>,
    retries: Option<u8>,
}

fn suffix(path: &Path, ending: &str) -> Result<PathBuf> {
    let mut name = path
        .file_name()
        .context("批处理路径缺少文件名。")?
        .to_os_string();
    name.push(ending);
    Ok(path.with_file_name(name))
}

fn read_manifest(path: &Path) -> Result<Vec<Item>> {
    #[derive(Deserialize)]
    #[serde(untagged)]
    enum TaskList {
        List(Vec<Value>),
        Group(Group),
    }
    #[derive(Deserialize)]
    #[serde(deny_unknown_fields)]
    struct Group {
        #[serde(default)]
        defaults: serde_json::Map<String, Value>,
        tasks: Vec<Value>,
    }
    let source = xiaole_text::Text::read(path).context("无法读取批处理清单。")?;
    let list: TaskList =
        crate::parse_document(path, &source.content).context("批处理清单无效。")?;
    let items = match list {
        TaskList::List(tasks) => tasks,
        TaskList::Group(Group { defaults, tasks }) => tasks
            .into_iter()
            .map(|item| match item {
                Value::Object(fields) => {
                    let mut merged = defaults.clone();
                    merged.extend(fields);
                    Value::Object(merged)
                }
                item => item,
            })
            .collect(),
    };
    Ok(items.into_iter().map(Item::Manifest).collect())
}

fn read_args(args: &[OsString]) -> Result<Vec<Item>> {
    let Some((marker, args)) = args.split_first() else {
        bail!("请指定批处理清单，或在 -- 后提供 --task 单图命令。");
    };
    ensure!(marker == "--task", "请用 --task 开始每组单图命令。");
    Ok(args
        .split(|arg| arg == "--task")
        .map(|group| Item::Args(group.to_vec()))
        .collect())
}

fn read_report(text: &Text) -> Result<Vec<Row>> {
    serde_json::from_str(&text.content).map_err(|error| {
        anyhow::anyhow!(
            "批处理 JSON 无效（第 {} 行，第 {} 列）。",
            error.line(),
            error.column()
        )
    })
}

fn save_report(path: &Path, rows: &[Row], original: Option<&Text>) -> Result<()> {
    let mut text = serde_json::to_string_pretty(rows)?;
    text.push('\n');
    let bytes = match original {
        Some(previous) => previous
            .encode(&text)
            .context("无法保留批处理报告的原编码。")?,
        None => text.into_bytes(),
    };
    let mut file = NamedTempFile::new_in(path.parent().context("批处理报告缺少目录。")?)?;
    file.write_all(&bytes)?;
    file.as_file().sync_all()?;
    file.persist(path).context("无法保存批处理报告。")?;
    Ok(())
}

fn parse_entry(item: &Item) -> Result<(Entry, Overrides)> {
    let value = match item {
        Item::Manifest(value) => value,
        Item::Args(args) => {
            let parsed = Cli::try_parse_from(
                std::iter::once(OsString::from("xiaole-image")).chain(args.iter().cloned()),
            )
            .map_err(|error| anyhow!("{error}"))?;
            ensure!(
                !parsed.execute && !parsed.print_prompt,
                "--execute 与 --print-prompt 须在批次层指定。"
            );
            let (action, mut task) = match parsed.command {
                Command::Generate(task) => (Action::Generate, task),
                Command::Edit(task) => (Action::Edit, task),
                Command::Refine(task) => (Action::Refine, task),
                _ => bail!("--task 只接受 generate、edit 或 refine。"),
            };
            task.provider = parsed.provider;
            task.model = parsed.model;
            task.complexity = parsed.complexity;
            return Ok((
                Entry {
                    action,
                    task,
                    network: parsed.network,
                },
                Overrides {
                    repo: parsed.repo,
                    project: parsed.project,
                    template: parsed.template,
                    output: parsed.output,
                    config: parsed.config,
                    cache_dir: parsed.cache_dir,
                    no_cache: parsed.no_cache,
                    retries: parsed.retries,
                },
            ));
        }
    };
    let mut fields = value.as_object().context("单项任务须为对象。")?.clone();
    let action = serde_json::from_value(fields.remove("action").unwrap_or_default())
        .context("任务须指定有效 action。")?;
    let network = serde_json::from_value(fields.remove("network").unwrap_or_default())
        .context("任务网络策略无效。")?;
    let options: serde_json::Map<String, Value> = [
        "repo",
        "project",
        "template",
        "output",
        "config",
        "cache_dir",
        "no_cache",
        "retries",
    ]
    .into_iter()
    .filter_map(|key| fields.remove(key).map(|value| (key.to_owned(), value)))
    .collect();
    let options = serde_json::from_value(Value::Object(options)).context("单项执行选项无效。")?;
    let task = serde_json::from_value(Value::Object(fields))
        .map_err(|_| anyhow::anyhow!("任务字段未知、缺失或取值无效，请查子命令帮助。"))?;
    Ok((
        Entry {
            action,
            task,
            network,
        },
        options,
    ))
}

fn failed(row: &mut Row, error: anyhow::Error) {
    row.status = Status::Failed;
    row.detail = format!("{error:#}");
    eprintln!(
        "第 {} 轮 {}：{}",
        row.round,
        row.name.as_deref().unwrap_or("未命名任务"),
        row.detail
    );
}

async fn run_round(
    jobs: Vec<Job>,
    rows: &mut [Row],
    max_concurrency: usize,
    circuits: &Arc<Circuits>,
) {
    let total = Arc::new(Semaphore::new(max_concurrency));
    let mut limits = BTreeMap::new();
    for job in &jobs {
        let limit = limits
            .entry(job.provider_endpoint.clone())
            .or_insert(job.limit);
        *limit = (*limit).min(job.limit);
    }
    let provider_slots: BTreeMap<_, _> = limits
        .into_iter()
        .map(|(endpoint, limit)| (endpoint, Arc::new(Semaphore::new(limit))))
        .collect();
    let mut request_slots = BTreeMap::new();
    let mut workers = JoinSet::new();
    let mut indexes = Vec::new();
    for job in jobs {
        let provider = Arc::clone(&provider_slots[&job.provider_endpoint]);
        if provider.available_permits() == 0 {
            failed(
                &mut rows[job.index],
                anyhow!("{} 本机没有可用并发额度。", job.request.spec.provider),
            );
            continue;
        }
        let slots = RequestSlots {
            total: Arc::clone(&total),
            provider,
        };
        let identity = Arc::clone(
            request_slots
                .entry(job.request.cache_key.clone())
                .or_insert_with(|| Arc::new(Semaphore::new(1))),
        );
        let circuits = Arc::clone(circuits);
        indexes.push(job.index);
        workers.spawn(async move {
            let mut retries = Retries::new(job.retries, job.policy);
            let result = async {
                let remaining = retries.remaining().context("已达单任务总超时。")?;
                let _identity = tokio::time::timeout(remaining, identity.acquire())
                    .await
                    .context("等待相同请求完成时达到单任务总超时。")??;
                submit(
                    &job.cache,
                    &job.request,
                    &job.out,
                    job.network,
                    &circuits,
                    job.no_cache,
                    &mut retries,
                    Some(&slots),
                )
                .await?;
                Completion::read(job.request.cache_key, &job.out)
            }
            .await;
            (job.index, result, retries.events)
        });
    }
    while let Some(joined) = workers.join_next().await {
        if let Ok((index, result, retries)) = joined {
            let row = &mut rows[index];
            row.retries = retries;
            match result {
                Ok(completed) => {
                    row.status = Status::Succeeded;
                    row.completed = Some(completed);
                    row.detail = "已保存图稿和生成记录。".into();
                }
                Err(error) => failed(row, error),
            }
        }
    }
    for index in indexes {
        if rows[index].status == Status::Pending {
            failed(&mut rows[index], anyhow!("异步任务异常结束。"));
        }
    }
}

fn prefer<T>(file_task: bool, task: Option<T>, cli: Option<T>) -> Option<T> {
    if file_task {
        cli.or(task)
    } else {
        task.or(cli)
    }
}

pub async fn run(options: &Options, cli: &Cli) -> Result<()> {
    let round_size = options.round_size.get();
    let max_concurrency = options.max_concurrency.get();
    ensure!(
        !options.retry_failed || cli.execute,
        "--retry-failed 须同时指定 --execute。"
    );
    ensure!(round_size <= MAX_ROUND_SIZE, "--round-size 最大为 5。");
    ensure!(
        max_concurrency <= MAX_ROUND_SIZE,
        "--max-concurrency 最大为 5。"
    );
    let cwd = std::env::current_dir().context("无法打开当前目录。")?;
    let manifest = options
        .manifest
        .as_ref()
        .map(|path| path.canonicalize())
        .transpose()
        .context("找不到批量任务文件。")?;
    let (items, inputs, report_base) = match &manifest {
        Some(path) => (
            read_manifest(path)?,
            path.parent().context("清单缺少目录。")?,
            path.clone(),
        ),
        None => (
            read_args(&options.task_args)?,
            cwd.as_path(),
            cwd.join("batch"),
        ),
    };
    ensure!(!items.is_empty(), "批量任务不能为空。");
    let report_path = match &options.report {
        Some(path) => cwd.join(path),
        None => suffix(&report_base, ".results.json")?,
    };
    ensure!(
        report_path
            .file_name()
            .and_then(|name| name.to_str())
            .is_some_and(|name| name.ends_with(".results.json")),
        "批处理报告文件名须以 .results.json 结尾。"
    );
    ensure!(
        !report_path
            .canonicalize()
            .ok()
            .as_ref()
            .is_some_and(|path| manifest.as_ref() == Some(path)),
        "批处理报告不能覆盖清单。"
    );
    let _report_lock = if cli.execute {
        let path = match &options.report {
            Some(_) => suffix(&report_path, ".lock")?,
            None => suffix(&report_base, ".batch.lock")?,
        };
        fs::create_dir_all(report_path.parent().context("批处理报告缺少目录。")?)?;
        let lock = OpenOptions::new()
            .read(true)
            .write(true)
            .create(true)
            .truncate(false)
            .open(path)?;
        lock.try_lock().context("该批清单正在执行或无法锁定。")?;
        Some(lock)
    } else {
        None
    };
    let original_report = if cli.execute {
        Text::read_record_as(&report_path, options.report_encoding)?
    } else {
        None
    };
    let previous = if options.retry_failed {
        read_report(original_report.as_ref().context("找不到批处理报告。")?)?
    } else {
        Vec::new()
    };
    let mut rows: Vec<Row> = items
        .iter()
        .enumerate()
        .map(|(index, item)| Row {
            name: item.name(),
            round: index / round_size + 1,
            status: Status::Pending,
            detail: String::new(),
            retries: Vec::new(),
            completed: None,
            verify_previous_success: false,
        })
        .collect();
    if options.retry_failed {
        ensure!(
            previous.len() == rows.len()
                && previous
                    .iter()
                    .zip(&rows)
                    .all(|(old, new)| old.name == new.name),
            "失败项重跑要求清单保留原任务顺序和名称。请在原位置修正失败任务。"
        );
    }
    if cli.execute {
        for (row, old) in rows.iter_mut().zip(previous) {
            row.verify_previous_success =
                old.verify_previous_success || old.status == Status::Succeeded;
            row.completed = old.completed;
            row.retries = old.retries;
        }
        save_report(&report_path, &rows, original_report.as_ref())?;
    }

    let mut outputs = HashSet::new();
    let circuits = Arc::new(Circuits::default());
    let mut snapshots = ReferenceSnapshots::default();
    let mut failures = 0;
    for (round, items) in items.chunks(round_size).enumerate() {
        let mut jobs = Vec::new();
        let offset = round * round_size;
        if cli.execute {
            println!("开始第 {} 轮，共 {} 项。", round + 1, items.len());
        }
        for (position, item) in items.iter().enumerate() {
            let index = offset + position;
            let row = &mut rows[index];
            let candidate = (|| -> Result<Option<Job>> {
                let (mut entry, task) = parse_entry(item)?;
                let file_task = matches!(item, Item::Manifest(_));
                entry.task.provider =
                    prefer(file_task, entry.task.provider.take(), cli.provider.clone());
                entry.task.model = prefer(file_task, entry.task.model.take(), cli.model.clone());
                entry.task.complexity = prefer(
                    file_task,
                    entry.task.complexity.take(),
                    cli.complexity.clone(),
                );
                let resolve_path = |local: Option<PathBuf>, global: Option<&Path>| {
                    prefer(
                        file_task,
                        local.map(|path| inputs.join(path)),
                        global.map(Path::to_path_buf),
                    )
                };
                let repo = resolve_path(task.repo, cli.repo.as_deref());
                let root = crate::locate_root(repo.as_deref(), &cwd)?;
                let config = resolve_path(task.config, cli.config.as_deref());
                let project = resolve_path(task.project, cli.project.as_deref());
                let template = resolve_path(task.template, cli.template.as_deref());
                let providers = Providers::load(config.as_deref())?;
                let templates = Templates::load_for_task(
                    &root,
                    project.as_deref(),
                    template.as_deref(),
                    Some(&entry.task),
                )?;
                // 清单原有的逐项输出路径优先于批次的默认输出目录。
                let output = task
                    .output
                    .map(|path| inputs.join(path))
                    .or_else(|| cli.output.clone())
                    .unwrap_or_else(|| root.join("tmp/seedream"));
                let cache = if cli.print_prompt {
                    Cache::preview()
                } else {
                    Cache::new(resolve_path(task.cache_dir, cli.cache_dir.as_deref()))?
                };
                let (request, out) = preflight(
                    &entry,
                    &root,
                    inputs,
                    &output,
                    &providers,
                    &templates,
                    &cache,
                    &mut snapshots,
                )?;
                let path = std::path::absolute(out.path("png"))?;
                let path = path.to_str().context("输出路径须为 Unicode。")?;
                let key = if cfg!(windows) {
                    path.to_lowercase()
                } else {
                    path.to_owned()
                };
                ensure!(outputs.insert(key), "清单内有重复输出路径。");
                if let Some(previous) = &row.completed {
                    let image = out
                        .path("png")
                        .canonicalize()
                        .context("找不到已保存的画稿。")?;
                    ensure!(
                        previous.image == image
                            && out.completed_key(&request)?.as_deref()
                                == Some(previous.key.as_str()),
                        "已成功任务的请求或成图与上次报告不一致，请检查原始交付。"
                    );
                    row.detail = "已核对原有成图和生成记录。".into();
                    return Ok(None);
                }
                if cli.execute
                    && !cache.has_pending(&request.cache_key)
                    && let Some(key) = out.completed_key(&request)?
                {
                    row.completed = Some(Completion::read(key, &out)?);
                    row.detail = "同版成图和生成记录齐全，已跳过。".into();
                    return Ok(None);
                }
                ensure!(
                    !row.verify_previous_success,
                    "无法验证上次成功记录，请检查原始交付。"
                );
                if !cli.execute {
                    if cli.print_prompt {
                        if index > 0 {
                            println!();
                        }
                        println!("=== {} · {} ===", index + 1, out.name);
                        request.print_prompt();
                    } else {
                        out.check_unused(None)?;
                        request.print_preflight(&out.name);
                    }
                    return Ok(None);
                }
                let (provider_endpoint, limit) = providers.batch_limit(&request.spec)?;
                let policy = providers.reliability(&request.spec);
                Ok(Some(Job {
                    index,
                    request,
                    out,
                    network: prefer(file_task, entry.network, cli.network),
                    limit,
                    provider_endpoint,
                    policy,
                    cache,
                    no_cache: prefer(file_task, task.no_cache, cli.no_cache).unwrap_or(false),
                    retries: prefer(file_task, task.retries, cli.retries).unwrap_or(3),
                }))
            })();
            match candidate {
                Ok(Some(job)) => jobs.push(job),
                Ok(None) => row.status = Status::Succeeded,
                Err(error) => failed(row, error),
            }
        }
        run_round(jobs, &mut rows, max_concurrency, &circuits).await;
        failures += rows[offset..offset + items.len()]
            .iter()
            .filter(|row| row.status == Status::Failed)
            .count();
        if cli.execute {
            save_report(&report_path, &rows, original_report.as_ref())?;
        }
    }
    if cli.execute {
        println!("批处理结果已保存 · {}", report_path.display());
    }
    ensure!(
        failures == 0,
        "本批有 {failures} 项失败。其他已完成任务可以继续使用。"
    );
    Ok(())
}
