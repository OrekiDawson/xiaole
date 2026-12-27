use std::{
    collections::{BTreeMap, HashSet},
    fs::{self, OpenOptions},
    io::Write,
    num::NonZeroUsize,
    path::{Path, PathBuf},
    thread,
};

use anyhow::{Context, Result, bail, ensure};
use clap::Args;
use serde::{Deserialize, Serialize};
use serde_json::Value;
use tempfile::NamedTempFile;

use crate::{
    Cli, Entry,
    artwork::{Output, Prepared, ReferenceSnapshots},
    cache::Cache,
    preflight,
    prompt::Templates,
    provider::Providers,
    reliability::{Circuits, Policy},
    service::{Network, Retries, RetryEvent},
    submit,
};

pub const HELP: &str = "每项填写 action（generate、edit 或 refine）及该子命令的字段。可指定 output，清单中的路径均相对清单目录。Provider 轮内额度配置见 tools/seedream/README.md。";
const MAX_ROUND_SIZE: usize = 5;

#[derive(Args)]
pub struct Options {
    manifest: PathBuf,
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
}

fn read_json<T: serde::de::DeserializeOwned>(path: &Path) -> Result<T> {
    let text = fs::read_to_string(path).context("无法读取批处理 JSON。")?;
    serde_json::from_str(text.trim_start_matches('\u{feff}')).map_err(|error| {
        anyhow::anyhow!(
            "批处理 JSON 无效（第 {} 行，第 {} 列）。",
            error.line(),
            error.column()
        )
    })
}

fn save_report(path: &Path, rows: &[Row]) -> Result<()> {
    let mut file = NamedTempFile::new_in(path.parent().context("批处理报告缺少目录。")?)?;
    serde_json::to_writer_pretty(&mut file, rows)?;
    writeln!(file)?;
    file.as_file().sync_all()?;
    file.persist(path).context("无法保存批处理报告。")?;
    Ok(())
}

fn parse_entry(value: &Value) -> Result<(Entry, Option<PathBuf>)> {
    let mut fields = value.as_object().context("任务须为 JSON 对象。")?.clone();
    let action = serde_json::from_value(fields.remove("action").unwrap_or_default())
        .context("任务须指定有效 action。")?;
    let network = serde_json::from_value(fields.remove("network").unwrap_or_default())
        .context("任务网络策略无效。")?;
    let output = serde_json::from_value(fields.remove("output").unwrap_or_default())
        .context("任务输出目录无效。")?;
    let task = serde_json::from_value(Value::Object(fields))
        .map_err(|_| anyhow::anyhow!("任务字段未知、缺失或取值无效，请查子命令帮助。"))?;
    Ok((
        Entry {
            action,
            task,
            network,
        },
        output,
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

fn run_round(
    mut pending: Vec<Job>,
    rows: &mut [Row],
    max_concurrency: usize,
    cache: &Cache,
    cli: &Cli,
    circuits: &Circuits,
) {
    while !pending.is_empty() {
        let mut active = Vec::new();
        let mut deferred = Vec::new();
        let mut provider_slots = BTreeMap::new();
        let mut request_keys = HashSet::new();
        for job in pending {
            let slots = provider_slots
                .entry(job.provider_endpoint.clone())
                .or_insert(0);
            if active.len() < max_concurrency
                && *slots < job.limit
                && request_keys.insert(job.request.cache_key.clone())
            {
                *slots += 1;
                active.push(job);
            } else {
                deferred.push(job);
            }
        }
        thread::scope(|scope| {
            let mut workers = Vec::with_capacity(active.len());
            for job in &active {
                let worker = thread::Builder::new().spawn_scoped(scope, move || {
                    let mut retries = Retries::new(cli.retries, job.policy);
                    let result = submit(
                        cache,
                        &job.request,
                        &job.out,
                        job.network,
                        circuits,
                        cli.no_cache,
                        &mut retries,
                    )
                    .and_then(|()| Completion::read(job.request.cache_key.clone(), &job.out));
                    (result, retries.events)
                });
                workers.push((job, worker));
            }
            for (job, worker) in workers {
                let outcome = worker.context("无法启动批处理任务。").and_then(|handle| {
                    handle
                        .join()
                        .map_err(|_| anyhow::anyhow!("任务线程异常结束。"))
                });
                let row = &mut rows[job.index];
                let result = outcome.and_then(|(result, retries)| {
                    row.retries = retries;
                    result
                });
                match result {
                    Ok(completed) => {
                        row.status = Status::Succeeded;
                        row.completed = Some(completed);
                        row.detail = "已保存图稿和生成记录。".into();
                    }
                    Err(error) => failed(row, error),
                }
            }
        });
        pending = deferred;
    }
}

pub fn run(options: &Options, cli: &Cli, cache: &Cache) -> Result<()> {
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
    let manifest = options
        .manifest
        .canonicalize()
        .context("找不到批量任务文件。")?;
    let inputs = manifest.parent().context("清单缺少目录。")?;
    let items: Vec<Value> = read_json(&manifest)?;
    ensure!(!items.is_empty(), "批量任务不能为空。");
    let root = crate::locate_root(cli.repo.as_deref(), &std::env::current_dir()?)?;
    let providers = Providers::load(cli.config.as_deref())?;
    let templates = Templates::load(&root, cli.project.as_deref(), cli.template.as_deref())?;
    let output = cli
        .output
        .clone()
        .unwrap_or_else(|| root.join("tmp/seedream"));
    let file_name = manifest.file_name().context("清单缺少文件名。")?;
    let sidecar = |suffix: &str| {
        let mut name = file_name.to_os_string();
        name.push(suffix);
        manifest.with_file_name(name)
    };
    let report_path = sidecar(".results.json");
    let _report_lock = if cli.execute {
        let path = sidecar(".batch.lock");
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
    let previous: Vec<Row> = if options.retry_failed {
        read_json(&report_path)?
    } else {
        Vec::new()
    };
    let mut rows: Vec<Row> = items
        .iter()
        .enumerate()
        .map(|(index, item)| Row {
            name: item.get("name").and_then(Value::as_str).map(str::to_owned),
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
        save_report(&report_path, &rows)?;
    }

    let mut names = HashSet::new();
    let circuits = Circuits::default();
    let mut snapshots = ReferenceSnapshots::default();
    let mut failures = 0;
    let multiple = items.len() > 1;
    for (round, items) in items.chunks(round_size).enumerate() {
        let mut jobs = Vec::new();
        let offset = round * round_size;
        if cli.execute {
            println!("开始第 {} 轮，共 {} 项。", round + 1, items.len());
        }
        for (position, item) in items.iter().enumerate() {
            let index = offset + position;
            let row = &mut rows[index];
            let duplicate = row
                .name
                .as_ref()
                .is_some_and(|name| !names.insert(name.to_ascii_lowercase()));
            let candidate = (|| -> Result<Option<Job>> {
                ensure!(!duplicate, "清单内有重复输出名。");
                let (mut entry, entry_output) = parse_entry(item)?;
                if let Some(value) = &cli.provider {
                    entry.task.provider = Some(value.clone());
                }
                if let Some(value) = &cli.model {
                    entry.task.model = Some(value.clone());
                }
                let entry_output = entry_output.map(|path| inputs.join(path));
                let (request, out) = preflight(
                    &entry,
                    &root,
                    inputs,
                    entry_output.as_deref().unwrap_or(&output),
                    &providers,
                    &templates,
                    cache,
                    &mut snapshots,
                )?;
                if let Some(previous) = &row.completed {
                    let image = out
                        .path("png")
                        .canonicalize()
                        .context("找不到已保存的画稿。")?;
                    ensure!(
                        previous.image == image
                            && out.completed_key(&request).as_deref()
                                == Some(previous.key.as_str()),
                        "已成功任务的请求或成图与上次报告不一致，请检查原始交付。"
                    );
                    row.detail = "已核对原有成图和生成记录。".into();
                    return Ok(None);
                }
                if cli.execute
                    && !cache.has_pending(&request.cache_key)
                    && let Some(key) = out.completed_key(&request)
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
                    out.check_unused(None)?;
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
                    return Ok(None);
                }
                let (provider_endpoint, limit) = providers.batch_limit(&request.spec)?;
                if limit == 0 {
                    bail!("{} 本机没有可用并发额度。", request.spec.provider);
                }
                let policy = providers.reliability(&request.spec);
                Ok(Some(Job {
                    index,
                    request,
                    out,
                    network: cli.network.or(entry.network),
                    limit,
                    provider_endpoint,
                    policy,
                }))
            })();
            match candidate {
                Ok(Some(job)) => jobs.push(job),
                Ok(None) => row.status = Status::Succeeded,
                Err(error) => failed(row, error),
            }
        }
        run_round(jobs, &mut rows, max_concurrency, cache, cli, &circuits);
        failures += rows[offset..offset + items.len()]
            .iter()
            .filter(|row| row.status == Status::Failed)
            .count();
        if cli.execute {
            save_report(&report_path, &rows)?;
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
