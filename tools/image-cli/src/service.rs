use std::env;
use std::fs;
use std::hash::{BuildHasher, RandomState};
use std::path::Path;
use std::sync::Arc;
use std::time::{Duration, Instant};
use std::{ffi::OsString, path::PathBuf, process::Stdio};

use anyhow::{Context, Result, anyhow, bail, ensure};
use async_openai::{
    Client as OpenAiClient, config::OpenAIConfig, error::OpenAIError,
    middleware::HttpRequestFactory, traits::AsyncTryFrom,
};
use base64::{Engine as _, engine::general_purpose::STANDARD};
use clap::ValueEnum;
use reqwest::{
    Client, ClientBuilder, Proxy, Response, StatusCode, Url,
    header::{HeaderMap, RETRY_AFTER},
    multipart, redirect, retry,
};
use serde::{Deserialize, Serialize};
use serde_json::{Value, json};
use tokio::sync::{Semaphore, SemaphorePermit};
use tokio::{
    io::{AsyncBufReadExt, AsyncWriteExt, BufReader},
    process::{ChildStdin, ChildStdout, Command as TokioCommand},
};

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
    codex_cli: Option<OsString>,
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
    if matches!(job.spec.encoding, Encoding::CodexServer) {
        let cli = env::var_os("XIAOLE_CODEX_CLI").unwrap_or_else(|| OsString::from("codex"));
        return Ok(Connection {
            client: Client::new(),
            endpoint: job.spec.endpoint.clone(),
            key: String::new(),
            codex_cli: Some(cli),
            circuits,
            slots,
        });
    }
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
        codex_cli: None,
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
    let file = xiaole_text::Text::read(path).context("无法读取本机 KimiArena 渠道配置。")?;
    let config: Channels = serde_json::from_str(&file.content)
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

// The compatible gateways accept provider-specific scalar fields and either multipart image key.
#[derive(Clone)]
struct EditForm {
    fields: Value,
    image_field: &'static str,
    images: Vec<(Arc<[u8]>, String, &'static str)>,
}

impl AsyncTryFrom<EditForm> for multipart::Form {
    type Error = OpenAIError;

    async fn try_from(edit: EditForm) -> Result<Self, Self::Error> {
        let fields = edit
            .fields
            .as_object()
            .ok_or_else(|| OpenAIError::InvalidArgument("编辑请求参数无效。".into()))?;
        let mut form = Self::new();
        for (name, value) in fields {
            let value = value
                .as_str()
                .map_or_else(|| value.to_string(), ToOwned::to_owned);
            form = form.text(name.clone(), value);
        }
        for (bytes, name, mime) in edit.images {
            let part = multipart::Part::bytes(bytes.to_vec())
                .file_name(name)
                .mime_str(mime)
                .map_err(|_| OpenAIError::InvalidArgument("参考图格式无效。".into()))?;
            form = form.part(edit.image_field, part);
        }
        Ok(form)
    }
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
    Codex {
        bytes: Vec<u8>,
        session: CodexSession,
    },
    Download(Url),
}

pub struct CodexSession {
    pub thread_id: String,
    pub session_id: String,
    pub archived: bool,
    pub deleted: bool,
    pub archive_error: Option<String>,
    pub delete_error: Option<String>,
    pub cleanup_pending: bool,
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

#[derive(Debug, Default)]
struct ApiErrorDetail {
    error_type: Option<String>,
    code: Option<String>,
    message: Option<String>,
    request_id: Option<String>,
    raw: Option<String>,
}

fn header_value(headers: &HeaderMap, name: &str) -> Option<String> {
    headers
        .get(name)
        .and_then(|value| value.to_str().ok())
        .map(str::to_owned)
}

fn json_text(value: Option<&Value>) -> Option<String> {
    value
        .and_then(Value::as_str)
        .map(str::trim)
        .filter(|value| !value.is_empty())
        .map(str::to_owned)
}

fn request_id_from_message(message: Option<&str>) -> Option<String> {
    let message = message?;
    let lower = message.to_ascii_lowercase();
    let start = lower.find("request id")?;
    let suffix = &message[start + "request id".len()..];
    let value = suffix
        .trim_start_matches(|character: char| {
            character.is_ascii_whitespace() || matches!(character, ':' | '=' | '{')
        })
        .split(|character: char| {
            character.is_ascii_whitespace() || matches!(character, '}' | ',' | ';')
        })
        .next()
        .unwrap_or_default()
        .trim_matches(['"', '\'']);
    (!value.is_empty()).then(|| value.to_owned())
}

fn redact_sensitive(mut text: String) -> String {
    for marker in [
        "authorization",
        "api_key",
        "api-key",
        "apikey",
        "access_token",
        "refresh_token",
        "api_secret",
        "secret",
        "token",
    ] {
        let mut search_from = 0;
        loop {
            let lower = text.to_ascii_lowercase();
            let Some(position) = lower[search_from.min(lower.len())..]
                .find(marker)
                .map(|offset| offset + search_from.min(lower.len()))
            else {
                break;
            };
            let after = position + marker.len();
            let Some(delimiter_offset) = text[after..]
                .find(|character| matches!(character, ':' | '='))
                .filter(|offset| *offset <= 48)
            else {
                text.replace_range(position..after, "[redacted-field]");
                search_from = position + "[redacted-field]".len();
                continue;
            };
            let delimiter = after + delimiter_offset;
            let mut value_start = delimiter + 1;
            while text[value_start..]
                .chars()
                .next()
                .is_some_and(|character| character.is_ascii_whitespace())
            {
                value_start += 1;
            }
            let quote = text[value_start..]
                .chars()
                .next()
                .filter(|character| matches!(character, '"' | '\''));
            if quote.is_some() {
                value_start += 1;
            }
            let value_end = if let Some(quote) = quote {
                text[value_start..]
                    .find(quote)
                    .map(|offset| value_start + offset)
                    .unwrap_or(text.len())
            } else {
                text[value_start..]
                    .find(|character: char| {
                        character.is_ascii_whitespace()
                            || matches!(character, ',' | '}' | '&' | ';')
                    })
                    .map(|offset| value_start + offset)
                    .unwrap_or(text.len())
            };
            if value_end == value_start {
                search_from = after;
                continue;
            }
            text.replace_range(value_start..value_end, "[REDACTED]");
            search_from = value_start + "[REDACTED]".len();
        }
    }
    loop {
        let lower = text.to_ascii_lowercase();
        let Some(position) = lower.find("bearer ") else {
            break;
        };
        let start = position + "bearer ".len();
        let end = text[start..]
            .find(|character: char| {
                character.is_ascii_whitespace() || matches!(character, '"' | '\'' | ',' | '}')
            })
            .map(|offset| start + offset)
            .unwrap_or(text.len());
        if end == start {
            break;
        }
        text.replace_range(start..end, "[REDACTED]");
    }
    text
}

fn parse_api_error(headers: &HeaderMap, body: &[u8]) -> ApiErrorDetail {
    let decoded = decode_response_text(headers, body);
    let parsed = decoded
        .as_ref()
        .ok()
        .and_then(|text| serde_json::from_str::<Value>(text).ok());
    let error = parsed
        .as_ref()
        .and_then(|value| value.get("error"))
        .or(parsed.as_ref());
    let error_type = error.and_then(|value| json_text(value.get("type")));
    let code = error.and_then(|value| json_text(value.get("code")));
    let message = error.and_then(|value| json_text(value.get("message")));
    let payload_id = parsed.as_ref().and_then(|value| {
        ["request_id", "requestId", "requestID"]
            .iter()
            .find_map(|name| json_text(value.get(name)))
    });
    let request_id = payload_id
        .or_else(|| header_value(headers, "x-tt-logid"))
        .or_else(|| header_value(headers, "x-request-id"))
        .or_else(|| header_value(headers, "request-id"))
        .or_else(|| request_id_from_message(message.as_deref()));
    let raw = if parsed.is_none() || code.is_none() || message.is_none() {
        let text = match decoded {
            Ok(mut text) => {
                if text.len() > 8192 {
                    text.truncate(text.floor_char_boundary(8192));
                    text.push_str(" [response truncated at 8192 bytes]");
                }
                text
            }
            Err(error) => format!("无法解码响应正文：{error}"),
        };
        Some(redact_sensitive(text))
    } else {
        None
    };
    ApiErrorDetail {
        error_type: error_type.map(redact_sensitive),
        code: code.map(redact_sensitive),
        message: message.map(redact_sensitive),
        request_id: request_id.map(redact_sensitive),
        raw,
    }
}

fn decode_response_text(headers: &HeaderMap, body: &[u8]) -> Result<String> {
    let content_type = header_value(headers, "content-type").unwrap_or_default();
    let encoding = content_type
        .split(';')
        .skip(1)
        .filter_map(|parameter| parameter.split_once('='))
        .find(|(name, _)| name.trim().eq_ignore_ascii_case("charset"))
        .map(|(_, value)| value.trim().trim_matches('"').parse())
        .transpose()
        .context("HTTP Content-Type 声明了无法识别的字符集")?;
    Ok(xiaole_text::Text::decode(body, encoding)?.content)
}

fn format_api_error(provider: &str, status: StatusCode, detail: &ApiErrorDetail) -> String {
    let mut message = format!(
        "{provider} HTTP {}；error.type={}；error.code={}；error.message={}；request ID={}",
        status.as_u16(),
        detail.error_type.as_deref().unwrap_or("未解析"),
        detail.code.as_deref().unwrap_or("未解析"),
        detail.message.as_deref().unwrap_or("未解析"),
        detail.request_id.as_deref().unwrap_or("未提供")
    );
    if let Some(raw) = &detail.raw {
        message.push_str("；raw response=");
        message.push_str(raw);
    }
    message
}

fn ark_retryable(status: StatusCode, code: Option<&str>) -> bool {
    match code {
        Some(
            "RateLimitExceeded.EndpointRPMExceeded"
            | "RateLimitExceeded.EndpointTPMExceeded"
            | "ModelAccountRpmRateLimitExceeded"
            | "ModelAccountTpmRateLimitExceeded"
            | "ModelLoadingError"
            | "ServerOverloaded",
        ) => status == StatusCode::TOO_MANY_REQUESTS,
        Some("InternalServiceError") => status == StatusCode::INTERNAL_SERVER_ERROR,
        _ => false,
    }
}

async fn run_codex_image(
    command: &OsString,
    job: &Prepared,
    attempt_path: &Path,
    timeout: Duration,
) -> Result<(Vec<u8>, CodexSession)> {
    let mut child = TokioCommand::new(command)
        .arg("app-server")
        .arg("--stdio")
        .stdin(Stdio::piped())
        .stdout(Stdio::piped())
        .stderr(Stdio::null())
        .kill_on_drop(true)
        .spawn()
        .context("无法启动 Codex 官方 app-server。请检查 codex 命令或 XIAOLE_CODEX_CLI。")?;
    let stdin = child.stdin.take().context("Codex Server stdin 不可用。")?;
    let stdout = child
        .stdout
        .take()
        .context("Codex Server stdout 不可用。")?;
    let result = run_codex_session(stdin, stdout, job, attempt_path, timeout).await;
    let _ = child.kill().await;
    result
}

#[derive(Serialize, Deserialize)]
struct CodexSessionState {
    owner: String,
    thread_id: String,
    session_id: String,
    stage_path: PathBuf,
    status: String,
    run_error: Option<String>,
    archive_error: Option<String>,
    delete_error: Option<String>,
}

fn write_codex_session_state(
    attempt_path: &Path,
    thread_id: &str,
    session_id: &str,
    stage_path: &Path,
    status: &str,
    run_error: Option<&str>,
    archive_error: Option<&str>,
    delete_error: Option<&str>,
) -> Result<()> {
    let state = CodexSessionState {
        owner: "xiaole-image".into(),
        thread_id: thread_id.into(),
        session_id: session_id.into(),
        stage_path: stage_path.to_path_buf(),
        status: status.into(),
        run_error: run_error.map(str::to_owned),
        archive_error: archive_error.map(str::to_owned),
        delete_error: delete_error.map(str::to_owned),
    };
    write_session_state_record(attempt_path, &state).context("写入本次 Codex 会话状态失败。")
}

pub async fn recover_codex_session(
    command: &OsString,
    attempt_path: &Path,
    expected_key: &str,
) -> Result<bool> {
    let Some(original) = xiaole_text::Text::read_record(attempt_path)? else {
        return Ok(false);
    };
    let content = &original.content;
    if content.lines().next() != Some(expected_key) {
        return Ok(false);
    }
    let Some(line) = content.lines().nth(1) else {
        return Ok(false);
    };
    let Ok(mut state) = serde_json::from_str::<CodexSessionState>(line) else {
        return Ok(false);
    };
    if state.owner != "xiaole-image" {
        return Ok(false);
    }
    if matches!(
        state.status.as_str(),
        "archived_on_startup" | "deleted_on_startup"
    ) {
        if state.stage_path.exists() {
            fs::remove_file(&state.stage_path).context("无法清理已解决会话的暂存 PNG。")?;
        }
        fs::remove_file(attempt_path).context("无法释放已解决会话的输出占用记录。")?;
        return Ok(true);
    }
    if !matches!(state.status.as_str(), "running" | "cleanup_pending") {
        return Ok(false);
    }
    let archived = if state.status == "running" {
        archive_owned_thread(command, &state.thread_id).await
    } else {
        Err(anyhow!("上次归档失败，按策略转为删除。"))
    };
    let (finished_status, cleanup_result) = match archived {
        Ok(()) => ("archived_on_startup", Ok(())),
        Err(archive_error) => match delete_owned_thread(command, &state.thread_id).await {
            Ok(()) => ("deleted_on_startup", Ok(())),
            Err(delete_error) => {
                state.archive_error = Some(format!("{archive_error:#}"));
                ("cleanup_pending", Err(delete_error))
            }
        },
    };
    match cleanup_result {
        Ok(()) => {
            state.status = finished_status.into();
            state.delete_error = None;
            write_session_state_record(attempt_path, &state)?;
            if state.stage_path.exists() {
                fs::remove_file(&state.stage_path)
                    .context("已删除残留会话，但无法清理其暂存图像。")?;
            }
            fs::remove_file(attempt_path)
                .context("已删除残留会话，但无法释放本次输出占用记录。")?;
            Ok(true)
        }
        Err(error) => {
            state.delete_error = Some(format!("{error:#}"));
            write_session_state_record(attempt_path, &state)?;
            eprintln!(
                "无法清理本工具上次创建的 Codex 会话 {}：{error:#}",
                state.thread_id
            );
            Ok(false)
        }
    }
}

fn write_session_state_record(path: &Path, state: &CodexSessionState) -> Result<()> {
    let original = xiaole_text::Text::read_record(path)?.context("找不到本次输出占用记录。")?;
    let reservation = original
        .content
        .lines()
        .next()
        .context("本次输出占用记录为空。")?;
    let mut updated = format!("{reservation}\n");
    updated.push_str(&serde_json::to_string(state)?);
    updated.push('\n');
    fs::write(path, original.encode(&updated)?)?;
    Ok(())
}

async fn delete_owned_thread(command: &OsString, thread_id: &str) -> Result<()> {
    owned_thread_rpc(command, thread_id, "thread/delete").await
}

async fn archive_owned_thread(command: &OsString, thread_id: &str) -> Result<()> {
    owned_thread_rpc(command, thread_id, "thread/archive").await
}

async fn owned_thread_rpc(command: &OsString, thread_id: &str, method: &str) -> Result<()> {
    let mut child = TokioCommand::new(command)
        .arg("app-server")
        .arg("--stdio")
        .stdin(Stdio::piped())
        .stdout(Stdio::piped())
        .stderr(Stdio::null())
        .kill_on_drop(true)
        .spawn()
        .context("无法启动 Codex app-server 进行残留清理。")?;
    let mut stdin = child.stdin.take().context("清理进程 stdin 不可用。")?;
    let stdout = child.stdout.take().context("清理进程 stdout 不可用。")?;
    let result = tokio::time::timeout(Duration::from_secs(180), async {
        let mut lines = BufReader::new(stdout).lines();
        let mut notifications = Vec::new();
        rpc_call(&mut stdin, &mut lines, &mut notifications, 1, "initialize", json!({
            "clientInfo": {"name":"xiaole-image", "title":"小乐 Rust 生图工具清理", "version":env!("CARGO_PKG_VERSION")}, "capabilities":{}
        })).await?;
        send_notification(&mut stdin, "initialized", json!({})).await?;
        rpc_call(&mut stdin, &mut lines, &mut notifications, 2, method, json!({"threadId":thread_id})).await?;
        Ok::<(), anyhow::Error>(())
    })
    .await
    .context("Codex app-server 会话清理请求超时。")
    .and_then(|result| result);
    let _ = child.kill().await;
    result
}

async fn run_codex_session(
    mut stdin: ChildStdin,
    stdout: ChildStdout,
    job: &Prepared,
    attempt_path: &Path,
    timeout: Duration,
) -> Result<(Vec<u8>, CodexSession)> {
    let mut lines = BufReader::new(stdout).lines();
    let mut notifications = Vec::new();
    let initialized = rpc_call(
        &mut stdin,
        &mut lines,
        &mut notifications,
        1,
        "initialize",
        json!({
            "clientInfo": {
                "name": "xiaole-image",
                "title": "小乐 Rust 生图工具",
                "version": env!("CARGO_PKG_VERSION")
            },
            "capabilities": {}
        }),
    )
    .await?;
    ensure!(
        initialized.is_object(),
        "Codex Server initialize 回执格式无效。"
    );
    send_notification(&mut stdin, "initialized", json!({})).await?;

    let account = rpc_call(
        &mut stdin,
        &mut lines,
        &mut notifications,
        2,
        "account/read",
        json!({}),
    )
    .await?;
    let account_type = account["account"]["type"].as_str().unwrap_or_default();
    ensure!(
        account_type == "chatgpt",
        "Codex Server 未使用 ChatGPT 登录状态。请先在本机官方 Codex 客户端登录。"
    );

    let cwd = std::env::current_dir().context("无法读取当前工作目录。")?;
    let started = rpc_call(
        &mut stdin,
        &mut lines,
        &mut notifications,
        3,
        "thread/start",
        json!({
            "ephemeral": false,
            "cwd": cwd,
            "approvalPolicy": "never",
            "sandbox": "read-only"
        }),
    )
    .await?;
    let thread_id = started["thread"]["id"]
        .as_str()
        .context("Codex Server 未返回会话 ID。")?
        .to_owned();
    let session_id = started["thread"]["sessionId"]
        .as_str()
        .unwrap_or(&thread_id)
        .to_owned();
    let stage_path = attempt_path.with_extension("codex-stage.png");
    if let Err(marker_error) = write_codex_session_state(
        attempt_path,
        &thread_id,
        &session_id,
        &stage_path,
        "running",
        None,
        None,
        None,
    ) {
        let archived = rpc_call(
            &mut stdin,
            &mut lines,
            &mut notifications,
            5,
            "thread/archive",
            json!({"threadId":thread_id}),
        )
        .await;
        if archived.is_ok() {
            return Err(marker_error).context("无法登记本次 Codex 会话；已归档该独立会话。");
        }
        let cleanup = rpc_call(
            &mut stdin,
            &mut lines,
            &mut notifications,
            6,
            "thread/delete",
            json!({"threadId":thread_id}),
        )
        .await;
        return match cleanup {
            Ok(_) => {
                Err(marker_error).context("无法登记本次 Codex 会话；归档失败后已删除该独立会话。")
            }
            Err(cleanup_error) => Err(marker_error).context(format!(
                "无法登记本次 Codex 会话；归档和删除均失败：{cleanup_error:#}。"
            )),
        };
    }

    let mut turn_result: Result<Vec<u8>> = match tokio::time::timeout(timeout, async {
    let mut text = String::from(
        "Use the built-in image generation tool to create exactly one PNG image. Return the generated image through the imageGeneration result; do not only describe it. Apply this request:\n\n",
    );
    text.push_str(&job.prompt);
    let mut input = vec![json!({"type": "text", "text": text})];
    for reference in &job.references {
        ensure!(
            reference.local_path.is_file(),
            "Codex Server 参考图不存在：{}",
            reference.name
        );
        input.push(json!({"type": "localImage", "path": reference.local_path}));
    }
    let turn = rpc_call(
        &mut stdin,
        &mut lines,
        &mut notifications,
        4,
        "turn/start",
        json!({
            "threadId": thread_id,
            "cwd": cwd,
            "input": input,
            "approvalPolicy": "never",
            "sandboxPolicy": {"type": "readOnly", "networkAccess": false}
        }),
    )
    .await?;
    ensure!(
        turn["turn"]["id"].is_string(),
        "Codex Server 未返回 turn ID。"
    );

    let mut images = notifications
        .iter()
        .filter(|message| message["method"] == "item/completed")
        .filter_map(|message| {
            message["params"]["item"]
                .as_object()
                .map(|_| &message["params"]["item"])
        })
        .filter(|item| item["type"] == "imageGeneration")
        .cloned()
        .collect::<Vec<_>>();
    let mut turn_finished = notifications.iter().any(|message| {
        message["method"] == "turn/completed" && message["params"]["turn"]["status"] == "completed"
    });
    if notifications.iter().any(|message| {
        message["method"] == "turn/completed" && message["params"]["turn"]["status"] != "completed"
    }) {
        bail!(
            "Codex Server turn 未完成（状态：{}）。",
            notifications
                .iter()
                .find(|message| message["method"] == "turn/completed")
                .and_then(|message| message["params"]["turn"]["status"].as_str())
                .unwrap_or("unknown")
        );
    }
    if turn_finished {
        ensure!(
            images.len() == 1,
            "Codex Server 应返回且仅返回一张图像，实际为 {} 张。",
            images.len()
        );
        return image_bytes(&images[0]);
    }
    while let Some(line) = lines
        .next_line()
        .await
        .context("读取 Codex Server 通知失败。")?
    {
        let message: Value = serde_json::from_str(&line).context("Codex Server JSON 通知无效。")?;
        if message["method"] == "item/completed" {
            let item = message["params"]["item"]
                .as_object()
                .map(|_| &message["params"]["item"])
                .unwrap_or(&message["params"]);
            if item["type"] == "imageGeneration" {
                images.push(item.clone());
            }
        } else if message["method"] == "turn/completed" {
            let status = message["params"]["turn"]["status"]
                .as_str()
                .unwrap_or_default();
            ensure!(
                status == "completed",
                "Codex Server turn 未完成（状态：{status}）。"
            );
            turn_finished = true;
            break;
        }
    }
    ensure!(turn_finished, "Codex Server 在 turn/completed 前关闭连接。");
    ensure!(
        images.len() == 1,
        "Codex Server 应返回且仅返回一张图像，实际为 {} 张。",
        images.len()
    );
    image_bytes(&images[0])
    }).await {
        Ok(result) => result,
        Err(_) => Err(anyhow!("Codex Server 生图 turn 超时。")),
    };

    if let Ok(bytes) = &turn_result {
        if let Err(error) = fs::write(&stage_path, bytes) {
            turn_result = Err(error).context("无法在会话归档前保存已生成 PNG。");
        }
    }
    let archived = rpc_call(
        &mut stdin,
        &mut lines,
        &mut notifications,
        5,
        "thread/archive",
        json!({"threadId": thread_id}),
    )
    .await;
    let archive_error = archived.err().map(|error| format!("{error:#}"));
    let (deleted, delete_error) = if archive_error.is_some() {
        match rpc_call(
            &mut stdin,
            &mut lines,
            &mut notifications,
            6,
            "thread/delete",
            json!({"threadId": thread_id}),
        )
        .await
        {
            Ok(_) => (true, None),
            Err(error) => (false, Some(format!("{error:#}"))),
        }
    } else {
        (false, None)
    };
    let state = if archive_error.is_none() {
        "archived"
    } else if deleted {
        "deleted"
    } else {
        "cleanup_pending"
    };
    let run_error = turn_result.as_ref().err().map(|error| format!("{error:#}"));
    write_codex_session_state(
        attempt_path,
        &thread_id,
        &session_id,
        &stage_path,
        state,
        run_error.as_deref().or(archive_error.as_deref()),
        archive_error.as_deref(),
        delete_error.as_deref(),
    )
    .with_context(|| {
        format!(
            "无法记录 Codex 会话清理结果（归档错误：{:?}；删除错误：{:?}）。",
            archive_error, delete_error
        )
    })?;
    if let Err(error) = turn_result {
        return Err(anyhow!(
            "Codex 生图失败：{error:#}; archive={:?}; delete={:?}",
            archive_error,
            delete_error
        ));
    }
    let bytes = turn_result?;
    let cleanup_pending = archive_error.is_some() && !deleted;
    Ok((
        bytes,
        CodexSession {
            thread_id,
            session_id,
            archived: archive_error.is_none(),
            deleted,
            archive_error,
            delete_error,
            cleanup_pending,
        },
    ))
}

async fn send_notification(stdin: &mut ChildStdin, method: &str, params: Value) -> Result<()> {
    let mut payload = serde_json::to_vec(&json!({"method": method, "params": params}))?;
    payload.push(b'\n');
    stdin
        .write_all(&payload)
        .await
        .context("写入 Codex Server 通知失败。")?;
    stdin.flush().await.context("刷新 Codex Server 通知失败。")
}

async fn rpc_call(
    stdin: &mut ChildStdin,
    lines: &mut tokio::io::Lines<BufReader<ChildStdout>>,
    notifications: &mut Vec<Value>,
    id: u64,
    method: &str,
    params: Value,
) -> Result<Value> {
    let mut payload = serde_json::to_vec(&json!({"id": id, "method": method, "params": params}))?;
    payload.push(b'\n');
    stdin
        .write_all(&payload)
        .await
        .context("写入 Codex Server 请求失败。")?;
    stdin
        .flush()
        .await
        .context("刷新 Codex Server 请求失败。")?;
    while let Some(line) = tokio::time::timeout(Duration::from_secs(180), lines.next_line())
        .await
        .context("Codex Server JSON-RPC 请求超时。")?
        .context("读取 Codex Server 回执失败。")?
    {
        let message: Value = serde_json::from_str(&line).context("Codex Server JSON 回执无效。")?;
        if message.get("id").and_then(Value::as_u64) == Some(id) {
            if let Some(error) = message.get("error") {
                bail!(
                    "Codex Server {method} 失败：{}",
                    error["message"].as_str().unwrap_or("协议错误")
                );
            }
            return message
                .get("result")
                .cloned()
                .context("Codex Server 缺少 JSON-RPC result。");
        }
        if message.get("method").is_some() {
            notifications.push(message);
        }
    }
    bail!("Codex Server 在 {method} 回执前关闭连接。")
}

fn image_bytes(item: &Value) -> Result<Vec<u8>> {
    let status = item["status"].as_str().unwrap_or_default();
    ensure!(
        status == "completed",
        "Codex Server imageGeneration 未完成（状态：{status}）。"
    );
    let saved_path = item["savedPath"].as_str().filter(|path| !path.is_empty());
    if let Some(path) = saved_path {
        if let Ok(bytes) = fs::read(PathBuf::from(path)) {
            if bytes.starts_with(b"\x89PNG\r\n\x1a\n") {
                return Ok(bytes);
            }
        }
    }
    let inline = item["result"].as_str().filter(|value| !value.is_empty());
    if let Some(inline) = inline {
        let payload = inline
            .strip_prefix("data:image/png;base64,")
            .unwrap_or(inline);
        let bytes = STANDARD
            .decode(payload)
            .context("Codex Server inline imageGeneration result 不是有效 Base64 PNG。")?;
        ensure!(
            bytes.starts_with(b"\x89PNG\r\n\x1a\n"),
            "Codex Server inline result 不是 PNG。"
        );
        return Ok(bytes);
    }
    if item.get("fileId").is_some() {
        bail!("Codex Server 只返回 fileId，当前协议无法读取其图像字节。")
    }
    bail!("Codex Server imageGeneration 没有可读取的 savedPath 或 inline result。")
}

#[derive(Debug)]
struct ImageApiRejection {
    status: StatusCode,
    detail: ApiErrorDetail,
    retry_delay: Option<Duration>,
}

impl std::fmt::Display for ImageApiRejection {
    fn fmt(&self, formatter: &mut std::fmt::Formatter<'_>) -> std::fmt::Result {
        write!(formatter, "图片渠道返回 HTTP {}", self.status)
    }
}

impl std::error::Error for ImageApiRejection {}

async fn check_image_response(mut response: Response) -> Result<Response, OpenAIError> {
    let status = response.status();
    if status.is_success() {
        return Ok(response);
    }
    let retry_delay = retry_after(&response);
    let mut bytes = Vec::new();
    let _ = read_body(&mut response, &mut bytes, 8192).await;
    let detail = parse_api_error(response.headers(), &bytes);
    Err(OpenAIError::Boxed(Box::new(ImageApiRejection {
        status,
        detail,
        retry_delay,
    })))
}

impl Connection<'_> {
    async fn submit(
        &self,
        job: &Prepared,
        timeout: Duration,
    ) -> Result<ImageResponse, OpenAIError> {
        if matches!(job.spec.encoding, Encoding::Ark) {
            // Ark uses its own route, inline reference JSON and provider-specific options.
            let response = self
                .client
                .post(self.endpoint.clone())
                .bearer_auth(&self.key)
                .json(&image_payload(job, Some("image")))
                .timeout(timeout)
                .send()
                .await?;
            return check_image_response(response)
                .await?
                .json()
                .await
                .map_err(Into::into);
        }
        let (base, _) = self
            .endpoint
            .as_str()
            .rsplit_once("/images/")
            .ok_or_else(|| OpenAIError::InvalidArgument("兼容渠道缺少图片接口路径。".into()))?;
        let config = OpenAIConfig::new()
            .with_api_base(base)
            .with_api_key(&self.key)
            .with_org_id("")
            .with_project_id("");
        let http = self.client.clone();
        // Existing project policy owns retries and the submission deadline.
        let service = tower::service_fn(move |factory: HttpRequestFactory| {
            let http = http.clone();
            async move {
                let mut request = factory.build().await?;
                *request.timeout_mut() = Some(timeout);
                check_image_response(http.execute(request).await?).await
            }
        });
        let client = OpenAiClient::build(self.client.clone(), config).with_http_service(service);
        let images = client.images();
        match &job.spec.encoding {
            Encoding::Json { reference_field } => {
                images
                    .generate_byot(image_payload(job, reference_field.as_deref()))
                    .await
            }
            Encoding::Multipart { image_field } => {
                let images_to_upload = job
                    .references
                    .iter()
                    .map(|image| (image.bytes.clone(), image.name.clone(), image.mime))
                    .collect();
                images
                    .edit_byot(EditForm {
                        fields: job.fields(),
                        image_field,
                        images: images_to_upload,
                    })
                    .await
            }
            _ => Err(OpenAIError::InvalidArgument(
                "所选渠道不使用兼容图片接口。".into(),
            )),
        }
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
        attempt_path: &Path,
        retries: &mut Retries,
        mut initial: Option<RequestPermit<'_>>,
    ) -> Result<Generated> {
        if matches!(job.spec.encoding, Encoding::CodexServer) {
            let timeout = retries
                .request_timeout()
                .ok_or_else(|| Rejected("已达单任务总超时，未启动 Codex Server。".into()))?;
            let command = self
                .codex_cli
                .as_ref()
                .context("Codex Server 命令未初始化。")?;
            let (bytes, session) = run_codex_image(command, job, attempt_path, timeout).await?;
            return Ok(Generated::Codex { bytes, session });
        }
        let provider = &job.spec.provider;
        let result = loop {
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
            let permit = self
                .circuits
                .enter(&self.endpoint, retries.policy)
                .ok_or_else(|| {
                    Rejected(format!(
                        "{provider} 当前处于熔断冷却或探测阶段，本项可稍后重跑。"
                    ))
                })?;
            let rejection = match self.submit(job, timeout).await {
                Ok(result) => {
                    permit.finish(Health::Success);
                    break result;
                }
                Err(OpenAIError::Reqwest(error)) if error.is_connect() => {
                    permit.finish(Health::Transient);
                    drop(slots);
                    if retries.wait("建立连接", "未能连接渠道", None).await {
                        continue;
                    }
                    return Err(Rejected(format!("{provider} 未能建立连接。")).into());
                }
                Err(OpenAIError::InvalidArgument(message)) => {
                    permit.finish(Health::Rejected);
                    return Err(Rejected(message).into());
                }
                Err(OpenAIError::Boxed(error)) if error.is::<ImageApiRejection>() => *error
                    .downcast::<ImageApiRejection>()
                    .expect("checked image API rejection"),
                Err(error) => {
                    permit.finish(Health::Transient);
                    let reason = match error {
                        OpenAIError::Reqwest(error) if error.is_timeout() => "请求或读取回执超时",
                        OpenAIError::Reqwest(error) if !error.is_decode() => "传输失败",
                        _ => "无法识别图片回执",
                    };
                    bail!("{provider} {reason}，提交结果待核实。请检查本次请求回执。");
                }
            };
            let ImageApiRejection {
                status,
                detail,
                retry_delay,
            } = rejection;
            let reason = format_api_error(provider, status, &detail);
            let retryable = if provider == "ark" {
                ark_retryable(status, detail.code.as_deref())
            } else {
                retryable_rejection(status, detail.code.as_deref().unwrap_or_default())
            };
            let transient = if provider == "ark" {
                retryable
            } else {
                retryable || status.is_server_error() || status == StatusCode::REQUEST_TIMEOUT
            };
            permit.finish(if transient {
                Health::Transient
            } else {
                Health::Rejected
            });
            drop(slots);
            if retryable && retries.wait("提交生图", &reason, retry_delay).await {
                continue;
            }
            if retryable
                || matches!(status.as_u16(), 400..=405 | 413 | 415 | 422 | 429)
                || provider == "ark"
            {
                return Err(Rejected(reason).into());
            }
            bail!("{reason} 提交结果待核实，请检查本次请求回执。");
        };
        if let Some(requested_complexity) = job.spec.fields["complexity"].as_str() {
            if result.complexity.as_deref() == Some(requested_complexity)
                && result.model.as_deref() == Some(job.spec.model.as_str())
            {
                eprintln!("{provider} 回执确认所选模型及构图复杂度 {requested_complexity}。");
            } else {
                eprintln!(
                    "{provider} 回执未确认所选模型及构图复杂度，无法核实构图复杂度参数是否生效。"
                );
            }
        }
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
    model: Option<String>,
    complexity: Option<String>,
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
    fn ark_retry_policy_uses_known_business_codes_only() {
        assert!(ark_retryable(
            StatusCode::TOO_MANY_REQUESTS,
            Some("RateLimitExceeded.EndpointRPMExceeded")
        ));
        assert!(ark_retryable(
            StatusCode::TOO_MANY_REQUESTS,
            Some("ModelLoadingError")
        ));
        assert!(ark_retryable(
            StatusCode::TOO_MANY_REQUESTS,
            Some("ServerOverloaded")
        ));
        assert!(ark_retryable(
            StatusCode::INTERNAL_SERVER_ERROR,
            Some("InternalServiceError")
        ));
        for code in [
            "MissingParameter",
            "InvalidParameter",
            "AuthenticationError",
            "AccountOverdueError",
            "AccessDenied",
            "QuotaExceeded",
            "UnrecognizedCode",
        ] {
            assert!(!ark_retryable(StatusCode::TOO_MANY_REQUESTS, Some(code)));
            assert!(!ark_retryable(
                StatusCode::INTERNAL_SERVER_ERROR,
                Some(code)
            ));
        }
        assert!(!ark_retryable(StatusCode::TOO_MANY_REQUESTS, None));
        assert!(!ark_retryable(
            StatusCode::BAD_REQUEST,
            Some("ServerOverloaded")
        ));
    }

    #[test]
    fn ark_error_details_include_fields_and_extract_request_id() -> Result<()> {
        let mut headers = HeaderMap::new();
        headers.insert("x-tt-logid", "header-request-42".parse()?);
        let body =
            br#"{"error":{"type":"BadRequest","code":"InvalidParameter","message":"bad input"}}"#;
        let detail = parse_api_error(&headers, body);
        assert_eq!(detail.error_type.as_deref(), Some("BadRequest"));
        assert_eq!(detail.code.as_deref(), Some("InvalidParameter"));
        assert_eq!(detail.message.as_deref(), Some("bad input"));
        assert_eq!(detail.request_id.as_deref(), Some("header-request-42"));
        assert!(detail.raw.is_none());
        let display = format_api_error("ark", StatusCode::BAD_REQUEST, &detail);
        for field in [
            "HTTP 400",
            "error.type=BadRequest",
            "error.code=InvalidParameter",
            "error.message=bad input",
            "request ID=header-request-42",
        ] {
            assert!(display.contains(field));
        }
        Ok(())
    }

    #[test]
    fn unparseable_error_body_is_preserved_and_credentials_redacted() -> Result<()> {
        let headers = HeaderMap::new();
        let body = br#"upstream payload: {"api_key":"secret-value","authorization":"Bearer swordfish", broken"#;
        let detail = parse_api_error(&headers, body);
        let raw = detail
            .raw
            .as_deref()
            .context("raw response should be preserved")?;
        assert!(raw.contains("api_key"));
        assert!(raw.contains("authorization"));
        assert!(!raw.contains("secret-value"));
        assert!(!raw.contains("swordfish"));
        assert!(
            format_api_error("ark", StatusCode::BAD_REQUEST, &detail).contains("raw response=")
        );
        Ok(())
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
