use std::env;
use std::fs;
use std::hash::{BuildHasher, RandomState};
use std::path::Path;
use std::sync::Arc;
#[cfg(test)]
use std::thread;
use std::time::{Duration, Instant};

use anyhow::{Context, Result, bail, ensure};
use base64::{Engine as _, engine::general_purpose::STANDARD};
use clap::ValueEnum;
use reqwest::{
    Client, ClientBuilder, Proxy, RequestBuilder, Response, StatusCode, Url, header::RETRY_AFTER,
    multipart, redirect, retry,
};
use serde::{Deserialize, Serialize};
use serde_json::{Value, json};
use tokio::sync::{Semaphore, SemaphorePermit};

use crate::artwork::Prepared;
use crate::provider::{CredentialSource, Encoding, validate_web_url};
use crate::reliability::{Circuits, Health, Policy};

#[derive(Clone, Copy, PartialEq, Eq, Debug, ValueEnum, Deserialize)]
#[serde(rename_all = "kebab-case")]
pub enum Network {
    Direct,
    Proxy,
}

pub struct Connection<'a> {
    client: Client,
    endpoint: Url,
    key: String,
    circuits: &'a Circuits,
    slots: Option<&'a RequestSlots>,
}

pub struct RequestSlots {
    pub total: Arc<Semaphore>,
    pub provider: Arc<Semaphore>,
}

pub type RequestPermit<'a> = (SemaphorePermit<'a>, SemaphorePermit<'a>);

impl RequestSlots {
    pub async fn acquire(&self, retries: &Retries) -> Result<RequestPermit<'_>> {
        let remaining = retries.remaining().context("已达单任务总超时。")?;
        tokio::time::timeout(remaining, async {
            let provider = self.provider.acquire().await?;
            Ok::<_, tokio::sync::AcquireError>((provider, self.total.acquire().await?))
        })
        .await
        .context("等待请求并发额度时达到单任务总超时。")?
        .context("请求并发许可已关闭。")
    }
}

pub fn connect<'a>(
    job: &Prepared,
    network: Option<Network>,
    circuits: &'a Circuits,
    policy: Policy,
    slots: Option<&'a RequestSlots>,
) -> Result<Connection<'a>> {
    let name = job.spec.key_env.as_str();
    let key = credential(
        name,
        job.spec.credential_source,
        || env::var(name).ok(),
        || windows_user_key(name),
    )?;
    let client = build_client(
        network.unwrap_or(job.spec.network),
        policy.connect,
        policy.io,
        configured_proxy,
    )?;
    Ok(Connection {
        client,
        endpoint: job.spec.endpoint.clone(),
        key,
        circuits,
        slots,
    })
}

fn build_client(
    network: Network,
    connect_timeout: Duration,
    io_timeout: Duration,
    proxy_address: impl FnOnce() -> Option<String>,
) -> Result<Client> {
    let mut builder: ClientBuilder = Client::builder()
        .no_proxy()
        .redirect(redirect::Policy::none())
        .retry(retry::never())
        .connect_timeout(connect_timeout)
        .read_timeout(io_timeout);
    if network == Network::Proxy {
        let address = proxy_address().context("代理模式找不到本机代理。请检查代理环境或系统配置，也可显式指定 --network direct 排障。")?;
        let proxy = Proxy::all(address).map_err(|_| anyhow::anyhow!("本机代理地址无效。"))?;
        builder = builder.proxy(proxy);
    }
    builder
        .build()
        .map_err(|_| anyhow::anyhow!("无法初始化所选渠道的 HTTP 客户端。"))
}

fn configured_proxy() -> Option<String> {
    [
        "HTTPS_PROXY",
        "https_proxy",
        "ALL_PROXY",
        "all_proxy",
        "HTTP_PROXY",
        "http_proxy",
    ]
    .iter()
    .filter_map(|name| env::var(name).ok())
    .map(|address| address.trim().to_owned())
    .find(|address| !address.is_empty())
    .or_else(windows_proxy)
}

#[cfg(windows)]
fn windows_proxy() -> Option<String> {
    use winreg::{RegKey, enums::HKEY_CURRENT_USER};
    let user = RegKey::predef(HKEY_CURRENT_USER);
    let settings = user
        .open_subkey(r"Software\Microsoft\Windows\CurrentVersion\Internet Settings")
        .ok()?;
    read_windows_proxy(&settings)
}

#[cfg(windows)]
fn read_windows_proxy(settings: &winreg::RegKey) -> Option<String> {
    if settings.get_value::<u32, _>("ProxyEnable").ok()? == 0 {
        return None;
    }
    let address: String = settings.get_value("ProxyServer").ok()?;
    proxy_from_windows_settings(&address)
}

#[cfg(any(windows, test))]
fn proxy_from_windows_settings(address: &str) -> Option<String> {
    let chosen = if address.contains('=') {
        let entries: Vec<_> = address
            .split(';')
            .filter_map(|e| e.split_once('='))
            .collect();
        ["https", "http", "socks"].iter().find_map(|kind| {
            entries
                .iter()
                .find(|(key, _)| key.trim().eq_ignore_ascii_case(kind))
                .map(|(_, value)| (value.trim(), *kind == "socks"))
        })?
    } else {
        (address.trim(), false)
    };
    let (value, socks) = chosen;
    if value.is_empty() {
        return None;
    }
    let scheme = if socks { "socks5h" } else { "http" };
    Some(if value.contains("://") {
        value.into()
    } else {
        format!("{scheme}://{value}")
    })
}

#[cfg(not(windows))]
fn windows_proxy() -> Option<String> {
    None
}

fn credential(
    name: &str,
    source: CredentialSource,
    process_setting: impl FnOnce() -> Option<String>,
    user_setting: impl FnOnce() -> Option<String>,
) -> Result<String> {
    let key = match source {
        CredentialSource::Process => process_setting(),
        CredentialSource::WindowsUserFirst => user_setting().or_else(process_setting),
        CredentialSource::ProcessThenWindowsUser => process_setting().or_else(user_setting),
    }
    .with_context(|| format!("当前环境未配置 {name}。"))?;
    ensure!(
        (8..=512).contains(&key.len()) && key.bytes().all(|byte| byte.is_ascii_graphic()),
        "{name} 的格式无效。"
    );
    Ok(key)
}

#[cfg(windows)]
fn windows_user_key(name: &str) -> Option<String> {
    use winreg::{RegKey, enums::HKEY_CURRENT_USER};
    let environment = RegKey::predef(HKEY_CURRENT_USER)
        .open_subkey("Environment")
        .ok()?;
    read_windows_user_key(&environment, name)
}

#[cfg(windows)]
fn read_windows_user_key(environment: &winreg::RegKey, name: &str) -> Option<String> {
    environment.get_value(name).ok()
}

#[cfg(not(windows))]
fn windows_user_key(_name: &str) -> Option<String> {
    None
}

#[derive(Deserialize)]
struct Channels {
    channels: Vec<Channel>,
}

#[derive(Deserialize)]
struct Channel {
    id: String,
    #[serde(rename = "baseUrl")]
    base_url: Option<String>,
}

pub fn kimi_base(path: &Path) -> Result<Url> {
    let file = fs::read_to_string(path).context("找不到本机 KimiArena 渠道配置。")?;
    let config: Channels = serde_json::from_str(file.trim_start_matches('\u{feff}'))
        .map_err(|_| anyhow::anyhow!("现有渠道配置无法读取。"))?;
    let mut matches = config
        .channels
        .iter()
        .filter(|channel| channel.id == "kimiarena");
    let address = matches
        .next()
        .and_then(|channel| channel.base_url.as_deref())
        .context("找不到现有 KimiArena 渠道。")?;
    ensure!(matches.next().is_none(), "KimiArena 渠道配置不唯一。");
    validate_kimi_base(address)
}

fn validate_kimi_base(address: &str) -> Result<Url> {
    let base = Url::parse(address).map_err(|_| anyhow::anyhow!("KimiArena 渠道地址无效。"))?;
    let path = base.path().trim_end_matches('/');
    let valid_path = path.strip_prefix("/v").is_some_and(|version| {
        !version.is_empty() && version.bytes().all(|byte| byte.is_ascii_digit())
    });
    ensure!(
        base.scheme() == "https"
            && base.host_str() == Some("kimiarena.com")
            && base.port().is_none()
            && base.username().is_empty()
            && base.password().is_none()
            && base.query().is_none()
            && base.fragment().is_none()
            && valid_path,
        "KimiArena 渠道地址校验失败。"
    );
    Ok(base)
}

fn image_payload(job: &Prepared, field: Option<&str>) -> Value {
    let mut payload = job.fields();
    if let Some(field) = field {
        let refs: Vec<_> = job.references.iter().map(|image| &image.data_url).collect();
        match refs.as_slice() {
            [] => (),
            [one] => payload[field] = json!(one),
            _ => payload[field] = json!(refs),
        }
    }
    payload
}

fn image_form(job: &Prepared, field: &str) -> Result<multipart::Form> {
    let fields = job.fields();
    let mut form = multipart::Form::new();
    for (name, value) in fields.as_object().context("编辑请求参数无效。")? {
        let value = value
            .as_str()
            .map_or_else(|| value.to_string(), ToOwned::to_owned);
        form = form.text(name.clone(), value);
    }
    for image in &job.references {
        let part = multipart::Part::bytes(image.bytes.to_vec())
            .file_name(image.name.clone())
            .mime_str(image.mime)
            .map_err(|_| anyhow::anyhow!("参考图格式无效。"))?;
        form = form.part(field.to_owned(), part);
    }
    Ok(form)
}

#[derive(Clone, Deserialize, Serialize)]
pub struct RetryEvent {
    step: String,
    reason: String,
    wait_ms: u64,
}

pub struct Retries {
    limit: u8,
    pub events: Vec<RetryEvent>,
    pub policy: Policy,
    deadline: Instant,
}

impl Retries {
    pub fn new(limit: u8, policy: Policy) -> Self {
        Self {
            limit,
            events: Vec::new(),
            policy,
            deadline: Instant::now() + policy.task,
        }
    }

    fn request_timeout(&self) -> Option<Duration> {
        self.remaining()
            .map(|remaining| remaining.min(self.policy.request).min(self.policy.io))
    }

    pub fn remaining(&self) -> Option<Duration> {
        self.deadline
            .checked_duration_since(Instant::now())
            .filter(|duration| !duration.is_zero())
    }

    async fn wait(
        &mut self,
        step: &'static str,
        reason: &str,
        retry_after: Option<Duration>,
    ) -> bool {
        let count = self.events.len();
        if count >= usize::from(self.limit) {
            return false;
        }
        let base = 500u64 << count.min(5);
        let jitter = RandomState::new().hash_one(count) % (base / 2 + 1);
        let delay = retry_after.unwrap_or_else(|| Duration::from_millis(base + jitter));
        if delay >= self.deadline.saturating_duration_since(Instant::now()) {
            eprintln!("{step}：退避等待超过单任务剩余时间，本次执行结束。");
            return false;
        }
        self.events.push(RetryEvent {
            step: step.to_owned(),
            reason: reason.to_owned(),
            wait_ms: delay.as_millis() as u64,
        });
        eprintln!(
            "{step}：{reason}，等待 {} 毫秒后第 {} 次重试。",
            delay.as_millis(),
            count + 1
        );
        tokio::time::sleep(delay).await;
        true
    }
}

fn retry_after(response: &Response) -> Option<Duration> {
    let header = response.headers().get(RETRY_AFTER)?.to_str().ok()?;
    if let Ok(seconds) = header.parse() {
        return Some(Duration::from_secs(seconds));
    }
    let time = chrono::DateTime::parse_from_rfc2822(header).ok()?;
    Some(
        time.signed_duration_since(chrono::Utc::now())
            .to_std()
            .unwrap_or_default(),
    )
}

#[derive(Debug)]
pub struct Rejected(String);

impl std::fmt::Display for Rejected {
    fn fmt(&self, formatter: &mut std::fmt::Formatter<'_>) -> std::fmt::Result {
        formatter.write_str(&self.0)
    }
}

impl std::error::Error for Rejected {}

pub enum Generated {
    Bytes(Vec<u8>),
    Download(Url),
}

fn retryable_rejection(status: StatusCode, code: &str) -> bool {
    match status {
        StatusCode::TOO_MANY_REQUESTS => {
            let code = code.to_ascii_lowercase();
            !code.contains("quota")
                && !code.contains("billing")
                && !code.contains("balance")
                && !matches!(
                    code.as_str(),
                    "setlimitexceeded" | "accountoverdue" | "modelaccounttpdratelimitexceeded"
                )
        }
        StatusCode::INTERNAL_SERVER_ERROR => code == "ModelLoading",
        StatusCode::SERVICE_UNAVAILABLE => {
            matches!(code, "ServiceConnectionRefused" | "NoAvailableService")
        }
        _ => false,
    }
}

impl Connection<'_> {
    fn request(&self, job: &Prepared) -> Result<RequestBuilder> {
        let request = self
            .client
            .post(self.endpoint.clone())
            .bearer_auth(&self.key);
        Ok(match &job.spec.encoding {
            Encoding::Ark => request.json(&image_payload(job, Some("image"))),
            Encoding::Json { reference_field } => {
                request.json(&image_payload(job, reference_field.as_deref()))
            }
            Encoding::Multipart { image_field } => request.multipart(image_form(job, image_field)?),
        })
    }

    async fn acquire(&self, retries: &Retries) -> Result<Option<RequestPermit<'_>>> {
        match self.slots {
            Some(slots) => Ok(Some(slots.acquire(retries).await?)),
            None => Ok(None),
        }
    }

    pub async fn generate(
        &self,
        job: &Prepared,
        retries: &mut Retries,
        mut initial: Option<RequestPermit<'_>>,
    ) -> Result<Generated> {
        let provider = &job.spec.provider;
        let (response, permit, slots) = loop {
            let slots = match initial.take() {
                Some(permit) => Some(permit),
                None => self
                    .acquire(retries)
                    .await
                    .map_err(|error| Rejected(error.to_string()))?,
            };
            let timeout = retries
                .request_timeout()
                .ok_or_else(|| Rejected("已达单任务总超时，未提交新的生图请求。".into()))?;
            let request = self.request(job)?.timeout(timeout);
            let permit = self
                .circuits
                .enter(&self.endpoint, retries.policy)
                .ok_or_else(|| {
                    Rejected(format!(
                        "{provider} 当前处于熔断冷却或探测阶段，本项可稍后重跑。"
                    ))
                })?;
            let mut response = match request.send().await {
                Ok(response) => response,
                Err(error) if error.is_connect() => {
                    permit.finish(Health::Transient);
                    drop(slots);
                    if retries.wait("建立连接", "未能连接渠道", None).await {
                        continue;
                    }
                    return Err(Rejected(format!("{provider} 未能建立连接。")).into());
                }
                Err(error) => {
                    permit.finish(Health::Transient);
                    let reason = if error.is_timeout() {
                        "请求超时"
                    } else {
                        "传输失败"
                    };
                    bail!("{provider} {reason}，提交结果待核实。请检查本次请求回执。");
                }
            };
            let status = response.status();
            if status.is_success() {
                break (response, permit, slots);
            }
            let retry_delay = retry_after(&response);
            let mut bytes = Vec::new();
            let code = if read_body(&mut response, &mut bytes, 8192).await.is_ok() {
                serde_json::from_slice::<Value>(&bytes).ok()
            } else {
                None
            };
            let code = code
                .as_ref()
                .and_then(|body| body["error"]["code"].as_str())
                .unwrap_or_default();
            let reason = format!("{provider} 返回 HTTP {}。", status.as_u16());
            let retryable = retryable_rejection(status, code);
            let transient =
                retryable || status.is_server_error() || status == StatusCode::REQUEST_TIMEOUT;
            permit.finish(if transient {
                Health::Transient
            } else {
                Health::Rejected
            });
            drop(response);
            drop(slots);
            if retryable && retries.wait("提交生图", &reason, retry_delay).await {
                continue;
            }
            if retryable || matches!(status.as_u16(), 400..=405 | 413 | 415 | 422 | 429) {
                return Err(Rejected(reason).into());
            }
            bail!("{reason} 提交结果待核实，请检查本次请求回执。");
        };
        let result = response.json::<ImageResponse>().await;
        drop(slots);
        let result = match result {
            Ok(result) => {
                permit.finish(Health::Success);
                result
            }
            Err(error) => {
                permit.finish(Health::Transient);
                let reason = if error.is_timeout() {
                    "读取生图回执超时"
                } else {
                    "无法识别图片回执"
                };
                bail!("{provider} {reason}，提交结果待核实。");
            }
        };
        let [image] = result.data.as_slice() else {
            bail!("服务未返回恰好一张图片。")
        };
        match (&image.b64_json, &image.url) {
            (Some(encoded), None) => STANDARD
                .decode(encoded)
                .map(Generated::Bytes)
                .map_err(|_| anyhow::anyhow!("服务图片回执 Base64 无效。")),
            (None, Some(address)) => {
                let url = Url::parse(address).map_err(|_| anyhow::anyhow!("结果地址无效。"))?;
                validate_web_url(&url)?;
                Ok(Generated::Download(url))
            }
            _ => bail!("图片回执须包含一项 Base64 或结果地址。"),
        }
    }

    pub async fn download(
        &self,
        url: Url,
        retries: &mut Retries,
        mut initial: Option<RequestPermit<'_>>,
    ) -> Result<Vec<u8>> {
        validate_web_url(&url)?;
        let mut endpoint = url.clone();
        endpoint.set_query(None);
        endpoint.set_path("/");
        const LIMIT: usize = 64 * 1024 * 1024;
        loop {
            let slots = match initial.take() {
                Some(permit) => Some(permit),
                None => self.acquire(retries).await?,
            };
            let timeout = retries
                .request_timeout()
                .context("下载尚未完成，已达单任务总超时。")?;
            let permit = self
                .circuits
                .enter(&endpoint, retries.policy)
                .context("下载端点当前处于熔断冷却或探测阶段，可稍后继续下载。")?;
            let mut response = match self.client.get(url.clone()).timeout(timeout).send().await {
                Ok(response) => response,
                Err(error) => {
                    permit.finish(Health::Transient);
                    let reason = if error.is_timeout() {
                        "结果下载超时"
                    } else {
                        "结果下载连接或传输失败"
                    };
                    drop(slots);
                    if retries.wait("下载图片", reason, None).await {
                        continue;
                    }
                    bail!("{reason}。");
                }
            };
            let status = response.status();
            if !status.is_success() {
                let reason = format!("结果下载返回 HTTP {}。", status.as_u16());
                let temporary = matches!(status.as_u16(), 408 | 429 | 500 | 502..=504);
                permit.finish(if temporary {
                    Health::Transient
                } else {
                    Health::Rejected
                });
                let retry_delay = retry_after(&response);
                drop(response);
                drop(slots);
                if temporary && retries.wait("下载图片", &reason, retry_delay).await {
                    continue;
                }
                bail!("{reason}");
            }
            let mut bytes = Vec::new();
            if read_body(&mut response, &mut bytes, LIMIT).await.is_err() {
                permit.finish(Health::Transient);
                drop(response);
                drop(slots);
                if retries.wait("下载图片", "图片传输中断", None).await {
                    continue;
                }
                bail!("无法读取下载的图片。");
            }
            permit.finish(Health::Success);
            ensure!(bytes.len() <= LIMIT, "下载结果超过 64 MiB。");
            return Ok(bytes);
        }
    }
}

async fn read_body(
    response: &mut Response,
    bytes: &mut Vec<u8>,
    limit: usize,
) -> reqwest::Result<()> {
    while let Some(chunk) = response.chunk().await? {
        let copy = chunk.len().min(limit + 1 - bytes.len());
        bytes.extend_from_slice(&chunk[..copy]);
        if bytes.len() > limit {
            break;
        }
    }
    Ok(())
}

#[derive(Deserialize)]
struct ImageResponse {
    data: Vec<EncodedImage>,
}

#[derive(Deserialize)]
struct EncodedImage {
    b64_json: Option<String>,
    url: Option<String>,
}

#[cfg(test)]
mod tests {
    use std::io::{BufRead, BufReader, Write};
    use std::net::TcpListener;
    use std::thread;

    use super::*;

    fn local_response() -> Result<(std::net::SocketAddr, thread::JoinHandle<String>)> {
        let listener = TcpListener::bind("127.0.0.1:0")?;
        let address = listener.local_addr()?;
        let join = thread::spawn(move || {
            let (mut conn, _) = listener.accept().unwrap();
            conn.set_read_timeout(Some(Duration::from_secs(5))).unwrap();
            let mut headers = BufReader::new(&mut conn);
            let mut request = String::new();
            headers.read_line(&mut request).unwrap();
            loop {
                let mut line = String::new();
                if headers.read_line(&mut line).unwrap() == 0 || line == "\r\n" {
                    break;
                }
            }
            drop(headers);
            conn.write_all(b"HTTP/1.1 200 OK\r\nContent-Length: 2\r\nConnection: close\r\n\r\nOK")
                .unwrap();
            request
        });
        Ok((address, join))
    }

    #[test]
    fn network_defaults_and_explicit_proxy_route() -> Result<()> {
        let timeout = Duration::from_secs(5);
        let runtime = tokio::runtime::Builder::new_current_thread()
            .enable_all()
            .build()?;
        assert!(build_client(Network::Proxy, timeout, timeout, || None).is_err());
        let (origin, direct) = local_response()?;
        let client = build_client(Network::Direct, timeout, timeout, || {
            panic!("direct must not query proxy configuration")
        })?;
        assert_eq!(
            runtime.block_on(async {
                client
                    .get(format!("http://{origin}/direct"))
                    .timeout(timeout)
                    .send()
                    .await?
                    .text()
                    .await
            })?,
            "OK"
        );
        assert!(direct.join().unwrap().starts_with("GET /direct "));

        let (proxy, via_proxy) = local_response()?;
        let client = build_client(Network::Proxy, timeout, timeout, || {
            Some(format!("http://{proxy}"))
        })?;
        assert_eq!(
            runtime.block_on(async {
                client
                    .get("http://example.invalid/via-proxy")
                    .timeout(timeout)
                    .send()
                    .await?
                    .text()
                    .await
            })?,
            "OK"
        );
        assert!(
            via_proxy
                .join()
                .unwrap()
                .starts_with("GET http://example.invalid/via-proxy ")
        );
        Ok(())
    }

    #[test]
    fn windows_static_proxy_syntax_supports_http_and_socks() -> Result<()> {
        assert_eq!(
            proxy_from_windows_settings("http=127.0.0.1:8080;https=127.0.0.1:8081").as_deref(),
            Some("http://127.0.0.1:8081")
        );
        let socks = proxy_from_windows_settings("socks=127.0.0.1:1080").unwrap();
        assert_eq!(socks, "socks5h://127.0.0.1:1080");
        let timeout = Duration::from_secs(5);
        build_client(Network::Proxy, timeout, timeout, || Some(socks))?;
        Ok(())
    }

    #[test]
    fn credential_sources_preserve_declared_priority_and_isolation() -> Result<()> {
        use CredentialSource::{Process, ProcessThenWindowsUser, WindowsUserFirst};

        let process = || Some("test-process-value".into());
        let user = || Some("test-user-setting".into());
        let missing = || None;
        let invalid = || Some("invalid key".into());
        let name = "TEST_IMAGE_API_KEY";
        assert_eq!(
            credential(name, ProcessThenWindowsUser, process, user)?,
            "test-process-value"
        );
        assert_eq!(
            credential(name, ProcessThenWindowsUser, missing, user)?,
            "test-user-setting"
        );
        assert!(credential(name, Process, missing, user).is_err());
        assert!(credential(name, ProcessThenWindowsUser, invalid, user).is_err());
        assert_eq!(
            credential(name, WindowsUserFirst, process, user)?,
            "test-user-setting"
        );
        Ok(())
    }

    #[cfg(windows)]
    #[test]
    fn windows_registry_reads_fixture_settings_without_touching_user_configuration() -> Result<()> {
        use winreg::{RegKey, enums::HKEY_CURRENT_USER};
        let marker = tempfile::NamedTempFile::new()?;
        let name = marker.path().file_name().unwrap().to_string_lossy();
        let user = RegKey::predef(HKEY_CURRENT_USER);
        let path = format!(r"Software\xiaole-image-tests-{name}");
        let (fixture, _) = user.create_subkey(&path)?;
        let data = (|| -> Result<_> {
            fixture.set_value("ProxyEnable", &1u32)?;
            fixture.set_value("ProxyServer", &"socks=127.0.0.1:1080")?;
            fixture.set_value("ARK_API_KEY", &"test-ark-registry-value")?;
            fixture.set_value("KIMIARENA_API_KEY", &"test-kimi-registry-value")?;
            let ark = read_windows_user_key(&fixture, "ARK_API_KEY");
            let kimi = read_windows_user_key(&fixture, "KIMIARENA_API_KEY");
            Ok((read_windows_proxy(&fixture), ark, kimi))
        })();
        drop(fixture);
        user.delete_subkey_all(path)?;
        let (proxy, ark, kimi) = data?;
        assert_eq!(proxy.as_deref(), Some("socks5h://127.0.0.1:1080"));
        assert_eq!(ark.as_deref(), Some("test-ark-registry-value"));
        assert_eq!(kimi.as_deref(), Some("test-kimi-registry-value"));
        Ok(())
    }
}
