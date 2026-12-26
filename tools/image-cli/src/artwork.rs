use std::collections::HashSet;
use std::fs::{self, File, OpenOptions};
use std::io::{Read, Write};
use std::path::{Path, PathBuf};

use anyhow::{Context, Result, bail, ensure};
use chrono::Utc;
use serde_json::{Value, json};
use sha2::{Digest, Sha256};
use tempfile::NamedTempFile;

use crate::{Quality, Scope, service::Provider};

const BASELINE_PATH: &str = "角色原画/小乐全身正式原画.png";
const BASELINE_SHA256: &str = "1c9c83eef06ef14d4778a8e1a569cda77b7f15465be7ba46ea50dc51e97fbeeb";
const MAX_REFERENCES: usize = 4;
const MAX_REFERENCE_BYTES: u64 = 10 * 1024 * 1024;

#[derive(Clone, Copy, PartialEq, Eq)]
pub enum Role {
    Identity,
    Edit,
    Prop,
    Device,
    Pose,
}

impl Role {
    fn labels(self) -> (&'static str, &'static str) {
        match self {
            Self::Identity => ("identity", "唯一正式角色身份与绘本画风基准"),
            Self::Edit => ("edit", "局部编辑目标"),
            Self::Prop => ("prop", "道具结构参考"),
            Self::Device => ("device", "真实设备参考"),
            Self::Pose => ("pose", "姿态与构图参考"),
        }
    }
}

pub struct Reference {
    pub role: Role,
    path: PathBuf,
}

impl Reference {
    pub fn parse(spec: &str, inputs: &Path) -> Result<Self> {
        let (role, path) = spec.split_once('=').context("参考图格式应为 用途=路径。")?;
        let role = match role {
            "edit" => Role::Edit,
            "prop" => Role::Prop,
            "device" => Role::Device,
            "pose" => Role::Pose,
            _ => bail!("参考图用途应为 edit、prop、device 或 pose。"),
        };
        ensure!(!path.is_empty(), "参考图路径为空。");
        Ok(Self {
            role,
            path: inputs.join(path),
        })
    }

    fn read(&self, root: &Path) -> Result<ReferenceImage> {
        let path = self.path.canonicalize().context("无法打开参考图。")?;
        let mut bytes = Vec::new();
        File::open(&path)?
            .take(MAX_REFERENCE_BYTES + 1)
            .read_to_end(&mut bytes)?;
        ensure!(
            bytes.len() as u64 <= MAX_REFERENCE_BYTES,
            "参考图超过 10 MiB。"
        );
        let mime = if bytes.starts_with(b"\x89PNG\r\n\x1a\n") {
            "image/png"
        } else if bytes.starts_with(b"\xff\xd8\xff") {
            "image/jpeg"
        } else if bytes.starts_with(b"RIFF") && bytes.get(8..12) == Some(b"WEBP") {
            "image/webp"
        } else {
            bail!("参考图必须是 PNG、JPEG 或 WebP。");
        };
        let name = path
            .file_name()
            .context("参考图缺少文件名。")?
            .to_string_lossy()
            .into_owned();
        let digest = sha256(&bytes);
        let mut record = json!({ "role": self.role.labels().0, "filename": name,
            "sha256": digest, "bytes": bytes.len() });
        if let Ok(relative) = path.strip_prefix(root) {
            let segments: Vec<_> = relative.iter().map(|part| part.to_string_lossy()).collect();
            record["repo_path"] = json!(segments.join("/"));
        }
        if self.role == Role::Identity {
            ensure!(
                digest == BASELINE_SHA256,
                "正式原画 HEAD-ARK55-01 校验值不符。"
            );
            record["asset_id"] = json!("CH-PROP-ARK-55-01");
            record["baseline_id"] = json!("HEAD-ARK55-01");
        } else {
            ensure!(
                digest != BASELINE_SHA256,
                "正式角色原画应由角色模式自动加入。"
            );
        }
        Ok(ReferenceImage {
            bytes,
            name,
            mime,
            digest,
            record,
        })
    }
}

pub struct ReferenceImage {
    pub bytes: Vec<u8>,
    pub name: String,
    pub mime: &'static str,
    digest: String,
    record: Value,
}

pub struct Prepared {
    scope: Scope,
    pub provider: Provider,
    pub quality: Quality,
    pub prompt: String,
    pub references: Vec<ReferenceImage>,
    pub key_name: Option<&'static str>,
}

impl Prepared {
    pub fn fields(&self) -> Value {
        match self.provider {
            Provider::Ark => json!({ "model": self.provider.model(), "prompt": self.prompt,
                "size": "2K", "response_format": "b64_json", "output_format": "png" }),
            Provider::Kimiarena => json!({ "model": self.provider.model(), "prompt": self.prompt,
                "size": "auto", "quality": self.quality.label(), "n": 1, "output_format": "png" }),
        }
    }
}

fn has_instruction(prompt: &str, label: &str) -> bool {
    prompt.lines().any(|line| {
        line.trim_start()
            .strip_prefix(label)
            .and_then(|line| line.trim_start().strip_prefix(['：', ':']))
            .is_some_and(|value| !value.trim().is_empty())
    })
}

pub fn prepare(
    root: &Path,
    scope: Scope,
    provider: Provider,
    quality: Quality,
    text: &str,
    mut references: Vec<Reference>,
    key_name: Option<&'static str>,
) -> Result<Prepared> {
    let text = text.trim_start_matches('\u{feff}').trim();
    let character = scope == Scope::Character;
    ensure!(!text.is_empty(), "提示词不能为空。");
    ensure!(
        references.len() + usize::from(character) <= MAX_REFERENCES,
        "每次最多四张参考图，含角色正式原画。"
    );
    let edits = references
        .iter()
        .filter(|reference| reference.role == Role::Edit)
        .count();
    ensure!(edits <= 1, "每次只允许指定一张局部编辑目标。");
    if provider == Provider::Kimiarena {
        ensure!(edits == 1, "KimiArena 精修必须指定一张 edit= 编辑目标。");
        ensure!(
            !character || references.iter().any(|item| item.role == Role::Prop),
            "KimiArena 角色精修须同时提交 prop= 道具设计参考。"
        );
    }
    if character {
        ensure!(
            has_instruction(text, "改动") && has_instruction(text, "保留"),
            "角色提示词须写明‘改动：…’和‘保留：…’。"
        );
        let path = root.join(BASELINE_PATH);
        ensure!(path.is_file(), "缺少正式原画 HEAD-ARK55-01。");
        references.insert(
            0,
            Reference {
                role: Role::Identity,
                path,
            },
        );
    }
    if provider == Provider::Kimiarena {
        references.sort_by_key(|reference| reference.role != Role::Edit);
    }
    let mut guide: Vec<_> = references
        .iter()
        .enumerate()
        .map(|(index, reference)| format!("图 {}：{}。", index + 1, reference.role.labels().1))
        .collect();
    if let Some(index) = references
        .iter()
        .position(|reference| reference.role == Role::Identity)
    {
        guide.push(format!("小乐的容貌、头部与身体比例及绘本式童稚感只以图 {} 为准；其他图不得改变角色身份。角色实际 11 岁，赤足 145 cm。身体与认知符合 11 岁儿童，面部观感约 7～8 岁，服饰采用约 5～7 岁童趣审美，按 145 cm 体型合身。这些设定解释原画，不要求重新定龄或重画。", index + 1));
    } else {
        guide.push("只制作独立道具、背景或其他原创素材，画面中不出现小乐。".into());
    }
    let references = references
        .iter()
        .map(|reference| reference.read(root))
        .collect::<Result<Vec<_>>>()?;
    let mut seen = HashSet::new();
    ensure!(
        references
            .iter()
            .all(|reference| seen.insert(&reference.digest)),
        "参考图内容重复。"
    );
    let prompt = format!("{}\n\n{text}", guide.join("\n"));
    Ok(Prepared {
        scope,
        provider,
        quality,
        prompt,
        references,
        key_name,
    })
}

fn sha256(data: &[u8]) -> String {
    format!("{:x}", Sha256::digest(data))
}

fn png_dimensions(data: &[u8]) -> Result<(u32, u32)> {
    ensure!(
        data.len() >= 33
            && data.starts_with(b"\x89PNG\r\n\x1a\n\0\0\0\rIHDR")
            && data.ends_with(b"\0\0\0\0IEND\xaeB\x60\x82"),
        "服务未返回完整的 PNG。"
    );
    let width = u32::from_be_bytes(data[16..20].try_into()?);
    let height = u32::from_be_bytes(data[20..24].try_into()?);
    ensure!(
        (1..=8192).contains(&width) && (1..=8192).contains(&height),
        "返回的 PNG 尺寸无效。"
    );
    Ok((width, height))
}

pub struct OutputLock(PathBuf);

impl OutputLock {
    pub fn acquire(output: &Path) -> Result<Self> {
        fs::create_dir_all(output)?;
        let path = output.join(".生成占用");
        match fs::create_dir(&path) {
            Ok(()) => Ok(Self(path)),
            Err(error) if error.kind() == std::io::ErrorKind::AlreadyExists => {
                bail!("输出目录已有生成任务，或上次中断尚待核实。")
            }
            Err(error) => Err(error).context("无法占用输出目录。"),
        }
    }
}

impl Drop for OutputLock {
    fn drop(&mut self) {
        if let Err(error) = fs::remove_dir(&self.0) {
            eprintln!("无法释放输出目录占用：{error}");
        }
    }
}

pub struct Output {
    dir: PathBuf,
    pub name: String,
}

impl Output {
    pub fn new(dir: &Path, name: &str) -> Result<Self> {
        let first = name
            .as_bytes()
            .first()
            .is_some_and(u8::is_ascii_alphanumeric);
        ensure!(
            first
                && name.len() <= 64
                && name
                    .bytes()
                    .all(|byte| byte.is_ascii_alphanumeric() || matches!(byte, b'-' | b'_')),
            "输出名须以字母或数字开头，至多 64 位，只用字母、数字、短横线和下划线。"
        );
        let uppercase = name.to_ascii_uppercase();
        let windows_device = matches!(uppercase.as_str(), "CON" | "PRN" | "AUX" | "NUL")
            || (uppercase.len() == 4
                && (uppercase.starts_with("COM") || uppercase.starts_with("LPT"))
                && matches!(uppercase.as_bytes()[3], b'1'..=b'9'));
        ensure!(!windows_device, "输出名为 Windows 保留设备名。");
        Ok(Self {
            dir: dir.to_path_buf(),
            name: name.into(),
        })
    }

    fn path(&self, ext: &str) -> PathBuf {
        self.dir.join(format!("{}.{ext}", self.name))
    }

    pub fn check_unused(&self) -> Result<()> {
        for ext in ["png", "json", "attempt"] {
            match fs::symlink_metadata(self.path(ext)) {
                Err(error) if error.kind() == std::io::ErrorKind::NotFound => (),
                Err(error) => return Err(error.into()),
                Ok(_) => bail!("同名图片、记录或待核实请求已存在（{}）。", self.name),
            }
        }
        Ok(())
    }

    pub fn submit(&self, job: &Prepared, generate: impl FnOnce() -> Result<Vec<u8>>) -> Result<()> {
        fs::create_dir_all(&self.dir)?;
        self.check_unused()?;
        let attempt = self.path("attempt");
        // 在发起请求前原子占用文件名。中断或计量结果不明时保留记录。
        let mut marker = OpenOptions::new()
            .write(true)
            .create_new(true)
            .open(&attempt)
            .context("无法独占同名生成请求。")?;
        writeln!(
            marker,
            "准备提交 {}。如未生成完整交付，请先核对服务回执。",
            job.provider.model()
        )?;
        marker.sync_all()?;
        drop(marker);
        let bytes = generate()?;
        let (width, height) = png_dimensions(&bytes)?;
        let record = json!({
            "schema": 1,
            "created_at_utc": Utc::now().to_rfc3339(),
            "scope": job.scope.label(),
            "sdk": { "name": "xiaole-image", "version": env!("CARGO_PKG_VERSION") },
            "provider": job.provider.label(),
            "endpoint": job.provider.endpoint_path(),
            "request": job.fields(),
            "references": job.references.iter().map(|reference| &reference.record).collect::<Vec<_>>(),
            "output": { "filename": format!("{}.png", self.name), "bytes": bytes.len(),
                "width": width, "height": height, "sha256": sha256(&bytes) }
        });
        let mut image = NamedTempFile::new_in(&self.dir)?;
        image.write_all(&bytes)?;
        image.as_file().sync_all()?;
        let mut receipt = NamedTempFile::new_in(&self.dir)?;
        serde_json::to_writer_pretty(&mut receipt, &record)?;
        writeln!(receipt)?;
        receipt.as_file().sync_all()?;
        receipt
            .persist_noclobber(self.path("json"))
            .context("无法保存生成记录。")?;
        image
            .persist_noclobber(self.path("png"))
            .context("无法保存生成原图。")?;
        fs::remove_file(attempt)?;
        println!(
            "已保存 {width}×{height} PNG 与生成记录 · {}",
            self.path("png").display()
        );
        Ok(())
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn output_directory_lock_spans_different_job_names_and_releases() -> Result<()> {
        let dir = tempfile::tempdir()?;
        let first = Output::new(dir.path(), "first")?;
        let second = Output::new(dir.path(), "second")?;
        first.check_unused()?;
        second.check_unused()?;
        let lock = OutputLock::acquire(dir.path())?;
        assert!(OutputLock::acquire(dir.path()).is_err());
        drop(lock);
        assert!(OutputLock::acquire(dir.path()).is_ok());
        Ok(())
    }

    #[test]
    fn character_guidance_preserves_identity_with_multiple_references() -> Result<()> {
        let dir = tempfile::tempdir()?;
        let root = Path::new(env!("CARGO_MANIFEST_DIR"))
            .join("../..")
            .canonicalize()?;
        let asset = dir.path().join("pose.png");
        fs::write(&asset, b"\x89PNG\r\n\x1a\nfixture")?;
        let target = dir.path().join("target.png");
        fs::write(&target, b"\x89PNG\r\n\x1a\nediting fixture")?;
        let refs = vec![
            Reference {
                role: Role::Prop,
                path: asset,
            },
            Reference {
                role: Role::Edit,
                path: target,
            },
        ];
        let job = prepare(
            &root,
            Scope::Character,
            Provider::Kimiarena,
            Quality::Low,
            "改动：衣褶。\n保留：原有发型。",
            refs,
            None,
        )?;
        assert_eq!(job.references[0].record["role"], "edit");
        assert_eq!(job.references[1].record["role"], "identity");
        assert_eq!(job.references[2].record["role"], "prop");
        assert!(job.prompt.contains("只以图 2 为准；其他图不得改变角色身份"));
        assert!(job.prompt.contains("不要求重新定龄或重画"));
        Ok(())
    }
}
