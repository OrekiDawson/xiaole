use std::fs::{self, File, OpenOptions};
use std::io::{ErrorKind, Write};
use std::path::{Path, PathBuf};

use anyhow::{Context, Result, ensure};
use sha2::{Digest, Sha256};
use tempfile::NamedTempFile;

use crate::{artwork::png_dimensions, service::RateLimited};

const DATA: [&str; 4] = ["reference", "prompt", "index", "result"];

pub fn digest(bytes: &[u8]) -> String {
    format!("{:x}", Sha256::digest(bytes))
}

pub struct Cache(PathBuf);

impl Cache {
    pub fn new(dir: Option<PathBuf>) -> Result<Self> {
        let dir = match dir {
            Some(dir) => dir,
            None => dirs::cache_dir()
                .context("找不到系统用户缓存目录，请指定 --cache-dir。")?
                .join("xiaole-image"),
        };
        Ok(Self(dir))
    }

    fn file(&self, kind: &str, key: &str) -> PathBuf {
        self.0.join(kind).join(key)
    }

    pub fn read(&self, kind: &str, key: &str) -> Option<Vec<u8>> {
        let bytes = fs::read(self.file(kind, key)).ok()?;
        let (checksum, data) = bytes.split_at_checked(64)?;
        (digest(data).as_bytes() == checksum).then(|| data.to_vec())
    }

    fn store(&self, kind: &str, key: &str, bytes: &[u8]) -> Result<()> {
        let dir = self.0.join(kind);
        fs::create_dir_all(&dir)?;
        let mut file = NamedTempFile::new_in(dir)?;
        file.write_all(digest(bytes).as_bytes())?;
        file.write_all(bytes)?;
        file.as_file().sync_all()?;
        file.persist(self.file(kind, key)).map_err(|e| e.error)?;
        Ok(())
    }

    pub fn memo(&self, kind: &str, key: &str, bytes: &[u8]) {
        if let Err(error) = self.store(kind, key, bytes) {
            eprintln!("无法更新本机 {kind} 缓存：{error}");
        }
    }

    fn lock_file(&self, key: &str) -> Result<File> {
        fs::create_dir_all(self.0.join("locks"))?;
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

    pub fn request(&self, key: &str) -> Result<Request<'_>> {
        let lock = self.lock_file(key)?;
        lock.try_lock()
            .with_context(|| format!("相同请求正在执行或占用文件无法锁定（{key}）。"))?;
        let pending = self.file("pending", key);
        match fs::symlink_metadata(&pending) {
            Ok(_) => anyhow::bail!("相同请求有待核实计费记录（{key}）。请先核对服务回执。"),
            Err(error) if error.kind() == ErrorKind::NotFound => (),
            Err(error) => return Err(error).context("无法检查待核实计费记录。"),
        }
        Ok(Request {
            cache: self,
            key: key.to_owned(),
            pending,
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
        let listing = match fs::read_dir(self.0.join(kind)) {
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
    _lock: File,
}

impl Request<'_> {
    pub fn start(&self, output: &Path) -> Result<()> {
        fs::create_dir_all(self.cache.0.join("pending"))?;
        let mut marker = OpenOptions::new()
            .write(true)
            .create_new(true)
            .open(&self.pending)
            .context("无法登记本次待计量请求。")?;
        writeln!(
            marker,
            "{}\n{}",
            chrono::Utc::now().to_rfc3339(),
            output.display()
        )?;
        marker.sync_all().context("无法持久化本次计量状态。")
    }

    pub fn finish(&self, bytes: &[u8]) -> Result<()> {
        ensure!(self.pending.is_file(), "缺少待核实请求记录。");
        png_dimensions(bytes)?;
        self.cache
            .store("result", &self.key, bytes)
            .context("无法保存已收到的结果，保留待核实请求记录。")?;
        fs::remove_file(&self.pending).context("无法移除已确认的请求占用。")
    }

    pub fn get_or_generate(
        &self,
        no_cache: bool,
        output: &Path,
        retry_rejected: bool,
        generate: impl FnOnce() -> Result<Vec<u8>>,
    ) -> Result<(Vec<u8>, bool)> {
        if !no_cache {
            if let Some(bytes) = self.cache.result(&self.key) {
                return Ok((bytes, true));
            }
        }
        self.start(output)?;
        let bytes = match generate() {
            Err(error) if retry_rejected && error.is::<RateLimited>() => {
                fs::remove_file(&self.pending).context("无法移除已拒绝的请求占用。")?;
                return Err(error);
            }
            result => result?,
        };
        self.finish(&bytes)?;
        Ok((bytes, false))
    }
}
