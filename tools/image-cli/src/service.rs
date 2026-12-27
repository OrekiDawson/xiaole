use std::env;
use std::fs;
use std::io::Read;
use std::path::Path;
use std::time::Duration;

use anyhow::{Context, Result, bail, ensure};
use base64::{Engine as _, engine::general_purpose::STANDARD};
use clap::ValueEnum;
use reqwest::blocking::{Client, ClientBuilder, RequestBuilder, multipart};
use reqwest::{Proxy, Url, redirect, retry};
use serde::Deserialize;
use serde_json::{Value, json};

use crate::artwork::Prepared;
use crate::provider::{CredentialSource, Encoding, validate_web_url};

#[derive(Clone, Copy, PartialEq, Eq, Debug, ValueEnum, Deserialize)]
#[serde(rename_all = "kebab-case")]
pub enum Network {
    Direct,
    Proxy,
}

pub struct Connection {
    client: Client,
    endpoint: Url,
    key: String,
}

pub fn connect(job: &Prepared, network: Option<Network>) -> Result<Connection> {
    let ark = matches!(job.spec.encoding, Encoding::Ark);
    let name = job.spec.key_env.as_str();
    let key = credential(
        name,
        job.spec.credential_source,
        || env::var(name).ok(),
        || windows_user_key(name),
    )?;
    let timeout = if ark { 120 } else { 175 };
    let client = build_client(
        network.unwrap_or(job.spec.network),
        timeout,
        configured_proxy,
    )?;
    Ok(Connection {
        client,
        endpoint: job.spec.endpoint.clone(),
        key,
    })
}

fn build_client(
    network: Network,
    timeout: u64,
    proxy_address: impl FnOnce() -> Option<String>,
) -> Result<Client> {
    let mut builder: ClientBuilder = Client::builder()
        .no_proxy()
        .redirect(redirect::Policy::none())
        .retry(retry::never())
        .timeout(Duration::from_secs(timeout));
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

#[derive(Debug)]
pub struct RateLimited(String);

impl std::fmt::Display for RateLimited {
    fn fmt(&self, formatter: &mut std::fmt::Formatter<'_>) -> std::fmt::Result {
        write!(formatter, "{} 返回 HTTP 429。", self.0)
    }
}

impl std::error::Error for RateLimited {}

impl Connection {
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

    pub fn generate(&self, job: &Prepared) -> Result<Vec<u8>> {
        let response = self.request(job)?.send().map_err(|error| {
            let reason = if error.is_timeout() {
                "请求超时"
            } else {
                "连接或传输失败"
            };
            anyhow::anyhow!("{} {reason}。请检查本次请求回执。", job.spec.provider)
        })?;
        let status = response.status();
        if status == reqwest::StatusCode::TOO_MANY_REQUESTS {
            return Err(RateLimited(job.spec.provider.clone()).into());
        }
        ensure!(
            status.is_success(),
            "{} 返回 HTTP {}。",
            job.spec.provider,
            status.as_u16()
        );
        let result: ImageResponse = response
            .json()
            .map_err(|_| anyhow::anyhow!("服务返回无法识别的图片回执。"))?;
        let [image] = result.data.as_slice() else {
            bail!("服务未返回恰好一张图片。")
        };
        match (&image.b64_json, &image.url) {
            (Some(encoded), None) => STANDARD
                .decode(encoded)
                .map_err(|_| anyhow::anyhow!("服务图片回执 Base64 无效。")),
            (None, Some(address)) => self.download(address),
            _ => bail!("图片回执须包含一项 Base64 或结果地址。"),
        }
    }

    fn download(&self, address: &str) -> Result<Vec<u8>> {
        let url = Url::parse(address).map_err(|_| anyhow::anyhow!("结果地址无效。"))?;
        validate_web_url(&url)?;
        let response = self
            .client
            .get(url)
            .send()
            .map_err(|_| anyhow::anyhow!("结果下载失败，请核对服务回执。"))?;
        ensure!(
            response.status().is_success(),
            "结果下载返回 HTTP {}。",
            response.status().as_u16()
        );
        const LIMIT: u64 = 64 * 1024 * 1024;
        let mut bytes = Vec::new();
        response
            .take(LIMIT + 1)
            .read_to_end(&mut bytes)
            .map_err(|_| anyhow::anyhow!("无法读取下载的图片。"))?;
        ensure!(bytes.len() as u64 <= LIMIT, "下载结果超过 64 MiB。");
        Ok(bytes)
    }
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
        assert!(build_client(Network::Proxy, 5, || None).is_err());
        let (origin, direct) = local_response()?;
        let client = build_client(Network::Direct, 5, || {
            panic!("direct must not query proxy configuration")
        })?;
        assert_eq!(
            client
                .get(format!("http://{origin}/direct"))
                .send()?
                .text()?,
            "OK"
        );
        assert!(direct.join().unwrap().starts_with("GET /direct "));

        let (proxy, via_proxy) = local_response()?;
        let client = build_client(Network::Proxy, 5, || Some(format!("http://{proxy}")))?;
        assert_eq!(
            client
                .get("http://example.invalid/via-proxy")
                .send()?
                .text()?,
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
        build_client(Network::Proxy, 5, || Some(socks))?;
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
