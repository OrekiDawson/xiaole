use std::collections::HashMap;
use std::fs::{self, File, OpenOptions};
use std::io::{Read, Write};
use std::path::{Path, PathBuf};
use std::sync::Arc;

use anyhow::{Context, Result, bail, ensure};
use base64::{Engine as _, engine::general_purpose::STANDARD};
use chrono::Utc;
use serde::{Deserialize, Serialize};
use serde_json::{Value, json};
use tempfile::NamedTempFile;

use crate::age::{SelectedStage, WatchAssets};
use crate::cache::{Cache, digest as sha256};
use crate::prompt::{Accessory, Activity, Creation, Project, Templates, WatchIntent, WatchPrompt};
use crate::provider::{ARK_INPUT_CENTS, Encoding, RequestSpec, ark_output_cents, ark_pixels};
use crate::{Scope, Task};

const MAX_REFERENCES: usize = 4;
const MAX_REFERENCE_BYTES: u64 = 10 * 1024 * 1024;

#[derive(Clone, Copy, PartialEq, Eq)]
pub enum Role {
    Identity,
    Design,
    Edit,
    Prop,
    Device,
    Pose,
    Wardrobe,
    Cast,
    Watch,
}

impl Role {
    pub fn label(self) -> &'static str {
        match self {
            Self::Identity => "identity",
            Self::Design => "design",
            Self::Edit => "edit",
            Self::Prop => "prop",
            Self::Device => "device",
            Self::Pose => "pose",
            Self::Wardrobe => "wardrobe",
            Self::Cast => "cast",
            Self::Watch => "watch",
        }
    }
}

pub struct Reference {
    pub role: Role,
    pub age_stage: Option<String>,
    path: PathBuf,
    asset: Option<Asset>,
}

#[derive(Clone, Deserialize, Serialize)]
struct Asset {
    id: String,
    path: PathBuf,
    sha256: String,
    #[serde(default, skip_serializing_if = "Vec::is_empty")]
    age_stages: Vec<String>,
    #[serde(default)]
    status: String,
    #[serde(default, skip_serializing_if = "String::is_empty")]
    note: String,
}

#[derive(Deserialize)]
struct Manifest {
    assets: Vec<Asset>,
}

#[derive(Clone)]
struct ReferenceBytes {
    bytes: Arc<[u8]>,
    digest: String,
    mime: &'static str,
}

#[derive(Default)]
pub struct ReferenceSnapshots(HashMap<PathBuf, ReferenceBytes>);

impl ReferenceSnapshots {
    fn read(&mut self, path: &Path) -> Result<ReferenceBytes> {
        if let Some(snapshot) = self.0.get(path) {
            return Ok(snapshot.clone());
        }
        let mut bytes = Vec::new();
        File::open(path)
            .context("无法读取参考图。")?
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
        let snapshot = ReferenceBytes {
            digest: sha256(&bytes),
            bytes: bytes.into(),
            mime,
        };
        self.0.insert(path.to_path_buf(), snapshot.clone());
        Ok(snapshot)
    }
}

impl Reference {
    pub fn parse(spec: &str, inputs: &Path) -> Result<Self> {
        let (role, path) = spec.split_once('=').context("参考图格式应为 用途=路径。")?;
        let role = match role {
            "edit" => Role::Edit,
            "design" => Role::Design,
            "prop" => Role::Prop,
            "device" => Role::Device,
            "pose" => Role::Pose,
            "wardrobe" => Role::Wardrobe,
            "cast" => Role::Cast,
            _ => bail!("参考图用途应为 design、edit、prop、device、pose、wardrobe 或 cast。"),
        };
        ensure!(!path.is_empty(), "参考图路径为空。");
        Ok(Self {
            role,
            age_stage: None,
            path: inputs.join(path),
            asset: None,
        })
    }

    pub fn wardrobe(
        root: &Path,
        project: &Project,
        registry: &Path,
        style: &str,
        cache: &Cache,
    ) -> Result<Self> {
        let registry = fs::read(root.join(registry)).context("无法读取正式衣柜编号登记。")?;
        let manifest =
            fs::read(root.join(&project.asset_manifest)).context("无法读取美术资产清单。")?;
        let key = sha256(&serde_json::to_vec(&(
            "wardrobe-index-v2",
            style,
            sha256(&registry),
            sha256(&manifest),
        ))?);
        let asset = if let Some(asset) = cache
            .read("index", &key)
            .and_then(|bytes| serde_json::from_slice(&bytes).ok())
        {
            asset
        } else {
            let styles: std::collections::HashMap<String, String> =
                serde_json::from_slice(&registry).context("正式衣柜编号登记无效。")?;
            let alias = styles.get(style);
            let id = alias.map(String::as_str).unwrap_or(style);
            let data: Manifest = serde_json::from_slice(&manifest).context("美术资产清单无效。")?;
            let mut assets = data.assets.into_iter().filter(|asset| asset.id == id);
            let asset = assets
                .next()
                .context("该款式尚无可调用的正式衣柜参考，请查衣柜登记。")?;
            ensure!(assets.next().is_none(), "衣柜参考资产编号重复。");
            ensure!(
                alias.is_some()
                    || (id.starts_with("WARDROBE-")
                        && asset.status == "正式服装参考（已制作验收）"),
                "衣柜款式尚未通过制作验收。"
            );
            cache.memo("index", &key, &serde_json::to_vec(&asset)?);
            asset
        };
        ensure!(
            asset
                .path
                .components()
                .all(|part| matches!(part, std::path::Component::Normal(_))),
            "衣柜参考须使用仓库内路径。"
        );
        Ok(Self {
            role: Role::Wardrobe,
            age_stage: None,
            path: root.join(&asset.path),
            asset: Some(asset),
        })
    }

    fn watch(root: &Path, project: &Project, ids: Option<&WatchAssets>) -> Result<Option<Self>> {
        let data =
            fs::read(root.join(&project.asset_manifest)).context("无法读取美术资产清单。")?;
        let manifest: Manifest = serde_json::from_slice(&data).context("美术资产清单无效。")?;
        let official = |id, status| -> Result<Option<&Asset>> {
            let mut matches = manifest.assets.iter().filter(|asset| asset.id == id);
            let asset = matches.next();
            ensure!(matches.next().is_none(), "儿童手表参考资产编号 {id} 重复。");
            Ok(asset.filter(|asset| asset.status == status))
        };
        let prop_id = ids.map_or("D16-WATCH-01", |ids| ids.prop.as_str());
        let wearing_id = ids.map_or("D17-WATCH-01", |ids| ids.wearing.as_str());
        let prop = official(prop_id, "正式手表道具（已制作验收）")?;
        let wearing = official(wearing_id, "正式手表佩戴参考（已制作验收）")?;
        let (Some(_), Some(asset)) = (prop, wearing) else {
            return Ok(None);
        };
        ensure!(
            asset
                .path
                .components()
                .all(|part| matches!(part, std::path::Component::Normal(_))),
            "儿童手表佩戴参考须使用仓库内路径。"
        );
        ensure!(
            !asset.note.trim().is_empty(),
            "D17 缺少已验收的款式与佩戴说明。"
        );
        Ok(Some(Self {
            role: Role::Watch,
            age_stage: None,
            path: root.join(&asset.path),
            asset: Some(asset.clone()),
        }))
    }

    fn read(
        &self,
        root: &Path,
        project: Option<&Project>,
        cache: &Cache,
        snapshots: &mut ReferenceSnapshots,
        base64: bool,
    ) -> Result<ReferenceImage> {
        let path = self.path.canonicalize().context("无法打开参考图。")?;
        let ReferenceBytes {
            bytes,
            digest,
            mime,
        } = snapshots.read(&path)?;
        let name = path
            .file_name()
            .context("参考图缺少文件名。")?
            .to_string_lossy()
            .into_owned();
        let mut record = json!({ "role": self.role.label(), "filename": name,
            "sha256": digest, "bytes": bytes.len() });
        if let Some(stage) = &self.age_stage {
            record["age_stage"] = json!(stage);
        }
        if let Ok(relative) = path.strip_prefix(root) {
            let segments: Vec<_> = relative.iter().map(|part| part.to_string_lossy()).collect();
            record["repo_path"] = json!(segments.join("/"));
        }
        if let Some(asset) = &self.asset {
            ensure!(
                path.starts_with(root) && digest == asset.sha256,
                "参考图 {} 与资产清单校验值不符。",
                asset.id
            );
            record["asset_id"] = json!(asset.id);
        }
        if let Some(project) = project {
            if self.role == Role::Identity && self.age_stage.is_none() {
                ensure!(
                    digest == project.identity_sha256,
                    "正式原画 HEAD-ARK55-01 校验值不符。"
                );
                record["asset_id"] = json!("CH-PROP-ARK-55-01");
                record["baseline_id"] = json!("HEAD-ARK55-01");
                let key = sha256(&serde_json::to_vec(&(
                    &project.identity_path,
                    &project.identity_sha256,
                ))?);
                if cache.read("index", &key).is_none() {
                    cache.memo("index", &key, &serde_json::to_vec(&record)?);
                }
            } else if !matches!(self.role, Role::Identity | Role::Design) {
                ensure!(
                    digest != project.identity_sha256,
                    "正式角色原画应由角色模式自动加入。"
                );
            }
        }
        let data_url = if base64 {
            if let Some(value) = cache
                .read("reference", &digest)
                .and_then(|bytes| String::from_utf8(bytes).ok())
            {
                value
            } else {
                let value = format!("data:{mime};base64,{}", STANDARD.encode(&bytes));
                cache.memo("reference", &digest, value.as_bytes());
                value
            }
        } else {
            String::new()
        };
        Ok(ReferenceImage {
            data_url,
            bytes,
            name,
            mime,
            local_path: path,
            digest,
            record,
        })
    }
}

pub struct ReferenceImage {
    pub data_url: String,
    pub bytes: Arc<[u8]>,
    pub name: String,
    pub mime: &'static str,
    pub local_path: PathBuf,
    digest: String,
    record: Value,
}

pub struct Prepared {
    scope: Scope,
    pub spec: RequestSpec,
    pub prompt: String,
    pub references: Vec<ReferenceImage>,
    pub cache_key: String,
    template_version: String,
    age_stages: Vec<String>,
    character_conditions: Vec<Value>,
}

impl Prepared {
    pub fn print_preflight(&self, name: &str) {
        print!(
            "预检通过 {name} · {} · {} 张参考图",
            self.spec.model,
            self.references.len()
        );
        if matches!(self.spec.encoding, Encoding::Ark) {
            let size = self.spec.fields["size"]
                .as_str()
                .expect("方舟尺寸字段已预检");
            let input = self.references.len() * ARK_INPUT_CENTS;
            print!(" · {size}");
            if let Some(pixels) = ark_pixels(size) {
                let output = ark_output_cents(pixels);
                print!(
                    " · 预估 ¥{:.2}（输入 ¥{:.2}，输出 ¥{:.2}；按新生成）",
                    (input + output) as f64 / 100.0,
                    input as f64 / 100.0,
                    output as f64 / 100.0
                );
            } else {
                print!(
                    " · 预估 ¥{:.2}–{:.2}（实际输出像素由模型选择；按新生成）",
                    (input + ark_output_cents(921_600)) as f64 / 100.0,
                    (input + ark_output_cents(8_294_400)) as f64 / 100.0
                );
            }
        }
        println!();
    }

    pub fn print_prompt(&self) {
        if let Some(negative) = self.spec.fields["negative_prompt"].as_str() {
            println!("正向提示词\n{}\n\n负向提示词\n{negative}", self.prompt);
        } else {
            println!("{}", self.prompt);
        }
    }

    pub fn fields(&self) -> Value {
        let mut fields = self.spec.fields.clone();
        fields["prompt"] = json!(self.prompt);
        fields
    }

    fn key_for_template(&self, version: &str) -> Result<String> {
        let encoding = match &self.spec.encoding {
            Encoding::Ark => "ark",
            Encoding::Json { reference_field } => reference_field.as_deref().unwrap_or("json"),
            Encoding::Multipart { image_field } => *image_field,
            Encoding::CodexServer => "codex-app-server",
        };
        let inputs: Vec<_> = self
            .references
            .iter()
            .map(|reference| &reference.digest)
            .collect();
        let mut key = json!([
            "request-v1",
            self.spec.provider,
            self.spec.endpoint.as_str(),
            encoding,
            self.spec.fields,
            self.prompt,
            inputs,
            version
        ]);
        if !self.age_stages.is_empty() {
            key.as_array_mut()
                .expect("缓存请求字段是数组")
                .extend([json!(self.age_stages), json!(self.character_conditions)]);
        }
        Ok(sha256(&serde_json::to_vec(&key)?))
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
    task: &Task,
    spec: RequestSpec,
    text: &str,
    mut references: Vec<Reference>,
    templates: &Templates,
    stages: &[SelectedStage<'_>],
    cache: &Cache,
    snapshots: &mut ReferenceSnapshots,
) -> Result<Prepared> {
    let text = text.trim_start_matches('\u{feff}').trim();
    let project = templates.project.as_ref();
    let character = project.is_some() && task.scope == Scope::Character;
    ensure!(!text.is_empty(), "提示词不能为空。");
    let reference_limit = if matches!(spec.encoding, Encoding::Ark) {
        spec.reference_limit
    } else {
        MAX_REFERENCES.min(spec.reference_limit)
    };
    ensure!(
        references.len() + templates.identity_count(task, stages) <= reference_limit,
        "所选模型最多接受 {reference_limit} 张参考图，含自动加载的正式原画。"
    );
    let designing = task.creation == Some(Creation::CharacterDesign);
    ensure!(
        designing
            == references
                .iter()
                .any(|reference| reference.role == Role::Design),
        "初始角色设计必须提供 design= 参考，普通任务不能使用 design=。"
    );
    let edits = references
        .iter()
        .filter(|reference| reference.role == Role::Edit)
        .count();
    ensure!(edits <= 1, "每次只允许指定一张编辑目标。");
    if spec.provider == "kimiarena"
        && matches!(spec.encoding, Encoding::Multipart { .. })
        && character
    {
        ensure!(
            references
                .iter()
                .any(|item| matches!(item.role, Role::Prop | Role::Wardrobe)),
            "KimiArena 角色精修须同时提交相关道具或服装参考。"
        );
    }
    if project.is_some() && (character || edits > 0) {
        ensure!(
            has_instruction(text, "改动") && has_instruction(text, "保留"),
            "角色及编辑任务的提示词须写明‘改动：…’和‘保留：…’。"
        );
    }
    if let Some(project) = project.filter(|_| character && stages.is_empty()) {
        let path = root.join(&project.identity_path);
        ensure!(path.is_file(), "缺少正式原画 HEAD-ARK55-01。");
        references.insert(
            0,
            Reference {
                role: Role::Identity,
                age_stage: None,
                path,
                asset: None,
            },
        );
    }
    if let Some(project) = project.filter(|_| stages.iter().any(|stage| stage.identity.is_some())) {
        let manifest: Manifest =
            serde_json::from_slice(&fs::read(root.join(&project.asset_manifest))?)
                .context("无法核对正式身份的美术资产清单。")?;
        for stage in stages.iter().rev() {
            let Some(identity) = stage.identity else {
                continue;
            };
            ensure!(
                !identity.path.as_os_str().is_empty()
                    && identity
                        .path
                        .components()
                        .all(|part| matches!(part, std::path::Component::Normal(_))),
                "角色阶段 {} 的正式原画须使用仓库内路径。",
                stage.id
            );
            let mut entries = manifest
                .assets
                .iter()
                .filter(|asset| asset.id == identity.asset_id);
            let asset = entries
                .next()
                .with_context(|| format!("角色阶段 {} 的身份参考未登记到资产清单。", stage.id))?;
            ensure!(
                entries.next().is_none()
                    && asset.path == identity.path
                    && asset.sha256 == identity.sha256,
                "角色阶段 {} 的身份参考与资产清单不符。",
                stage.id
            );
            references.insert(
                0,
                Reference {
                    role: Role::Identity,
                    age_stage: Some(stage.id.to_owned()),
                    path: root.join(&identity.path),
                    asset: Some(asset.clone()),
                },
            );
        }
    }
    if designing {
        for reference in references
            .iter_mut()
            .filter(|reference| reference.role == Role::Design)
        {
            reference.age_stage = stages.first().map(|stage| stage.id.to_owned());
        }
    }
    let stage_watch = stages.first().and_then(|stage| stage.config.watch.as_ref());
    let watch_configured = stages.is_empty() || stage_watch.is_some();
    if !watch_configured {
        ensure!(
            task.watch_context.is_none()
                && !task
                    .accessories
                    .iter()
                    .any(|item| matches!(item, Accessory::WatchWorn | Accessory::WatchRemoved))
                && !task.activities.iter().any(|item| matches!(
                    item,
                    Activity::WatchPhoto | Activity::WatchCall | Activity::WatchPair
                )),
            "当前角色阶段未配置固定手表，请在任务正文说明适用的独立设备。"
        );
    }
    let watch = match project
        .filter(|_| watch_configured)
        .map(|_| WatchIntent::for_task(task, edits > 0))
        .transpose()?
        .unwrap_or(WatchIntent::Ignore)
    {
        WatchIntent::Ignore => WatchPrompt::Ignore,
        WatchIntent::Preserve => WatchPrompt::Preserve,
        WatchIntent::Remove => WatchPrompt::Remove,
        WatchIntent::Wear {
            expressly_requested,
        } => match Reference::watch(
            root,
            project.context("儿童手表参考需要绘本项目配置。")?,
            stage_watch,
        )? {
            None => {
                ensure!(!expressly_requested, "儿童手表须先完成 D16、D17 正式验收。");
                WatchPrompt::Pending
            }
            Some(watch) => {
                let path = watch
                    .path
                    .canonicalize()
                    .context("无法打开 D17 正式手表参考图。")?;
                if let Some(existing) = references.iter_mut().find(|reference| {
                    reference
                        .path
                        .canonicalize()
                        .is_ok_and(|candidate| candidate == path)
                        && matches!(reference.role, Role::Prop | Role::Device)
                }) {
                    *existing = watch;
                    WatchPrompt::Wear
                } else if references.len() < reference_limit
                    && !references.iter().any(|reference| {
                        reference
                            .path
                            .canonicalize()
                            .is_ok_and(|candidate| candidate == path)
                    })
                {
                    references.push(watch);
                    WatchPrompt::Wear
                } else {
                    watch.read(root, project, cache, snapshots, false)?;
                    WatchPrompt::WearFromDescription(watch.asset.expect("正式参考有资产记录").note)
                }
            }
        },
    };
    let base64 = !matches!(
        spec.encoding,
        Encoding::Multipart { .. } | Encoding::CodexServer
    );
    if matches!(
        spec.encoding,
        Encoding::Multipart { .. } | Encoding::CodexServer
    ) {
        references.sort_by_key(|reference| reference.role != Role::Edit);
    }
    let prompt = templates.compose(task, text, &references, watch, stages, Some(cache))?;
    let edit_target = references
        .iter()
        .find(|reference| reference.role == Role::Edit)
        .map(|ref_| &ref_.path);
    let references = references
        .iter()
        .map(|reference| reference.read(root, project, cache, snapshots, base64))
        .collect::<Result<Vec<_>>>()?;
    let mut seen = HashMap::new();
    for (index, reference) in references.iter().enumerate() {
        if let Some(previous) = seen.insert(&reference.digest, index + 1) {
            bail!(
                "参考图 {previous} 和 {} 内容重复（{}）。请删去重复引用，并核对提示词里的图号。",
                index + 1,
                reference.name
            );
        }
    }
    if let Some(project) =
        project.filter(|_| character && !designing && (!stages.is_empty() || templates.legacy))
    {
        let implicit_main = templates.legacy.then_some("primary-upper");
        let stage_ids: Vec<_> = stages
            .iter()
            .map(|stage| stage.id)
            .chain(implicit_main)
            .collect();
        if let Some((path, target)) =
            edit_target.zip(references.iter().find(|ref_| ref_.record["role"] == "edit"))
        {
            ensure_edit_stages(root, project, path, &target.digest, &stage_ids)?;
        }
    }
    let character_conditions = stages
        .iter()
        .map(|stage| {
            let mut record = json!({
                "age_stage": stage.id, "scene": task.scene,
                "barefoot_height_cm": stage.barefoot_height(),
                "visual_height_cm_display": stage.height,
            });
            if let Some(grade) = stage.school.grade {
                record["school_grade"] = json!(grade);
            }
            if let Some(status) = stage.school.pioneer_status {
                record["pioneer_status"] = json!(status);
            }
            record
        })
        .collect();
    let mut request = Prepared {
        scope: task.scope,
        spec,
        prompt,
        references,
        cache_key: String::new(),
        template_version: templates.version.clone(),
        age_stages: stages.iter().map(|stage| stage.id.to_owned()).collect(),
        character_conditions,
    };
    request.cache_key = request.key_for_template(&request.template_version)?;
    Ok(request)
}

fn ensure_edit_stages(
    root: &Path,
    project: &Project,
    path: &Path,
    digest: &str,
    stages: &[&str],
) -> Result<()> {
    let record = fs::read(path.with_extension("json"))
        .ok()
        .and_then(|bytes| serde_json::from_slice::<Value>(&bytes).ok())
        .filter(|record| record["output"]["sha256"].as_str() == Some(digest));
    let receipt_matches = record.is_none_or(|record| {
        if let Some(previous) = record["age_stages"].as_array() {
            previous.len() == stages.len()
                && previous
                    .iter()
                    .zip(stages)
                    .all(|(old, new)| old.as_str() == Some(*new))
        } else if record["references"].as_array().is_some_and(|references| {
            references.iter().any(|reference| {
                reference["role"] == "identity" && reference["sha256"] == project.identity_sha256
            })
        }) {
            stages == ["primary-upper"]
        } else {
            true
        }
    });
    let manifest: Manifest = serde_json::from_slice(&fs::read(root.join(&project.asset_manifest))?)
        .context("无法核对编辑底稿的美术资产清单。")?;
    let registry_matches = manifest
        .assets
        .iter()
        .filter(|asset| asset.sha256 == digest && !asset.age_stages.is_empty())
        .all(|asset| {
            asset.age_stages.len() == stages.len()
                && asset
                    .age_stages
                    .iter()
                    .zip(stages)
                    .all(|(old, new)| old.as_str() == *new)
        });
    let identity_matches = project
        .identity_stage(digest)?
        .is_none_or(|identity| stages == [identity]);
    ensure!(
        receipt_matches && registry_matches && identity_matches,
        "精修任务的角色阶段须与编辑底稿一致；另行设计需使用明确的初始角色设计任务。"
    );
    Ok(())
}

pub fn png_dimensions(data: &[u8]) -> Result<(u32, u32)> {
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

    pub fn path(&self, ext: &str) -> PathBuf {
        self.dir.join(format!("{}.{ext}", self.name))
    }

    pub fn completed_key(&self, job: &Prepared) -> Result<Option<String>> {
        if self.path("attempt").exists() {
            return Ok(None);
        }
        let Some(text) = xiaole_text::Text::read_optional(&self.path("json"))? else {
            return Ok(None);
        };
        let completion = || {
            let record: Value = serde_json::from_str(&text.content).ok()?;
            let key = record["cache"]["key"].as_str()?;
            let version = record["cache"]["template_version"].as_str()?;
            // 规范更新会改变缓存版本，只有当前请求仍能算出交付时的原键才认可成品。
            if job.key_for_template(version).ok()? != key {
                return None;
            }
            let image = fs::read(self.path("png")).ok()?;
            let (width, height) = png_dimensions(&image).ok()?;
            let output = &record["output"];
            (output["sha256"].as_str() == Some(sha256(&image).as_str())
                && output["width"].as_u64() == Some(u64::from(width))
                && output["height"].as_u64() == Some(u64::from(height))
                && output["bytes"].as_u64() == Some(image.len() as u64))
            .then(|| key.to_owned())
        };
        Ok(completion())
    }

    fn is_own_attempt(&self, key: &str) -> Result<bool> {
        let path = self.path("attempt");
        if !fs::symlink_metadata(&path).is_ok_and(|meta| meta.is_file() && meta.len() < 1024) {
            return Ok(false);
        }
        Ok(xiaole_text::Text::read_optional(&path)?
            .is_some_and(|text| text.content.lines().next() == Some(key)))
    }

    pub fn check_unused(&self, resume_key: Option<&str>) -> Result<()> {
        for ext in ["png", "json", "attempt"] {
            match fs::symlink_metadata(self.path(ext)) {
                Err(error) if error.kind() == std::io::ErrorKind::NotFound => (),
                Err(error) => return Err(error.into()),
                Ok(meta) => {
                    if let Some(key) = resume_key
                        && meta.is_file()
                        && (ext != "attempt" || self.is_own_attempt(key)?)
                    {
                        continue;
                    }
                    bail!("同名图片、记录或待核实请求已存在（{}）。", self.name);
                }
            }
        }
        Ok(())
    }

    pub async fn submit(
        &self,
        job: &Prepared,
        resume_key: Option<&str>,
        generate: impl std::future::Future<
            Output = Result<(
                Vec<u8>,
                bool,
                Vec<crate::service::RetryEvent>,
                Option<crate::service::CodexSession>,
            )>,
        >,
    ) -> Result<()> {
        fs::create_dir_all(&self.dir)?;
        self.check_unused(resume_key)?;
        let attempt = self.path("attempt");
        // 在发起请求前原子占用文件名。中断或计量结果不明时保留记录。
        let resuming = match resume_key {
            Some(key) => self.is_own_attempt(key)?,
            None => false,
        };
        if !resuming {
            let mut marker = OpenOptions::new()
                .write(true)
                .create_new(true)
                .open(&attempt)
                .context("无法独占同名生成请求。")?;
            writeln!(
                marker,
                "{}\n准备提交 {}。如未生成完整交付，请先核对服务回执。",
                job.cache_key, job.spec.model
            )?;
            marker.sync_all()?;
        }
        let (bytes, cache_hit, retries, codex_session) = match generate.await {
            Err(error) if error.is::<crate::service::Rejected>() => {
                fs::remove_file(&attempt).context("无法释放已拒绝请求的输出名称。")?;
                return Err(error);
            }
            result => result?,
        };
        let (width, height) = png_dimensions(&bytes)?;
        let mut record = json!({
            "schema": 1,
            "created_at_utc": Utc::now().to_rfc3339(),
            "scope": job.scope.label(),
            "sdk": { "name": "xiaole-image", "version": env!("CARGO_PKG_VERSION") },
            "provider": job.spec.provider,
            "endpoint": job.spec.endpoint.path(),
            "cache": {"key": job.cache_key, "hit": cache_hit, "template_version": job.template_version},
            "request": job.fields(),
            "references": job.references.iter().map(|reference| &reference.record).collect::<Vec<_>>(),
            "retries": retries,
            "output": { "filename": format!("{}.png", self.name), "bytes": bytes.len(),
                "width": width, "height": height, "sha256": sha256(&bytes) }
        });
        if matches!(job.spec.encoding, Encoding::Ark) {
            let output_pixels = u64::from(width) * u64::from(height);
            let count = job.references.len();
            let output = ark_output_cents(output_pixels);
            record["pricing_estimate"] = json!({
                "currency": "CNY",
                "input_images": count,
                "input_cents": count * ARK_INPUT_CENTS,
                "output_pixels": output_pixels,
                "output_cents": output,
                "total_cents": count * ARK_INPUT_CENTS + output,
                "cache_reuse": cache_hit,
            });
        }
        if !job.age_stages.is_empty() {
            record["age_stages"] = json!(job.age_stages);
            record["character_conditions"] = json!(job.character_conditions);
        }
        let keep_cleanup_marker = codex_session
            .as_ref()
            .is_some_and(|session| session.cleanup_pending);
        if let Some(session) = codex_session {
            record["codex_session"] = json!({
                "thread_id": session.thread_id,
                "session_id": session.session_id,
                "archived": session.archived,
                "deleted_after_archive_failure": session.deleted,
                "archive_error": session.archive_error,
                "delete_error": session.delete_error,
                "cleanup_pending": session.cleanup_pending
            });
        }
        let image_path = self.path("png");
        let receipt_path = self.path("json");
        let image_exists = resume_key.is_some() && image_path.is_file();
        let receipt_exists = resume_key.is_some() && receipt_path.is_file();
        if image_exists {
            ensure!(
                fs::read(&image_path)? == bytes,
                "现有原图与本次付费结果不同，无法恢复。"
            );
        }
        if receipt_exists {
            let saved: Value = serde_json::from_slice(&fs::read(&receipt_path)?)?;
            ensure!(
                saved["cache"]["key"] == record["cache"]["key"]
                    && saved["output"] == record["output"],
                "现有生成记录与本次付费结果不同，无法恢复。"
            );
        }
        if !receipt_exists {
            let mut receipt = NamedTempFile::new_in(&self.dir)?;
            serde_json::to_writer_pretty(&mut receipt, &record)?;
            writeln!(receipt)?;
            receipt.as_file().sync_all()?;
            receipt
                .persist_noclobber(receipt_path)
                .context("无法保存生成记录。")?;
        }
        if !image_exists {
            let mut image = NamedTempFile::new_in(&self.dir)?;
            image.write_all(&bytes)?;
            image.as_file().sync_all()?;
            image
                .persist_noclobber(&image_path)
                .context("无法保存生成原图。")?;
        }
        let staged = self.path("codex-stage.png");
        if staged.exists() {
            fs::remove_file(staged).context("已归档会话，但无法清理已交付的临时图像副本。")?;
        }
        if !keep_cleanup_marker {
            fs::remove_file(attempt)?;
        }
        let status = if cache_hit {
            "缓存命中，已复用"
        } else {
            "已保存"
        };
        println!(
            "{status} {width}×{height} PNG 与生成记录 · {}",
            self.path("png").display()
        );
        Ok(())
    }
}
