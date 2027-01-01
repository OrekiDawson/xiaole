use super::{Options, mirror};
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
    time::{Duration, Instant, SystemTime},
};

const SOURCE: &str = "https://github.com/OrekiDawson/xiaole.git";
const MAIN: &str = "refs/heads/main";

#[derive(Deserialize, Serialize)]
struct SyncedFile {
    blob: String,
    len: u64,
    modified: SystemTime,
}

#[derive(Deserialize, Serialize)]
struct State {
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
    let output = crate::directories::git(repository, &["ls-tree", "-rz", "--full-tree", commit])?;
    let mut tracked = BTreeMap::new();
    for line in crate::directories::git_records(&output)? {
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

fn refresh(state_dir: &Path) -> Result<(PathBuf, String)> {
    let repository = state_dir.join("github.git");
    if !repository.is_dir() {
        crate::directories::git(
            state_dir,
            &[
                "clone",
                "--bare",
                "--single-branch",
                "--branch",
                "main",
                "--depth",
                "1",
                "--filter=blob:none",
                SOURCE,
                "github.git",
            ],
        )?;
    }
    let actual = crate::directories::git(
        &repository,
        &["config", "--local", "--get", "remote.origin.url"],
    )?;
    let bare = crate::directories::git(&repository, &["rev-parse", "--is-bare-repository"])?;
    ensure!(
        std::str::from_utf8(&actual)?.trim_end() == SOURCE
            && std::str::from_utf8(&bare)?.trim_end() == "true",
        "同步缓存须为指定 GitHub 仓库的裸仓库"
    );
    crate::directories::git(
        &repository,
        &[
            "fetch",
            "--quiet",
            "--no-tags",
            "--depth=1",
            "--filter=blob:none",
            "origin",
            MAIN,
        ],
    )?;
    let id = crate::directories::git(
        &repository,
        &["rev-parse", "--verify", "FETCH_HEAD^{commit}"],
    )?;
    Ok((repository, String::from_utf8(id)?.trim_end().to_owned()))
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
    let availability = crate::directories::git_process(repository)
        .env("GIT_NO_LAZY_FETCH", "1")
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
        println!("从 GitHub 获取 {missing_count} 个新增素材对象");
        missing.rewind()?;
        let status = crate::directories::git_process(repository)
            .args([
                "-c",
                "fetch.negotiationAlgorithm=noop",
                "fetch",
                "--quiet",
                "--no-tags",
                "--no-write-fetch-head",
                "--filter=blob:none",
                "origin",
                "--stdin",
            ])
            .stdin(Stdio::from(missing))
            .status()?;
        ensure!(status.success(), "GitHub 素材下载失败");
    }
    let mut reader = crate::directories::git_process(repository)
        .env("GIT_NO_LAZY_FETCH", "1")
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
        .output()
        .context("无法启动 Robocopy")?;
    ensure!(
        result
            .status
            .code()
            .is_some_and(|code| (0..8).contains(&code)),
        "Robocopy 复制失败（{}）：{}",
        result.status,
        String::from_utf8_lossy(&result.stdout).trim()
    );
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
    let git = crate::directories::git_process(&root)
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
    } else {
        ensure!(
            git.stderr.starts_with(b"fatal: not a git repository"),
            "无法确认同步路径位于 Git 仓库之外：{}",
            String::from_utf8_lossy(&git.stderr).trim()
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
            .args(["sync", "--watch"]);
        if let Some(path) = &options.destination {
            worker.arg("--destination").arg(path);
        }
        worker.arg("--state-dir").arg(state_dir);
        worker.spawn().context("无法启动后台同步")?;
        return Ok(());
    }
    if !options.watch {
        return sync_once(options, state_dir);
    }

    let default_dir = outside_worktree(&default_dir)?;
    fs::create_dir_all(&default_dir)?;
    let Some(_worker_lock) = lock_file(&default_dir.join("background.lock"))? else {
        return Ok(());
    };
    let errors = default_dir.join("sync-error.log");
    loop {
        let start = Instant::now();
        if let Err(error) = sync_once(options, state_dir) {
            let message = format!("{} {error:#}\n", chrono::Local::now().to_rfc3339());
            // The most recent failure remains available after later successful runs.
            let _ = fs::write(&errors, message);
        }
        thread::sleep(INTERVAL.saturating_sub(start.elapsed()));
    }
}

fn sync_once(options: &Options, state_dir: &Path) -> Result<()> {
    let target = match &options.destination {
        Some(path) => path.clone(),
        None => mirror::my_drive()?.join("小乐"),
    };
    ensure!(target.is_absolute(), "同步目标须为绝对路径");
    let destination = outside_worktree(&target)?;
    let state_dir = outside_worktree(state_dir)?;
    ensure!(
        destination.parent().is_some_and(Path::is_dir),
        "同步目标需要一个现存的父目录"
    );
    ensure!(
        !destination.starts_with(&state_dir) && !state_dir.starts_with(&destination),
        "同步缓存与目标目录须分开"
    );
    fs::create_dir_all(&state_dir)?;
    let Some(_sync_lock) = lock_file(&state_dir.join("sync.lock"))? else {
        println!("已有同步运行，本次跳过");
        return Ok(());
    };
    if let Some(info) = metadata(&destination)? {
        ensure!(info.is_dir(), "同步目标不是目录");
    }

    let (repository, commit) = refresh(&state_dir)?;
    let files = main_files(&repository, &commit)?;
    let manifest = state_dir.join("state.json");
    let previous = match File::open(&manifest) {
        Ok(file) => Some(serde_json::from_reader::<_, State>(BufReader::new(file))?),
        Err(error) if error.kind() == io::ErrorKind::NotFound => None,
        Err(error) => return Err(error.into()),
    }
    .filter(|state| state.destination == destination);
    let mut delta = BTreeMap::new();
    let mut next = State {
        destination: destination.clone(),
        commit: commit.clone(),
        files: BTreeMap::new(),
    };
    let mut directories = BTreeSet::new();
    for (path, blob) in &files {
        let relative = Path::new(path);
        ensure!(
            relative
                .components()
                .all(|part| matches!(part, Component::Normal(_))),
            "Git 素材路径无效：{path}"
        );
        for folder in relative
            .ancestors()
            .skip(1)
            .filter(|p| !p.as_os_str().is_empty())
        {
            if directories.insert(folder)
                && let Some(info) = metadata(&destination.join(folder))?
            {
                ensure!(info.is_dir(), "目标存在同名文件：{}", folder.display());
            }
        }
        let info = metadata(&destination.join(relative))?;
        if let Some(info) = &info {
            ensure!(info.is_file(), "目标存在同名目录：{path}");
        }
        if let Some(existing) = info
            && let Some(last) = previous.as_ref().and_then(|state| state.files.get(path))
            && last.blob == *blob
            && last.len == existing.len()
            && last.modified == existing.modified()?
        {
            next.files.insert(
                path.clone(),
                SyncedFile {
                    blob: blob.clone(),
                    len: last.len,
                    modified: last.modified,
                },
            );
        } else {
            delta.insert(path, blob);
        }
    }
    println!(
        "GitHub main {commit}，涵盖 {} 项，待复制 {} 项",
        files.len(),
        delta.len()
    );
    if !delta.is_empty() {
        let staged = tempfile::tempdir_in(&state_dir)?;
        materialize(&repository, &delta, staged.path())?;
        copy_delta(staged.path(), &destination)?;
        for (path, blob) in delta.iter() {
            let target = destination.join(path);
            let file = metadata(&target)?.with_context(|| format!("目标缺少素材：{path}"))?;
            let source = staged.path().join(path);
            ensure!(
                file.len() == fs::metadata(&source)?.len() && same_contents(&source, &target)?,
                "复制后内容不一致：{path}"
            );
            next.files.insert(
                (*path).clone(),
                SyncedFile {
                    blob: (*blob).clone(),
                    len: file.len(),
                    modified: file.modified()?,
                },
            );
        }
    }
    let mut output = tempfile::NamedTempFile::new_in(&state_dir)?;
    serde_json::to_writer(output.as_file_mut(), &next)?;
    output.persist(&manifest)?;
    println!(
        "同步完成：{}，已核验 {} 项复制",
        destination.display(),
        delta.len()
    );
    Ok(())
}

fn same_contents(source: &Path, target: &Path) -> Result<bool> {
    use sha2::{Digest, Sha256};
    fn digest(path: &Path) -> Result<sha2::digest::Output<Sha256>> {
        let mut hash = Sha256::new();
        io::copy(&mut File::open(path)?, &mut hash)?;
        Ok(hash.finalize())
    }
    Ok(digest(source)? == digest(target)?)
}
