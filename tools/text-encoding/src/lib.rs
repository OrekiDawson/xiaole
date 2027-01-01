use anyhow::{Context, Result, bail, ensure};
#[cfg(windows)]
use encoding_rs::{GB18030, GBK};
use std::{env, fs, path::Path, str::FromStr};

#[derive(Clone, Copy, Debug, Eq, PartialEq)]
pub enum Encoding {
    Utf8,
    #[cfg(windows)]
    Utf16Le,
    #[cfg(windows)]
    Utf16Be,
    #[cfg(windows)]
    Gbk,
    #[cfg(windows)]
    Gb18030,
}

impl FromStr for Encoding {
    type Err = anyhow::Error;

    fn from_str(label: &str) -> Result<Self> {
        match label.trim().to_ascii_lowercase().as_str() {
            "utf-8" | "utf8" => Ok(Self::Utf8),
            #[cfg(windows)]
            "utf-16le" | "utf16le" => Ok(Self::Utf16Le),
            #[cfg(windows)]
            "utf-16be" | "utf16be" => Ok(Self::Utf16Be),
            #[cfg(windows)]
            "gbk" | "cp936" => Ok(Self::Gbk),
            #[cfg(windows)]
            "gb18030" => Ok(Self::Gb18030),
            #[cfg(windows)]
            _ => bail!("未知文本编码 {label:?}，可用 UTF-8、UTF-16LE、UTF-16BE、GBK、GB18030"),
            #[cfg(not(windows))]
            _ => bail!("此平台的文本编码仅支持 UTF-8：{label:?}"),
        }
    }
}

impl Encoding {
    fn bom(self) -> &'static [u8] {
        match self {
            Self::Utf8 => b"\xef\xbb\xbf",
            #[cfg(windows)]
            Self::Utf16Le => b"\xff\xfe",
            #[cfg(windows)]
            Self::Utf16Be => b"\xfe\xff",
            #[cfg(windows)]
            Self::Gbk | Self::Gb18030 => &[],
        }
    }

    #[cfg(windows)]
    fn legacy(self) -> &'static encoding_rs::Encoding {
        match self {
            Self::Gbk => GBK,
            Self::Gb18030 => GB18030,
            _ => unreachable!("only the legacy encodings use encoding_rs"),
        }
    }
}

pub fn configured_encoding(variable: &str) -> Result<Option<Encoding>> {
    match env::var(variable) {
        Ok(value) => value
            .parse()
            .map(Some)
            .with_context(|| format!("无法解析 {variable}")),
        Err(env::VarError::NotPresent) => Ok(None),
        Err(error) => Err(error).with_context(|| format!("无法读取 {variable}")),
    }
}

pub struct Text {
    pub content: String,
    encoding: Encoding,
    bom: bool,
}

impl Text {
    /// Use a BOM when present, otherwise use the explicitly configured encoding or UTF-8.
    pub fn read(path: &Path) -> Result<Self> {
        Self::read_as(path, None)
    }

    pub fn read_as(path: &Path, declared: Option<Encoding>) -> Result<Self> {
        let bytes = fs::read(path).with_context(|| format!("无法读取 {}", path.display()))?;
        let result = if declared.is_some() {
            Self::decode(&bytes, declared)
        } else {
            Self::decode_file(&bytes)
        };
        result.with_context(|| format!("无法解码 {}", path.display()))
    }

    pub fn read_optional(path: &Path) -> Result<Option<Self>> {
        Self::read_optional_with(path, Self::decode_file)
    }

    /// Tool-generated records use UTF-8 when unmarked. A known legacy encoding
    /// can recover an older record whose bytes fail strict UTF-8 decoding.
    pub fn read_record(path: &Path) -> Result<Option<Self>> {
        Self::read_record_as(path, None)
    }

    /// An explicit encoding applies even when an unmarked record also looks like UTF-8.
    pub fn read_record_as(path: &Path, declared: Option<Encoding>) -> Result<Option<Self>> {
        Self::read_optional_with(path, |bytes| {
            if declared.is_some() {
                return Self::decode(bytes, declared);
            }
            Self::decode(bytes, None).or_else(|error| {
                if bom_encoding(bytes).is_some() {
                    return Err(error);
                }
                match configured_encoding("XIAOLE_TEXT_ENCODING")? {
                    Some(encoding) => Self::decode(bytes, Some(encoding)),
                    None => Err(error),
                }
            })
        })
    }

    fn read_optional_with(
        path: &Path,
        decode: impl FnOnce(&[u8]) -> Result<Self>,
    ) -> Result<Option<Self>> {
        match fs::read(path) {
            Ok(bytes) => decode(&bytes)
                .map(Some)
                .with_context(|| format!("无法解码 {}", path.display())),
            Err(error) if error.kind() == std::io::ErrorKind::NotFound => Ok(None),
            Err(error) => Err(error).with_context(|| format!("无法读取 {}", path.display())),
        }
    }

    pub fn decode_file(bytes: &[u8]) -> Result<Self> {
        let fallback = if bom_encoding(bytes).is_none() {
            configured_encoding("XIAOLE_TEXT_ENCODING")?
        } else {
            None
        };
        Self::decode(bytes, fallback)
    }

    /// A declared encoding applies to an unmarked stream; a BOM identifies a marked stream.
    pub fn decode(bytes: &[u8], declared: Option<Encoding>) -> Result<Self> {
        #[cfg(windows)]
        ensure!(
            !bytes.starts_with(b"\xff\xfe\x00\x00") && !bytes.starts_with(b"\x00\x00\xfe\xff"),
            "不支持 UTF-32 文本"
        );
        let marked = bom_encoding(bytes);
        let encoding = marked.or(declared).unwrap_or(Encoding::Utf8);
        let body = if marked.is_some() {
            &bytes[encoding.bom().len()..]
        } else {
            bytes
        };
        let content = match encoding {
            Encoding::Utf8 => {
                ensure!(!body.contains(&0), "UTF-8 文本含 NUL，请核对文件的实际编码");
                std::str::from_utf8(body)
                    .context("不是有效的 UTF-8，旧编码文本需明确指定实际编码")?
                    .to_owned()
            }
            #[cfg(windows)]
            Encoding::Utf16Le | Encoding::Utf16Be => {
                ensure!(body.len().is_multiple_of(2), "UTF-16 文本有不完整的码元");
                let units: Vec<_> = body
                    .chunks_exact(2)
                    .map(|pair| {
                        let pair = [pair[0], pair[1]];
                        if encoding == Encoding::Utf16Le {
                            u16::from_le_bytes(pair)
                        } else {
                            u16::from_be_bytes(pair)
                        }
                    })
                    .collect();
                String::from_utf16(&units).context("UTF-16 文本包含无效代理项")?
            }
            #[cfg(windows)]
            Encoding::Gbk | Encoding::Gb18030 => {
                let text = encoding
                    .legacy()
                    .decode_without_bom_handling_and_without_replacement(body)
                    .with_context(|| format!("{encoding:?} 文本含无效字节"))?;
                // The GBK decoder also recognizes GB18030 sequences. Require a lossless
                // GBK round trip to reject four-byte characters outside the declared encoding.
                if encoding == Encoding::Gbk {
                    let (encoded, _, failed) = GBK.encode(&text);
                    ensure!(!failed && encoded == body, "字节无法无损按 GBK 解码");
                }
                text.into_owned()
            }
        };
        Ok(Self {
            content,
            encoding,
            bom: marked.is_some(),
        })
    }

    pub fn encoding(&self) -> Encoding {
        self.encoding
    }

    /// Encode replacement text with the original byte encoding and BOM policy.
    pub fn encode(&self, content: &str) -> Result<Vec<u8>> {
        let mut bytes = if self.bom {
            self.encoding.bom().to_vec()
        } else {
            Vec::new()
        };
        match self.encoding {
            Encoding::Utf8 => bytes.extend(content.as_bytes()),
            #[cfg(windows)]
            Encoding::Utf16Le | Encoding::Utf16Be => {
                for unit in content.encode_utf16() {
                    if self.encoding == Encoding::Utf16Le {
                        bytes.extend(unit.to_le_bytes());
                    } else {
                        bytes.extend(unit.to_be_bytes());
                    }
                }
            }
            #[cfg(windows)]
            Encoding::Gbk | Encoding::Gb18030 => {
                let (encoded, _, failed) = self.encoding.legacy().encode(content);
                ensure!(
                    !failed,
                    "新文本含原始编码 {:?} 无法表示的字符",
                    self.encoding
                );
                bytes.extend_from_slice(&encoded);
            }
        }
        Ok(bytes)
    }
}

fn bom_encoding(bytes: &[u8]) -> Option<Encoding> {
    let encodings = [
        Encoding::Utf8,
        #[cfg(windows)]
        Encoding::Utf16Le,
        #[cfg(windows)]
        Encoding::Utf16Be,
    ];
    encodings
        .into_iter()
        .find(|encoding| bytes.starts_with(encoding.bom()))
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn text_round_trips_and_keeps_original_bom() -> Result<()> {
        let cases: &[(Option<Encoding>, &[u8], &str)] = &[
            (None, "小乐".as_bytes(), "小乐"),
            (None, b"\xef\xbb\xbf\xe5\xb0\x8f\xe4\xb9\x90", "小乐"),
            #[cfg(windows)]
            (None, b"\xff\xfe\x0f\x5c\x50\x4e", "小乐"),
            #[cfg(windows)]
            (None, b"\xfe\xff\x5c\x0f\x4e\x50", "小乐"),
            #[cfg(windows)]
            (Some(Encoding::Utf16Be), b"\x5c\x0f\x4e\x50", "小乐"),
            #[cfg(windows)]
            (Some(Encoding::Gbk), b"\xd0\xa1\xc0\xd6", "小乐"),
            #[cfg(windows)]
            (Some(Encoding::Gbk), b"\xc3\xa9", "茅"),
            #[cfg(windows)]
            (Some(Encoding::Gb18030), b"\x95\x32\x82\x36", "𠀀"),
        ];
        for (declared, original, expected) in cases {
            let decoded = Text::decode(original, *declared)?;
            assert_eq!(decoded.content, *expected);
            assert_eq!(decoded.encode(&decoded.content)?, *original);
        }
        Ok(())
    }

    #[test]
    fn ambiguous_or_damaged_streams_fail_without_replacement() -> Result<()> {
        assert!(Text::decode(b"\xd0\xa1\xc0\xd6", None).is_err());
        assert!(Text::decode(b"\xff\xfe\x00\xd8", None).is_err());
        #[cfg(not(windows))]
        assert!("gbk".parse::<Encoding>().is_err());
        #[cfg(windows)]
        {
            assert!(Text::decode(b"\xd0", Some(Encoding::Gb18030)).is_err());
            assert!(Text::decode(b"\x95\x32\x82\x36", Some(Encoding::Gbk)).is_err());
            assert!(
                Text::decode(b"\xd0\xa1", Some(Encoding::Gbk))?
                    .encode("𠀀")
                    .is_err()
            );
        }
        Ok(())
    }
}
