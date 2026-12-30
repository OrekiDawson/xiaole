use std::collections::BTreeMap;
use std::fs;
use std::path::Path;

use anyhow::{Context, Result, ensure};
use reqwest::Url;
use serde::Deserialize;
use serde_json::{Value, json};

use crate::service::{Network, kimi_base};
use crate::{SizeProfile, Task};

#[derive(Default, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct Providers {
    default_provider: Option<String>,
    default_model: Option<String>,
    #[serde(default)]
    providers: BTreeMap<String, Provider>,
    #[serde(default)]
    batch_limits: BTreeMap<String, BatchLimit>,
    #[serde(default)]
    reliability: BTreeMap<String, crate::reliability::Settings>,
}

#[derive(Deserialize)]
#[serde(deny_unknown_fields)]
struct BatchLimit {
    total: std::num::NonZeroUsize,
    #[serde(default)]
    reserved_for_other_devices: usize,
}

#[derive(Deserialize)]
#[serde(deny_unknown_fields)]
struct Provider {
    base_url: String,
    key_env: String,
    network: Option<Network>,
    default_model: Option<String>,
    models: BTreeMap<String, Model>,
}

#[derive(Clone, Deserialize)]
#[serde(deny_unknown_fields)]
struct Model {
    id: String,
    #[serde(default)]
    generate: bool,
    #[serde(default)]
    edit: bool,
    #[serde(default)]
    max_references: usize,
    image_field: Option<ImageField>,
    generate_reference_field: Option<String>,
    #[serde(default)]
    sizes: Vec<String>,
    default_size: Option<String>,
    #[serde(default)]
    qualities: Vec<String>,
    default_quality: Option<String>,
    #[serde(default)]
    reasoning_efforts: Vec<String>,
    default_reasoning_effort: Option<String>,
    response_format: Option<ResponseFormat>,
    #[serde(default)]
    send_png_format: bool,
    #[serde(default)]
    negative_prompt: bool,
}

#[derive(Clone, Copy, Deserialize)]
#[serde(rename_all = "kebab-case")]
enum ImageField {
    Single,
    Array,
}

#[derive(Clone, Copy, Deserialize)]
#[serde(rename_all = "snake_case")]
enum ResponseFormat {
    B64Json,
    Url,
}

pub enum Encoding {
    Ark,
    Json { reference_field: Option<String> },
    Multipart { image_field: &'static str },
    CodexServer,
}

#[derive(Clone, Copy)]
pub enum CredentialSource {
    Process,
    WindowsUserFirst,
    ProcessThenWindowsUser,
}

pub struct RequestSpec {
    pub provider: String,
    pub endpoint: Url,
    pub network: Network,
    pub model: String,
    pub key_env: String,
    pub credential_source: CredentialSource,
    pub fields: Value,
    pub encoding: Encoding,
    pub reference_limit: usize,
    pub negative_prompt: bool,
}

fn identifier(value: &str) -> bool {
    !value.is_empty()
        && value
            .bytes()
            .all(|byte| byte.is_ascii_alphanumeric() || byte == b'_')
}

pub fn ark_pixels(value: &str) -> Option<u64> {
    let (width, height) = value.split_once(['x', 'X', '×'])?;
    let width = width.parse::<u64>().ok()?;
    let height = height.parse::<u64>().ok()?;
    let pixels = width.checked_mul(height)?;
    ((921_600..=8_294_400).contains(&pixels)
        && width <= height.saturating_mul(16)
        && height <= width.saturating_mul(16))
    .then_some(pixels)
}

pub const ARK_INPUT_CENTS: usize = 5;

pub fn ark_output_cents(pixels: u64) -> usize {
    match pixels {
        0..=2_610_000 => 13,
        2_610_001..=4_630_000 => 23,
        _ => 52,
    }
}

pub fn validate_web_url(url: &Url) -> Result<()> {
    let loopback = url.host_str().is_some_and(|host| {
        host == "localhost"
            || host
                .trim_matches(['[', ']'])
                .parse::<std::net::IpAddr>()
                .is_ok_and(|address| address.is_loopback())
    });
    ensure!(
        (url.scheme() == "https" || (url.scheme() == "http" && loopback))
            && url.host().is_some()
            && url.username().is_empty()
            && url.password().is_none()
            && url.fragment().is_none(),
        "地址须为 HTTPS（本地模拟可用回环 HTTP），且不含用户信息及片段。"
    );
    Ok(())
}

impl Providers {
    pub fn load(explicit: Option<&Path>) -> Result<Self> {
        let default = dirs::config_dir().map(|path| path.join("xiaole-image/providers.json"));
        let Some(path) = explicit.or(default.as_deref()) else {
            return Ok(Self::default());
        };
        let content = match fs::read_to_string(path) {
            Ok(content) => content,
            Err(error) if explicit.is_none() && error.kind() == std::io::ErrorKind::NotFound => {
                return Ok(Self::default());
            }
            Err(error) => return Err(error).context("无法读取本机 Provider 配置。"),
        };
        crate::parse_document(path, &content).context("本机 Provider 配置无效。")
    }

    pub fn reliability(&self, spec: &RequestSpec) -> crate::reliability::Policy {
        self.reliability
            .get(&spec.provider)
            .copied()
            .unwrap_or_default()
            .policy(matches!(spec.encoding, Encoding::Ark))
    }

    pub fn batch_limit(&self, spec: &RequestSpec) -> Result<(Url, usize)> {
        if matches!(spec.encoding, Encoding::CodexServer) {
            return Ok((spec.endpoint.clone(), 1));
        }
        let mut endpoint = spec.endpoint.clone();
        let (base, _) = endpoint
            .path()
            .rsplit_once("/images/")
            .context("无法识别生图端点。")?;
        endpoint.set_path(&base.to_owned());
        let mut available = None;
        for (name, limit) in &self.batch_limits {
            let same_endpoint = name == &spec.provider
                || (spec.provider == "ark" && name == "seedream")
                || self.providers.get(name).is_some_and(|provider| {
                    Url::parse(&provider.base_url).is_ok_and(|mut url| {
                        url.set_path(&url.path().trim_end_matches('/').to_owned());
                        url == endpoint
                    })
                });
            if same_endpoint {
                let slots = limit
                    .total
                    .get()
                    .checked_sub(limit.reserved_for_other_devices)
                    .with_context(|| format!("{name} 的其他设备预留超过 Provider 总并发额度。"))?;
                available = Some(available.map_or(slots, |previous: usize| previous.min(slots)));
            }
        }
        Ok((endpoint, available.unwrap_or(1)))
    }

    pub fn resolve(
        &self,
        task: &Task,
        default_provider: &str,
        editing: bool,
        references: usize,
    ) -> Result<RequestSpec> {
        let name = task
            .provider
            .as_deref()
            .or(self.default_provider.as_deref())
            .unwrap_or(default_provider);
        let configured_default = self
            .default_provider
            .as_deref()
            .filter(|provider| *provider == name)
            .and(self.default_model.as_deref());
        let requested = task.model.as_deref().or(configured_default);
        ensure!(
            task.size_profile.is_none() || matches!(name, "ark" | "seedream"),
            "--size-profile 只适用于火山方舟。"
        );
        ensure!(
            task.size_profile.is_none() || task.size.is_none(),
            "--size 与 --size-profile 不能同时指定。"
        );
        let use_legacy_credentials = task.use_kimiarena_env || task.use_active_kimiarena_channel;
        ensure!(
            !(task.use_kimiarena_env && task.use_active_kimiarena_channel),
            "KimiArena 凭据来源只能选一种。"
        );
        if matches!(name, "ark" | "seedream" | "codex-server") {
            ensure!(
                task.reasoning_effort.is_none(),
                "所选渠道未登记图像推理强度。"
            );
        }
        if name == "codex-server" {
            ensure!(
                task.size.is_none(),
                "Codex Server 当前按内置图像工具选择尺寸，不接受 --size。"
            );
            ensure!(
                task.quality.is_none(),
                "Codex Server 当前不接受 --quality。"
            );
            ensure!(
                !use_legacy_credentials,
                "Codex Server 使用本机 Codex 登录状态，不接受 KimiArena 凭据选项。"
            );
            return Ok(RequestSpec {
                provider: "codex-server".into(),
                endpoint: Url::parse("http://127.0.0.1/codex-app-server")?,
                network: Network::Direct,
                model: "codex-image-generation".into(),
                key_env: String::new(),
                credential_source: CredentialSource::Process,
                fields: json!({"interface": "codex-app-server", "sandbox": "readOnly"}),
                encoding: Encoding::CodexServer,
                reference_limit: 4,
                negative_prompt: false,
            });
        }
        if matches!(name, "ark" | "seedream") {
            ensure!(
                !use_legacy_credentials,
                "KimiArena 凭据选项须与 KimiArena 渠道一起使用。"
            );
            let model = "doubao-seedream-5-5-261028";
            ensure!(
                requested.is_none_or(|id| id == model),
                "原生 Seedream 当前只支持已登记模型。"
            );
            ensure!(task.quality.is_none(), "原生 Seedream 不接受 --quality。");
            let profile = task
                .size_profile
                .unwrap_or_else(|| SizeProfile::for_task(task));
            let size = task.size.as_deref().unwrap_or_else(|| profile.dimensions());
            let size = size.replace(['X', '×'], "x");
            ensure!(
                matches!(size.as_str(), "1K" | "1.5K" | "2K") || ark_pixels(&size).is_some(),
                "Seedream 5.5 尺寸可选 1K、1.5K、2K，或指定 WxH（总像素 921600–8294400，宽高比 1:16–16:1）；不支持 3K 档位。"
            );
            return Ok(RequestSpec {
                provider: "ark".into(),
                endpoint: Url::parse(
                    "https://ark.cn-beijing.volces.com/api/v3/images/generations",
                )?,
                network: Network::Direct,
                model: model.into(),
                key_env: "ARK_API_KEY".into(),
                credential_source: CredentialSource::WindowsUserFirst,
                fields: json!({"model": model, "size": size, "response_format": "b64_json", "output_format": "png", "watermark": false}),
                encoding: Encoding::Ark,
                reference_limit: 10,
                negative_prompt: false,
            });
        }
        let legacy;
        let (provider, credential_source) = if let Some(provider) = self.providers.get(name) {
            ensure!(
                !use_legacy_credentials,
                "自定义 Provider 请使用配置中的 key_env。"
            );
            (provider, CredentialSource::Process)
        } else if name == "kimiarena" {
            let home = dirs::home_dir().context("找不到本机用户目录。")?;
            let path = home.join(".dsh-go/agents/backends/codex/channels.json");
            if editing {
                let default_model = Model {
                    id: "gpt-image-2".into(),
                    generate: false,
                    edit: true,
                    max_references: 4,
                    image_field: Some(ImageField::Array),
                    generate_reference_field: None,
                    sizes: vec!["auto".into()],
                    default_size: Some("auto".into()),
                    qualities: ["low", "medium", "high"].map(String::from).to_vec(),
                    default_quality: Some("high".into()),
                    reasoning_efforts: Vec::new(),
                    default_reasoning_effort: None,
                    response_format: None,
                    send_png_format: true,
                    negative_prompt: false,
                };
                let sunburst = Model {
                    id: "gpt-image-2.6-sunburst".into(),
                    max_references: 3,
                    qualities: vec!["high".into()],
                    reasoning_efforts: vec!["high".into()],
                    ..default_model.clone()
                };
                legacy = Provider {
                    base_url: kimi_base(&path)?.to_string(),
                    key_env: if task.use_active_kimiarena_channel {
                        "DSH_TUI_CODEX_CHANNEL_TOKEN"
                    } else {
                        "KIMIARENA_API_KEY"
                    }
                    .into(),
                    network: Some(Network::Direct),
                    default_model: Some("gpt-image-2".into()),
                    models: BTreeMap::from([
                        (default_model.id.clone(), default_model),
                        (sunburst.id.clone(), sunburst),
                    ]),
                };
                let source = if task.use_active_kimiarena_channel {
                    CredentialSource::Process
                } else {
                    CredentialSource::ProcessThenWindowsUser
                };
                (&legacy, source)
            } else {
                anyhow::bail!("KimiArena 适配器支持 edit 与 refine。")
            }
        } else {
            anyhow::bail!("未登记该 Provider，请检查 --provider 或本机配置。")
        };
        let alias = requested
            .or(provider.default_model.as_deref())
            .context("请选择 --model 或配置此 Provider 的 default_model。")?;
        let model = provider
            .models
            .get(alias)
            .context("未登记该模型，请检查所选 Provider 的 models。")?;
        ensure!(
            !model.id.trim().is_empty() && identifier(&provider.key_env),
            "模型 ID 或凭据环境变量名无效。"
        );
        ensure!(
            if editing { model.edit } else { model.generate },
            "所选模型不支持本次生成或编辑模式。"
        );
        ensure!(
            references <= model.max_references,
            "所选模型最多接受 {} 张参考图，本次有 {references} 张。",
            model.max_references
        );
        let encoding = if editing {
            let field = match model.image_field {
                Some(ImageField::Single) => {
                    ensure!(references == 1, "此模型的单图编辑仅接受一张参考图。");
                    "image"
                }
                Some(ImageField::Array) => "image[]",
                None => anyhow::bail!("编辑模型须配置 image_field（single 或 array）。"),
            };
            Encoding::Multipart { image_field: field }
        } else {
            let reference_field = model.generate_reference_field.clone();
            ensure!(
                references == 0 || reference_field.is_some(),
                "所选模型的生成接口不支持参考图，请检查能力或选择编辑任务。"
            );
            if let Some(field) = &reference_field {
                ensure!(
                    identifier(field)
                        && !matches!(
                            field.as_str(),
                            "model"
                                | "prompt"
                                | "size"
                                | "quality"
                                | "n"
                                | "output_format"
                                | "response_format"
                                | "negative_prompt"
                                | "reasoning_effort"
                        ),
                    "生成参考图扩展字段无效或与常规字段冲突。"
                );
            }
            Encoding::Json { reference_field }
        };
        let reference_limit = match &encoding {
            Encoding::Multipart {
                image_field: "image",
            } => 1,
            Encoding::Json {
                reference_field: None,
            } => 0,
            _ => model.max_references,
        };
        let mut endpoint = Url::parse(&provider.base_url)
            .map_err(|_| anyhow::anyhow!("Provider 的 API Base URL 无效。"))?;
        validate_web_url(&endpoint)?;
        ensure!(
            endpoint.query().is_none(),
            "Provider 的 API Base URL 不得包含查询参数。"
        );
        let suffix = if editing { "edits" } else { "generations" };
        endpoint.set_path(&format!(
            "{}/images/{suffix}",
            endpoint.path().trim_end_matches('/')
        ));
        let mut fields = json!({"model": model.id, "n": 1});
        for (name, chosen, default, values) in [
            (
                "size",
                task.size.as_deref(),
                model.default_size.as_deref(),
                &model.sizes,
            ),
            (
                "quality",
                task.quality.as_deref(),
                model.default_quality.as_deref(),
                &model.qualities,
            ),
            (
                "reasoning_effort",
                task.reasoning_effort.as_deref(),
                model.default_reasoning_effort.as_deref(),
                &model.reasoning_efforts,
            ),
        ] {
            if let Some(value) = chosen.or(default) {
                ensure!(
                    values.iter().any(|allowed| allowed == value),
                    "所选模型不支持指定的 {name}，允许值见本机配置。"
                );
                fields[name] = json!(value);
            }
        }
        if let Some(format) = model.response_format {
            fields["response_format"] = json!(match format {
                ResponseFormat::B64Json => "b64_json",
                ResponseFormat::Url => "url",
            });
        }
        if model.send_png_format {
            fields["output_format"] = json!("png");
        }
        Ok(RequestSpec {
            provider: name.into(),
            endpoint,
            network: provider.network.unwrap_or(Network::Proxy),
            model: model.id.clone(),
            key_env: provider.key_env.clone(),
            credential_source,
            fields,
            encoding,
            reference_limit,
            negative_prompt: model.negative_prompt,
        })
    }
}

#[cfg(test)]
mod tests {
    use super::{ark_output_cents, ark_pixels};

    #[test]
    fn seedream_55_prices_include_the_tier_boundary() {
        for (pixels, cents) in [
            (2_610_000, 13),
            (2_610_001, 23),
            (4_630_000, 23),
            (4_630_001, 52),
        ] {
            assert_eq!(ark_output_cents(pixels), cents, "{pixels}");
        }
    }

    #[test]
    fn seedream_55_size_validation_matches_documented_options() {
        for size in [
            "2048x2048",
            "2496x1664",
            "1664x2496",
            "2304x3456",
            "3840x2160",
        ] {
            assert!(ark_pixels(size).is_some(), "expected {size} to be valid");
        }
        for size in ["3K", "512x512", "10000x10000", "1x16000", "abc"] {
            assert!(ark_pixels(size).is_none(), "expected {size} to be invalid");
        }
    }
}
