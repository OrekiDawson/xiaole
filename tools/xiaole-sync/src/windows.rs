use crate::{Options, git, mirror};
use anyhow::{Context, Result, ensure};
use serde::{Deserialize, Serialize};
use std::{
    collections::{BTreeMap, BTreeSet},
    fs::{self, File, Metadata, OpenOptions, TryLockError},
    io::{self, BufRead, BufReader, Read, Write},
    os::windows::process::CommandExt,
    path::{Component, Path, PathBuf},
    process::{Command, Stdio},
    thread,
    time::{Duration, Instant},
};

use xiaole_text::{Encoding, Text};

const SOURCE: &str = "https://github.com/OrekiDawson/xiaole.git";
const UTF8_STATE_PREFIX: &[u8] = br#"{"text_encoding":"utf-8","#;

#[derive(Deserialize, Serialize)]
struct SyncedFile {
    blob: String,
    #[serde(default)]
    digest: Option<[u8; 32]>,
}

#[derive(Deserialize, Serialize)]
struct State {
    #[serde(default, skip_serializing_if = "Option::is_none")]
    text_encoding: Option<String>,
    destination: PathBuf,
    commit: String,
    files: BTreeMap<String, SyncedFile>,
}

fn allowed(path: &str, chapters: &BTreeSet<&str>) -> bool {
    let parts: Vec<_> = path.split('/').collect();
    let file = parts.last().unwrap_or(&"");
    let extension = file
        .rsplit_once('.')
        .map(|(_, ext)| ext.to_ascii_lowercase());
    let Some(extension) = extension.as_deref() else {
        return false;
    };
    let markdown = matches!(extension, "md" | "markdown");
    let image = matches!(
        extension,
        "png" | "apng" | "jpg" | "jpeg" | "webp" | "gif" | "svg" | "avif"
    );
    if !markdown && !image {
        return false;
    }
    if parts.len() > 1 && !chapters.contains(parts[0]) {
        return false;
    }
    for part in &parts {
        let (stem, _) = part.rsplit_once('.').unwrap_or((part, ""));
        if part.starts_with('.')
            || part.contains(['\\', ':'])
            || matches!(
                part.to_ascii_lowercase().as_str(),
                "tools"
                    | "tests"
                    | "cache"
                    | "caches"
                    | "tmp"
                    | "temp"
                    | "node_modules"
                    | "__pycache__"
                    | "target"
            )
            || matches!(
                stem.to_ascii_lowercase().as_str(),
                "secrets" | "secret" | "credentials" | "credential" | "password" | "token"
            )
            || matches!(
                *part,
                "创作归档"
                    | "归档"
                    | "临时"
                    | "缓存"
                    | "制作验证"
                    | "首页服装精修"
                    | "图板复算"
                    | "动作校样"
            )
            || ["密码", "密钥", "凭据", "旧候选"]
                .iter()
                .any(|word| part.contains(word))
            || part.ends_with("分层工程")
        {
            return false;
        }
    }
    !image
        || !["原始回图", "局部合成蒙版", "衣料编辑输入", "校样", "候选"]
            .iter()
            .any(|word| file.contains(word))
}

fn main_files(repository: &Path, commit: &str) -> Result<BTreeMap<String, String>> {
    let output = git::output(repository, &["ls-tree", "-rz", "--full-tree", commit])?;
    ensure!(output.ends_with(&[0]), "Git 未返回完整绘本清单");
    let mut tracked = BTreeMap::new();
    for line in git::records(&output)? {
        let (header, path) = line.split_once('\t').context("Git 文件条目缺少路径")?;
        let Some(blob) = header
            .strip_prefix("100644 blob ")
            .or_else(|| header.strip_prefix("100755 blob "))
        else {
            continue;
        };
        tracked.insert(path, blob);
    }
    let mut chapters = BTreeSet::from(["docs", "source", "动画"]);
    chapters.extend(tracked.keys().filter_map(|path| {
        let (chapter, tail) = path.split_once('/')?;
        (tail == "README.md").then_some(chapter)
    }));
    let files: BTreeMap<_, _> = tracked
        .into_iter()
        .filter(|(path, _)| allowed(path, &chapters))
        .map(|(path, blob)| (path.to_owned(), blob.to_owned()))
        .collect();
    ensure!(
        files.contains_key("README.md") && files.keys().any(|p| p.starts_with("source/")),
        "源提交缺少绘本首页或素材目录"
    );
    Ok(files)
}

fn refresh(repository: &Path) -> Result<String> {
    let actual = git::output(repository, &["remote", "get-url", "origin"])?;
    ensure!(
        std::str::from_utf8(&actual)?.trim_end() == SOURCE,
        "origin 须指向小乐的 GitHub 仓库"
    );
    git::capture(
        git::fetch(repository),
        &[
            "--quiet",
            "--no-tags",
            "--no-prune",
            "--no-recurse-submodules",
            "origin",
            "+refs/heads/main:refs/remotes/origin/main",
        ],
    )?;
    let id = git::output(
        repository,
        &["rev-parse", "--verify", "refs/remotes/origin/main^{commit}"],
    )?;
    Ok(String::from_utf8(id)?.trim_end().to_owned())
}

fn metadata(path: &Path) -> Result<Option<Metadata>> {
    match fs::symlink_metadata(path) {
        Ok(info) => {
            use std::os::windows::fs::MetadataExt;
            ensure!(
                info.file_attributes() & 0x400 == 0,
                "同步路径含重解析点：{}",
                path.display()
            );
            ensure!(
                !info.file_type().is_symlink(),
                "同步路径含符号链接：{}",
                path.display()
            );
            Ok(Some(info))
        }
        Err(error) if error.kind() == io::ErrorKind::NotFound => Ok(None),
        Err(error) => Err(error).with_context(|| format!("无法读取 {}", path.display())),
    }
}

fn materialize(repository: &Path, files: &BTreeMap<&String, &String>, stage: &Path) -> Result<()> {
    let mut wants = tempfile::tempfile()?;
    for blob in files.values().collect::<BTreeSet<_>>() {
        writeln!(wants, "{blob}")?;
    }
    use std::io::Seek;
    wants.rewind()?;
    let availability = git::process(repository)
        .args(["cat-file", "--batch-check"])
        .stdin(Stdio::from(wants))
        .output()?;
    ensure!(availability.status.success(), "Git 无法检查同步素材缓存");
    let mut missing = tempfile::tempfile()?;
    let mut missing_count = 0;
    for line in std::str::from_utf8(&availability.stdout)?.lines() {
        if let Some(blob) = line.strip_suffix(" missing") {
            writeln!(missing, "{blob}")?;
            missing_count += 1;
        }
    }
    if missing_count > 0 {
        missing.rewind()?;
        // The exact blob wants do not need a commit walk in a partial clone.
        let result = git::fetch_blobs(repository)
            .args([
                "--quiet",
                "--no-tags",
                "--no-write-fetch-head",
                "--no-recurse-submodules",
                "--filter=blob:none",
                "origin",
                "--stdin",
            ])
            .stdin(Stdio::from(missing))
            .output()?;
        if !result.status.success() {
            let summary = git::stderr_summary(&result.stderr)?;
            anyhow::bail!("GitHub 素材下载失败：{summary}");
        }
    }
    let mut reader = git::process(repository)
        .args(["cat-file", "--batch"])
        .stdin(Stdio::piped())
        .stdout(Stdio::piped())
        .spawn()?;
    let mut input = reader.stdin.take().context("Git 素材读取器没有输入管道")?;
    let mut output = BufReader::new(reader.stdout.take().context("Git 素材读取器没有输出管道")?);
    let result = (|| -> Result<()> {
        for (path, blob) in files {
            let target = stage.join(path);
            fs::create_dir_all(target.parent().context("素材缺少父目录")?)?;
            writeln!(input, "{blob}")?;
            input.flush()?;
            let mut header = String::new();
            output.read_line(&mut header)?;
            let len: u64 = header
                .trim_end()
                .strip_prefix(&format!("{blob} blob "))
                .with_context(|| format!("Git 素材无法读取：{path}"))?
                .parse()?;
            let mut file = File::create(&target)?;
            ensure!(
                io::copy(&mut output.by_ref().take(len), &mut file)? == len,
                "Git 素材传输不完整：{path}"
            );
            let mut delimiter = [0];
            output.read_exact(&mut delimiter)?;
            ensure!(delimiter == [b'\n'], "Git 素材流的边界无效");
        }
        Ok(())
    })();
    drop(input);
    drop(output);
    let status = reader.wait()?;
    result?;
    ensure!(status.success(), "Git 素材读取失败");
    Ok(())
}

fn robocopy_path(path: &Path) -> Result<PathBuf> {
    use std::path::Prefix;
    let Some(Component::Prefix(prefix)) = path.components().next() else {
        return Ok(path.to_owned());
    };
    let text = path.to_str().context("Robocopy 路径须为 Unicode")?;
    // Robocopy adds its own long-path prefix and misreads paths already prefixed by canonicalize().
    match prefix.kind() {
        Prefix::VerbatimDisk(_) => Ok(PathBuf::from(&text[4..])),
        Prefix::VerbatimUNC(_, _) => Ok(PathBuf::from(format!(r"\\{}", &text[8..]))),
        _ => Ok(path.to_owned()),
    }
}

fn copy_delta(stage: &Path, destination: &Path) -> Result<()> {
    let diagnostics_dir = tempfile::tempdir()?;
    let diagnostics = diagnostics_dir.path().join("robocopy.log");
    let mut log_argument = std::ffi::OsString::from("/UNILOG:");
    log_argument.push(robocopy_path(&diagnostics)?);
    let result = Command::new("robocopy.exe")
        .creation_flags(CREATE_NO_WINDOW)
        .arg(robocopy_path(stage)?)
        .arg(robocopy_path(destination)?)
        .args([
            "/E",
            "/COPY:DAT",
            "/DCOPY:D",
            "/IS",
            "/IT",
            "/XJ",
            "/R:2",
            "/W:3",
            "/NP",
            "/NFL",
            "/NDL",
            "/NJH",
            "/NJS",
        ])
        .arg(log_argument)
        .stdout(Stdio::null())
        .stderr(Stdio::null())
        .status()
        .context("无法启动 Robocopy")?;
    if !result.code().is_some_and(|code| (0..8).contains(&code)) {
        let bytes = fs::read(&diagnostics)
            .with_context(|| format!("Robocopy 复制失败（{result}），无法读取 Unicode 诊断"))?;
        let output = Text::decode(&bytes, Some(Encoding::Utf16Le))
            .with_context(|| format!("Robocopy 复制失败（{result}），Unicode 诊断解码失败"))?;
        anyhow::bail!("Robocopy 复制失败（{result}）：{}", output.content.trim());
    }
    Ok(())
}

const CREATE_NO_WINDOW: u32 = 0x0800_0000;
const INTERVAL: Duration = Duration::from_secs(10 * 60);

fn default_state_dir() -> Result<PathBuf> {
    Ok(dirs::cache_dir()
        .context("无法定位本机缓存目录")?
        .join("XiaoleDriveSync"))
}

fn outside_worktree(path: &Path) -> Result<PathBuf> {
    let path = std::path::absolute(path)?;
    let mut ancestor = path.as_path();
    while !ancestor.try_exists()? {
        ancestor = ancestor.parent().context("同步路径缺少可用的父目录")?;
    }
    let root = ancestor.canonicalize()?;
    ensure!(
        root.is_dir(),
        "同步路径的现存部分不是目录：{}",
        root.display()
    );
    let git = git::process(&root)
        .env("LC_ALL", "C")
        .env_remove("GIT_DIR")
        .env_remove("GIT_WORK_TREE")
        .env_remove("GIT_CEILING_DIRECTORIES")
        .args([
            "rev-parse",
            "--is-inside-work-tree",
            "--is-inside-git-dir",
            "--is-bare-repository",
        ])
        .output()
        .context("无法检查同步路径的 Git 归属")?;
    if git.status.success() {
        ensure!(
            std::str::from_utf8(&git.stdout)?
                .lines()
                .all(|line| line == "false"),
            "同步路径不能位于 Git 工作树或仓库内：{}",
            path.display()
        );
    } else if !git.stderr.starts_with(b"fatal: not a git repository") {
        let diagnostic = std::str::from_utf8(&git.stderr).context("Git 的 C 诊断无法解码")?;
        anyhow::bail!(
            "无法确认同步路径位于 Git 仓库之外：{}",
            diagnostic.trim_end()
        );
    }
    Ok(root.join(path.strip_prefix(ancestor)?))
}

fn lock_file(path: &Path) -> Result<Option<File>> {
    let file = OpenOptions::new()
        .read(true)
        .write(true)
        .create(true)
        .truncate(false)
        .open(path)?;
    match file.try_lock() {
        Ok(()) => Ok(Some(file)),
        Err(TryLockError::WouldBlock) => Ok(None),
        Err(TryLockError::Error(error)) => Err(error.into()),
    }
}

#[derive(Default, Debug, PartialEq, Eq)]
struct Counts {
    added: usize,
    updated: usize,
    deleted: usize,
}

impl Counts {
    fn summary(&self) -> Option<String> {
        (self.added + self.updated + self.deleted > 0).then(|| {
            format!(
                "新增 {}，修改 {}，删除 {}",
                self.added, self.updated, self.deleted
            )
        })
    }
}

pub(super) fn short_error(error: &anyhow::Error) -> String {
    let detail = format!("{error:#}");
    detail
        .split_whitespace()
        .collect::<Vec<_>>()
        .join(" ")
        .chars()
        .take(480)
        .collect()
}

fn record(log: &Path, message: &str) -> Result<()> {
    const MAX_LOG_BYTES: u64 = 32 * 1024;
    let line = format!("{} {message}\n", chrono::Local::now().to_rfc3339());
    let len = match fs::metadata(log) {
        Ok(info) => info.len(),
        Err(error) if error.kind() == io::ErrorKind::NotFound => 0,
        Err(error) => return Err(error.into()),
    };
    let mut file = if len + line.len() as u64 > MAX_LOG_BYTES {
        File::create(log)?
    } else {
        OpenOptions::new().create(true).append(true).open(log)?
    };
    file.write_all(line.as_bytes())?;
    Ok(())
}

fn log_cycle(log: &Path, last_error: &mut Option<String>, result: Result<Counts>) -> Result<()> {
    match result {
        Ok(counts) => {
            *last_error = None;
            if let Some(summary) = counts.summary() {
                record(log, &summary)?;
            }
        }
        Err(error) => {
            let message = short_error(&error);
            if last_error.as_deref() != Some(message.as_str()) {
                record(log, &format!("同步失败：{message}"))?;
                *last_error = Some(message);
            }
        }
    }
    Ok(())
}

pub(super) fn run(options: &Options) -> Result<()> {
    let default_dir = default_state_dir()?;
    let state_dir = options.state_dir.as_deref().unwrap_or(&default_dir);
    if options.background {
        outside_worktree(state_dir)?;
        outside_worktree(&default_dir)?;
        if let Some(path) = &options.destination {
            outside_worktree(path)?;
        }
        let mut worker = Command::new(std::env::current_exe()?);
        worker
            .creation_flags(CREATE_NO_WINDOW)
            .stdin(Stdio::null())
            .stdout(Stdio::null())
            .stderr(Stdio::null())
            .env("GIT_TERMINAL_PROMPT", "0")
            .env("GCM_INTERACTIVE", "Never")
            .arg("--watch")
            .arg("--repository")
            .arg(&options.repository);
        if let Some(path) = &options.destination {
            worker.arg("--destination").arg(path);
        }
        worker.arg("--state-dir").arg(state_dir);
        worker.spawn().context("无法启动后台同步")?;
        return Ok(());
    }
    if !options.watch {
        if let Some(summary) = sync_once(options, state_dir)?.summary() {
            println!("{summary}");
        }
        return Ok(());
    }

    let default_dir = outside_worktree(&default_dir)?;
    fs::create_dir_all(&default_dir)?;
    let Some(_worker_lock) = lock_file(&default_dir.join("background.lock"))? else {
        return Ok(());
    };
    let log = default_dir.join("sync.log");
    let mut last_error = None;
    loop {
        let start = Instant::now();
        let _ = log_cycle(&log, &mut last_error, sync_once(options, state_dir));
        thread::sleep(INTERVAL.saturating_sub(start.elapsed()));
    }
}

fn destination(explicit: Option<&Path>) -> Result<PathBuf> {
    let mirrors = mirror::active_mirrors()?;
    match explicit {
        Some(path) => {
            ensure!(
                path.is_absolute() && path.file_name().is_some_and(|name| name == "小乐"),
                "--destination 须指定 Google Drive 镜像下的『小乐』目录"
            );
            if let Some(info) = metadata(path)? {
                ensure!(info.is_dir(), "同步目标不是目录");
            }
            let parent = path
                .parent()
                .context("同步目标需要父目录")?
                .canonicalize()?;
            ensure!(
                mirrors.contains(&parent),
                "同步目标必须直接位于已启用的 Google Drive 镜像下"
            );
            outside_worktree(&parent.join("小乐"))
        }
        None => {
            ensure!(
                mirrors.len() == 1,
                "存在多个 Google Drive 镜像，请用 --destination 指定『小乐』目录"
            );
            let path = mirrors[0].join("小乐");
            if let Some(info) = metadata(&path)? {
                ensure!(info.is_dir(), "同步目标不是目录");
            }
            outside_worktree(&path)
        }
    }
}

#[derive(Default)]
struct Inventory {
    files: BTreeSet<String>,
    directories: BTreeSet<String>,
}

fn inventory(root: &Path) -> Result<Inventory> {
    let mut found = Inventory::default();
    if metadata(root)?.is_none() {
        return Ok(found);
    }
    let mut pending = vec![root.to_path_buf()];
    while let Some(directory) = pending.pop() {
        // Nested repositories are outside the reading-copy contract as well.
        ensure!(
            !(directory.join("HEAD").is_file()
                && directory.join("objects").is_dir()
                && directory.join("refs").is_dir()),
            "镜像中存在 Git 仓库：{}",
            directory.display()
        );
        for entry in fs::read_dir(&directory)? {
            let path = entry?.path();
            let relative = path
                .strip_prefix(root)?
                .to_str()
                .context("镜像路径须为 Unicode")?
                .replace('\\', "/");
            ensure!(
                !path
                    .file_name()
                    .and_then(|name| name.to_str())
                    .is_some_and(|name| name.eq_ignore_ascii_case(".git")),
                "镜像中存在 Git 工作树：{}",
                directory.display()
            );
            let info =
                metadata(&path)?.with_context(|| format!("扫描镜像时路径消失：{relative}"))?;
            if info.is_dir() {
                found.directories.insert(relative);
                pending.push(path);
            } else {
                ensure!(info.is_file(), "镜像中存在非普通文件：{relative}");
                found.files.insert(relative);
            }
        }
    }
    Ok(found)
}

fn expected_inventory(files: &BTreeMap<String, String>) -> Result<Inventory> {
    let mut expected = Inventory::default();
    let mut case_keys = BTreeSet::new();
    for path in files.keys() {
        let relative = Path::new(path);
        ensure!(
            relative
                .components()
                .all(|part| matches!(part, Component::Normal(_))),
            "Git 素材路径无效：{path}"
        );
        ensure!(
            case_keys.insert(path.to_uppercase()),
            "Git 清单含 Windows 同名项：{path}"
        );
        expected.files.insert(path.clone());
        for (index, _) in path.match_indices('/') {
            let folder = &path[..index];
            if expected.directories.insert(folder.to_owned()) {
                ensure!(
                    case_keys.insert(folder.to_uppercase()),
                    "Git 清单含 Windows 同名项：{folder}"
                );
            }
        }
    }
    Ok(expected)
}

fn remove_extras(root: &Path, files: &[&String], directories: &[&String]) -> Result<()> {
    for (relative, is_directory) in files
        .iter()
        .map(|path| (path, false))
        .chain(directories.iter().rev().map(|path| (path, true)))
    {
        let path = root.join(relative);
        let Some(info) = metadata(&path)? else {
            continue;
        };
        let actual = path.canonicalize()?;
        ensure!(
            actual != root && actual.starts_with(root) && info.is_dir() == is_directory,
            "待清理路径已变化或超出『小乐』镜像：{relative}"
        );
        if is_directory {
            fs::remove_dir(&path)?;
        } else {
            fs::remove_file(&path)?;
        }
    }
    Ok(())
}

fn sync_once(options: &Options, state_dir: &Path) -> Result<Counts> {
    let destination = destination(options.destination.as_deref())?;
    let state_dir = outside_worktree(state_dir)?;
    let mirror_root = destination.parent().context("同步目标需要父目录")?;
    ensure!(
        !state_dir.starts_with(mirror_root) && !destination.starts_with(&state_dir),
        "同步缓存与 Google Drive 镜像须分开"
    );
    let lock_dir = outside_worktree(&default_state_dir()?)?;
    ensure!(
        !lock_dir.starts_with(mirror_root) && !destination.starts_with(&lock_dir),
        "同步锁与 Google Drive 镜像须分开"
    );
    fs::create_dir_all(&lock_dir)?;
    let Some(_sync_lock) = lock_file(&lock_dir.join("sync.lock"))? else {
        return Ok(Counts::default());
    };
    fs::create_dir_all(&state_dir)?;

    let repository = options
        .repository
        .canonicalize()
        .context("已存在的小乐 Git 仓库不可用")?;
    let commit = refresh(&repository)?;
    let files = main_files(&repository, &commit)?;
    let expected = expected_inventory(&files)?;
    reconcile(
        &repository,
        &commit,
        &files,
        &expected,
        &destination,
        &state_dir,
    )
}

fn reconcile(
    repository: &Path,
    commit: &str,
    files: &BTreeMap<String, String>,
    expected: &Inventory,
    destination: &Path,
    state_dir: &Path,
) -> Result<Counts> {
    let manifest = state_dir.join("state.json");
    let previous_text = match fs::read(&manifest) {
        Ok(bytes) => {
            let text = if bytes.starts_with(UTF8_STATE_PREFIX) {
                Text::decode(&bytes, Some(Encoding::Utf8))
            } else {
                Text::decode_file(&bytes)
            };
            Some(text.with_context(|| format!("无法解码同步状态 {}", manifest.display()))?)
        }
        Err(error) if error.kind() == io::ErrorKind::NotFound => None,
        Err(error) => return Err(error.into()),
    };
    let previous = previous_text
        .as_ref()
        .and_then(|text| serde_json::from_str::<State>(&text.content).ok())
        .filter(|state| state.destination == destination);
    let actual = inventory(destination)?;
    let mut next = State {
        text_encoding: previous_text
            .as_ref()
            .is_none_or(|text| text.encoding() == Encoding::Utf8)
            .then(|| "utf-8".to_owned()),
        destination: destination.to_owned(),
        commit: commit.to_owned(),
        files: BTreeMap::new(),
    };
    let mut unverified = BTreeMap::new();
    let mut existing_digests = BTreeMap::new();
    for (path, blob) in files {
        let digest = actual
            .files
            .contains(path)
            .then(|| file_digest(&destination.join(path)))
            .transpose()?;
        let verified = previous
            .as_ref()
            .and_then(|state| state.files.get(path))
            .is_some_and(|last| last.blob == *blob && digest.is_some() && last.digest == digest);
        if verified {
            next.files.insert(
                path.clone(),
                SyncedFile {
                    blob: blob.clone(),
                    digest,
                },
            );
        } else {
            unverified.insert(path, blob);
            if let Some(digest) = digest {
                existing_digests.insert(path, digest);
            }
        }
    }

    // Download and verify every required Git object before any target deletion.
    let mut copies = BTreeSet::new();
    let staged = tempfile::tempdir_in(state_dir)?;
    if !unverified.is_empty() {
        materialize(repository, &unverified, staged.path())?;
        for (path, blob) in unverified {
            let file = staged.path().join(path);
            let digest = file_digest(&file)?;
            next.files.insert(
                path.clone(),
                SyncedFile {
                    blob: blob.clone(),
                    digest: Some(digest),
                },
            );
            if existing_digests.get(path) == Some(&digest) {
                fs::remove_file(file)?;
            } else {
                copies.insert(path);
            }
        }
    }

    let output_text = serde_json::to_string(&next)?;
    let state_bytes = match previous_text {
        Some(text) => text
            .encode(&output_text)
            .context("无法保留同步状态的原始编码")?,
        None => output_text.into_bytes(),
    };

    let extra_files: Vec<_> = actual.files.difference(&expected.files).collect();
    let extra_dirs: Vec<_> = actual
        .directories
        .difference(&expected.directories)
        .collect();
    let expected_folds: BTreeSet<_> = expected
        .files
        .iter()
        .chain(&expected.directories)
        .map(|path| path.to_uppercase())
        .collect();
    let blocking_roots: BTreeSet<_> = extra_files
        .iter()
        .chain(&extra_dirs)
        .filter(|path| expected_folds.contains(&path.to_uppercase()))
        .map(|path| path.as_str())
        .collect();
    let blocks_copy = |path: &&String| {
        blocking_roots.contains(path.as_str())
            || path
                .match_indices('/')
                .any(|(index, _)| blocking_roots.contains(&path[..index]))
    };
    let (blocking_files, other_files): (Vec<_>, Vec<_>) =
        extra_files.into_iter().partition(blocks_copy);
    let (blocking_dirs, other_dirs): (Vec<_>, Vec<_>) =
        extra_dirs.into_iter().partition(blocks_copy);
    remove_extras(destination, &blocking_files, &blocking_dirs)?;
    if !copies.is_empty() {
        copy_delta(staged.path(), destination)?;
    }
    for path in &copies {
        ensure!(
            next.files[*path].digest == Some(file_digest(&destination.join(path))?),
            "复制后内容不一致：{path}"
        );
    }
    remove_extras(destination, &other_files, &other_dirs)?;
    let present = inventory(destination)?;
    ensure!(
        present.files == expected.files && present.directories == expected.directories,
        "同步后镜像路径与 Git 清单不同，下次重新检查"
    );

    let mut output = tempfile::NamedTempFile::new_in(state_dir)?;
    output.write_all(&state_bytes)?;
    output.persist(&manifest)?;
    let updated = copies
        .iter()
        .filter(|path| actual.files.contains(path.as_str()))
        .count();
    Ok(Counts {
        added: copies.len() - updated,
        updated,
        deleted: blocking_files.len() + other_files.len() + blocking_dirs.len() + other_dirs.len(),
    })
}

fn file_digest(path: &Path) -> Result<[u8; 32]> {
    use sha2::{Digest, Sha256};
    let mut hash = Sha256::new();
    io::copy(
        &mut File::open(path).with_context(|| format!("无法读取 {}", path.display()))?,
        &mut hash,
    )?;
    Ok(hash.finalize().into())
}

#[cfg(test)]
mod tests {
    use super::*;
    use anyhow::anyhow;

    #[test]
    fn concise_bounded_log() -> Result<()> {
        let dir = tempfile::tempdir()?;
        let log = dir.path().join("sync.log");
        let mut previous = None;
        log_cycle(&log, &mut previous, Ok(Counts::default()))?;
        assert!(!log.exists());
        for _ in 0..2 {
            log_cycle(&log, &mut previous, Err(anyhow!("代理不可用")))?;
        }
        assert_eq!(fs::read_to_string(&log)?.lines().count(), 1);
        log_cycle(&log, &mut previous, Ok(Counts::default()))?;
        log_cycle(&log, &mut previous, Err(anyhow!("代理不可用")))?;
        assert_eq!(fs::read_to_string(&log)?.lines().count(), 2);
        fs::write(&log, vec![b'x'; 32 * 1024])?;
        log_cycle(
            &log,
            &mut previous,
            Ok(Counts {
                added: 1,
                updated: 2,
                deleted: 3,
            }),
        )?;
        let output = fs::read_to_string(log)?;
        assert_eq!(output.lines().count(), 1);
        assert!(output.trim_end().ends_with("新增 1，修改 2，删除 3"));
        Ok(())
    }

    #[test]
    fn mirror_reconciles_paths_and_bytes_after_complete_staging() -> Result<()> {
        let dir = tempfile::tempdir()?;
        let root = dir.path().canonicalize()?;
        let repo = root.join("repo");
        fs::create_dir(&repo)?;
        git::output(&repo, &["init", "--quiet"])?;
        let utf16 = b"\xff\xfe\x0f\x5c\x50\x4e";
        let gbk = b"\xd0\xa1\xc0\xd6";
        fs::write(repo.join("one"), utf16)?;
        fs::write(repo.join("two"), gbk)?;
        let blob = |name| -> Result<String> {
            Ok(
                String::from_utf8(git::output(&repo, &["hash-object", "-w", name])?)?
                    .trim()
                    .into(),
            )
        };
        let one = blob("one")?;
        let two = blob("two")?;
        let mirror = root.join("小乐");
        let state = root.join("state");
        fs::create_dir(&state)?;
        fs::create_dir(&mirror)?;
        fs::write(root.join("相邻.md"), b"sibling")?;
        fs::write(mirror.join("extra.md"), b"extra")?;
        fs::write(mirror.join("readme.md"), b"old")?;
        fs::write(mirror.join("root.md"), b"original file")?;
        let paths = |file: &str| -> BTreeMap<String, String> {
            BTreeMap::from([
                ("README.md".into(), one.clone()),
                ("root.md/inside.md".into(), file.into()),
            ])
        };
        let broken = paths("0000000000000000000000000000000000000001");
        assert!(
            reconcile(
                &repo,
                "fixture",
                &broken,
                &expected_inventory(&broken)?,
                &mirror,
                &state
            )
            .is_err()
        );
        assert_eq!(fs::read(mirror.join("extra.md"))?, b"extra");
        assert_eq!(fs::read(mirror.join("root.md"))?, b"original file");
        let files = paths(&two);
        let expected = expected_inventory(&files)?;
        let sync = || reconcile(&repo, "fixture", &files, &expected, &mirror, &state);
        assert_eq!(
            sync()?,
            Counts {
                added: 2,
                updated: 0,
                deleted: 3
            }
        );
        assert!(fs::read(state.join("state.json"))?.starts_with(UTF8_STATE_PREFIX));
        assert_eq!(sync()?, Counts::default());
        let original = fs::metadata(mirror.join("README.md"))?.modified()?;
        fs::write(mirror.join("README.md"), b"broken")?;
        OpenOptions::new()
            .write(true)
            .open(mirror.join("README.md"))?
            .set_modified(original)?;
        assert_eq!(
            sync()?,
            Counts {
                added: 0,
                updated: 1,
                deleted: 0
            }
        );
        assert_eq!(fs::read(mirror.join("README.md"))?, utf16);
        assert_eq!(fs::read(mirror.join("root.md/inside.md"))?, gbk);
        assert_eq!(fs::read(root.join("相邻.md"))?, b"sibling");
        assert_eq!(sync()?, Counts::default());
        Ok(())
    }
}
