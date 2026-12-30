use std::fs::{self, File, OpenOptions};
use std::io::{ErrorKind, Write};
use std::path::{Path, PathBuf};

use anyhow::{Context, Result};
use sha2::{Digest, Sha256};
use tempfile::NamedTempFile;

use crate::{
    artwork::{Prepared, png_dimensions},
    service::{CodexSession, Connection, Generated, Rejected, RequestPermit, Retries},
};

const DATA: [&str; 4] = ["reference", "prompt", "index", "result"];

pub fn digest(bytes: &[u8]) -> String {
    format!("{:x}", Sha256::digest(bytes))
}

pub struct Cache {
    directory: PathBuf,
    enabled: bool,
}

impl Cache {
    pub fn new(dir: Option<PathBuf>) -> Result<Self> {
        let dir = match dir {
            Some(dir) => dir,
            None => dirs::cache_dir()
                .context("找不到系统用户缓存目录，请指定 --cache-dir。")?
                .join("xiaole-image"),
        };
        Ok(Self {
            directory: dir,
            enabled: true,
        })
    }

    pub fn preview() -> Self {
        Self {
            directory: PathBuf::new(),
            enabled: false,
        }
    }

    pub async fn recover_codex_sessions(&self) -> Result<()> {
        if !self.enabled {
            return Ok(());
        }
        let command = std::env::var_os("XIAOLE_CODEX_CLI").unwrap_or_else(|| "codex".into());
        for (key, _) in self.entries("pending")? {
            let path = self.file("pending", &key);
            let Ok(bytes) = fs::read(path) else { continue };
            let Ok(attempt) = serde_json::from_slice::<PathBuf>(&bytes) else {
                continue;
            };
            match crate::service::recover_codex_session(&command, &attempt, &key).await {
                Ok(true) => {
                    if fs::remove_file(self.file("pending", &key)).is_ok() {
                        let _ = fs::remove_file(self.file("paid", &key));
                        let _ = fs::remove_file(self.file("download", &key));
                    }
                }
                Ok(false) => (),
                Err(error) => eprintln!("无法重试清理本工具登记的 Codex 生图会话：{error:#}"),
            }
        }
        Ok(())
    }

    fn file(&self, kind: &str, key: &str) -> PathBuf {
        self.directory.join(kind).join(key)
    }

    pub fn read(&self, kind: &str, key: &str) -> Option<Vec<u8>> {
        if !self.enabled {
            return None;
        }
        let bytes = fs::read(self.file(kind, key)).ok()?;
        let (checksum, data) = bytes.split_at_checked(64)?;
        (digest(data).as_bytes() == checksum).then(|| data.to_vec())
    }

    fn store(&self, kind: &str, key: &str, bytes: &[u8]) -> Result<()> {
        let dir = self.directory.join(kind);
        fs::create_dir_all(&dir)?;
        let mut file = NamedTempFile::new_in(dir)?;
        file.write_all(digest(bytes).as_bytes())?;
        file.write_all(bytes)?;
        file.as_file().sync_all()?;
        file.persist(self.file(kind, key)).map_err(|e| e.error)?;
        Ok(())
    }

    pub fn memo(&self, kind: &str, key: &str, bytes: &[u8]) {
        if self.enabled
            && let Err(error) = self.store(kind, key, bytes)
        {
            eprintln!("无法更新本机 {kind} 缓存：{error}");
        }
    }

    fn lock_file(&self, key: &str) -> Result<File> {
        fs::create_dir_all(self.directory.join("locks"))?;
        OpenOptions::new()
            .read(true)
            .write(true)
            .create(true)
            .truncate(false)
            .open(self.file("locks", key))
            .context("无法打开单请求占用文件。")
    }

    pub fn result(&self, key: &str) -> Option<Vec<u8>> {
        let data = self.read("result", key)?;
        png_dimensions(&data).ok()?;
        Some(data)
    }

    pub fn has_pending(&self, key: &str) -> bool {
        self.file("pending", key).is_file()
    }

    pub fn request(&self, key: &str, output: &Path) -> Result<Request<'_>> {
        let lock = self.lock_file(key)?;
        lock.try_lock()
            .with_context(|| format!("相同请求正在执行或占用文件无法锁定（{key}）。"))?;
        let pending = self.file("pending", key);
        let output = std::path::absolute(output)?;
        let recovery = match fs::read(&pending) {
            Ok(data) => {
                let written = serde_json::from_slice::<PathBuf>(&data).ok();
                let recovery = if written.as_ref() == Some(&output) {
                    self.read("paid", key)
                        .filter(|bytes| png_dimensions(bytes).is_ok())
                        .map(Recovery::Paid)
                        .or_else(|| {
                            let bytes = self.read("download", key)?;
                            let url =
                                reqwest::Url::parse(std::str::from_utf8(&bytes).ok()?).ok()?;
                            Some(Recovery::Download(url))
                        })
                } else {
                    None
                };
                recovery.with_context(|| {
                    format!("相同请求有待核实计费记录（{key}）。请先核对服务回执。")
                })?
            }
            Err(error) if error.kind() == ErrorKind::NotFound => Recovery::None,
            Err(error) => return Err(error).context("无法检查待核实计费记录。"),
        };
        Ok(Request {
            cache: self,
            key: key.to_owned(),
            pending,
            output,
            recovery,
            _lock: lock,
        })
    }

    pub fn manage(&self, action: CacheAction) -> Result<()> {
        let mut totals = (0u64, 0u64);
        for kind in DATA {
            for (key, size) in self.entries(kind)? {
                match action {
                    CacheAction::List => println!("{kind} {key} · {size} 字节"),
                    CacheAction::Status => (),
                    CacheAction::Clean => {
                        let lock = if kind == "result" {
                            Some(self.lock_file(&key)?)
                        } else {
                            None
                        };
                        if let Some(lock) = &lock {
                            if lock.try_lock().is_err() || self.file("pending", &key).exists() {
                                continue;
                            }
                        }
                        match fs::remove_file(self.file(kind, &key)) {
                            Ok(()) => (),
                            Err(error) if error.kind() == ErrorKind::NotFound => continue,
                            Err(error) => return Err(error).context("无法删除缓存数据。"),
                        }
                    }
                }
                totals.0 += 1;
                totals.1 += size;
            }
        }
        let pending = self.entries("pending")?;
        if matches!(action, CacheAction::List) {
            for (key, _) in &pending {
                println!("待核实 {key}");
            }
        }
        let message = if matches!(action, CacheAction::Clean) {
            "已清理"
        } else {
            "缓存共有"
        };
        println!(
            "{message} {} 项 · {} 字节，待核实请求 {} 项。",
            totals.0,
            totals.1,
            pending.len()
        );
        Ok(())
    }

    fn entries(&self, kind: &str) -> Result<Vec<(String, u64)>> {
        let listing = match fs::read_dir(self.directory.join(kind)) {
            Ok(listing) => listing,
            Err(error) if error.kind() == ErrorKind::NotFound => return Ok(Vec::new()),
            Err(error) => return Err(error).context("无法列出本机缓存。"),
        };
        let mut entries = Vec::new();
        for entry in listing {
            let entry = entry?;
            let name = entry.file_name().to_string_lossy().into_owned();
            if name.len() == 64
                && name.bytes().all(|byte| byte.is_ascii_hexdigit())
                && entry.file_type()?.is_file()
            {
                entries.push((name, entry.metadata()?.len()));
            }
        }
        entries.sort_unstable();
        Ok(entries)
    }
}

#[derive(Clone, Copy, clap::Subcommand)]
pub enum CacheAction {
    /// 查看缓存数量、空间和待核实请求数。
    Status,
    /// 列出可清理条目和待核实请求键。
    List,
    /// 清理可安全删除的缓存数据。
    Clean,
}

pub struct Request<'a> {
    cache: &'a Cache,
    key: String,
    pending: PathBuf,
    output: PathBuf,
    recovery: Recovery,
    _lock: File,
}

enum Recovery {
    None,
    Paid(Vec<u8>),
    Download(reqwest::Url),
}

impl Request<'_> {
    pub fn is_recovery(&self) -> bool {
        !matches!(self.recovery, Recovery::None)
    }

    pub fn needs_network(&self, no_cache: bool) -> bool {
        match self.recovery {
            Recovery::Paid(_) => false,
            Recovery::Download(_) => true,
            Recovery::None => no_cache || self.cache.result(&self.key).is_none(),
        }
    }

    fn start(&self) -> Result<()> {
        self.clear("paid")?;
        self.clear("download")?;
        fs::create_dir_all(self.cache.directory.join("pending"))?;
        let mut marker = OpenOptions::new()
            .write(true)
            .create_new(true)
            .open(&self.pending)
            .context("无法登记本次待计量请求。")?;
        serde_json::to_writer(&mut marker, &self.output)?;
        marker.sync_all().context("无法持久化本次计量状态。")
    }

    fn stage_paid(&self, bytes: &[u8]) -> Result<()> {
        png_dimensions(bytes)?;
        self.cache
            .store("paid", &self.key, bytes)
            .context("无法保全本次已收到的图片，保留待核实请求记录。")
    }

    pub fn finish(&self) -> Result<()> {
        if !self.pending.exists() {
            return Ok(());
        }
        let cleanup_pending = fs::read_to_string(&self.output)
            .ok()
            .and_then(|text| text.lines().nth(1).map(str::to_owned))
            .and_then(|line| serde_json::from_str::<serde_json::Value>(&line).ok())
            .is_some_and(|state| {
                state["owner"] == "xiaole-image" && state["status"] == "cleanup_pending"
            });
        if cleanup_pending {
            eprintln!("Codex 会话归档与删除均失败；已保留本次会话标识，下一次启动将重试删除。");
            return Ok(());
        }
        let bytes = self
            .cache
            .read("paid", &self.key)
            .context("缺少本次付费图片的本机凭证。")?;
        self.cache
            .store("result", &self.key, &bytes)
            .context("无法保存已收到的结果，保留待核实请求记录。")?;
        fs::remove_file(&self.pending).context("无法移除已确认的请求占用。")?;
        for kind in ["paid", "download"] {
            if self.clear(kind).is_err() {
                eprintln!("无法清理已完成任务的本机恢复记录。");
            }
        }
        Ok(())
    }

    fn clear(&self, kind: &str) -> Result<()> {
        match fs::remove_file(self.cache.file(kind, &self.key)) {
            Err(error) if error.kind() == ErrorKind::NotFound => Ok(()),
            result => result.context("无法清理本机恢复记录。"),
        }
    }

    pub async fn get_or_generate(
        &self,
        no_cache: bool,
        connection: Option<Connection<'_>>,
        job: &Prepared,
        retries: &mut Retries,
        mut initial: Option<RequestPermit<'_>>,
    ) -> Result<(Vec<u8>, bool, Option<CodexSession>)> {
        if let Recovery::Paid(bytes) = &self.recovery {
            return Ok((bytes.clone(), false, None));
        }
        if !self.is_recovery() && !no_cache {
            if let Some(bytes) = self.cache.result(&self.key) {
                return Ok((bytes, true, None));
            }
        }
        let connection = connection.context("缓存已被清理，请重新预检后运行。")?;
        let generated = if let Recovery::Download(url) = &self.recovery {
            Generated::Download(url.clone())
        } else {
            self.start()?;
            match connection
                .generate(job, &self.output, retries, initial.take())
                .await
            {
                Err(error) if error.is::<Rejected>() => {
                    fs::remove_file(&self.pending).context("无法移除已拒绝的请求占用。")?;
                    return Err(error);
                }
                Err(error)
                    if matches!(job.spec.encoding, crate::provider::Encoding::CodexServer) =>
                {
                    let recoverable = fs::read_to_string(&self.output)
                        .ok()
                        .and_then(|text| text.lines().nth(1).map(str::to_owned))
                        .and_then(|line| serde_json::from_str::<serde_json::Value>(&line).ok())
                        .is_some_and(|state| {
                            state["owner"] == "xiaole-image"
                                && matches!(
                                    state["status"].as_str(),
                                    Some("running" | "cleanup_pending")
                                )
                        });
                    if !recoverable {
                        let _ = fs::remove_file(&self.pending);
                        let _ = fs::remove_file(&self.output);
                    }
                    return Err(error);
                }
                Ok(Generated::Download(url)) => {
                    self.cache
                        .store("download", &self.key, url.as_str().as_bytes())
                        .context("无法保存本机下载回执，保留待核实计费记录。")?;
                    Generated::Download(url)
                }
                result => result?,
            }
        };
        let (bytes, session) = match generated {
            Generated::Bytes(bytes) => (bytes, None),
            Generated::Codex { bytes, session } => (bytes, Some(session)),
            Generated::Download(url) => (connection.download(url, retries, initial).await?, None),
        };
        self.stage_paid(&bytes)?;
        Ok((bytes, false, session))
    }
}
