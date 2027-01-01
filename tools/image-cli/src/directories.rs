use anyhow::{Context, Result, bail, ensure};
use clap::Subcommand;
use std::{
    collections::{BTreeMap, BTreeSet, btree_map},
    fmt::Write as _,
    fs,
    io::Write as _,
    ops::Range,
    path::{Path, PathBuf},
    process::Command,
};

const DOCUMENT: &str = "docs/目录结构.md";
const START: &str = "<!-- image-cli:directories:start -->";
const END: &str = "<!-- image-cli:directories:end -->";
const FENCE: &str = "```";
const PENDING: &str = "待填写";
const INDENT: &str = "  ";
const SEPARATOR: &str = " — ";

#[derive(Clone, Copy, Subcommand)]
pub(crate) enum Action {
    /// 只读检查目录、文件及用途说明。
    Check,
    /// 同步登记树并标记需要补写的说明。
    Update,
}

#[derive(Clone, Copy, Debug, Eq, Ord, PartialEq, PartialOrd)]
enum Kind {
    Directory,
    File,
}

impl Kind {
    fn label(self) -> &'static str {
        match self {
            Self::Directory => "目录",
            Self::File => "文件",
        }
    }
}

// 路径按组件排序，父目录排在后代条目之前。
type Entry = (Vec<String>, Kind);

#[derive(Default)]
struct Register {
    descriptions: BTreeMap<Entry, String>,
    duplicates: BTreeSet<Entry>,
    conflicts: BTreeSet<Entry>,
}

pub(crate) fn git_process(directory: &Path) -> Command {
    let mut command = Command::new("git");
    command.current_dir(directory);
    // Commands that capture Git output also run without a new console on Windows.
    #[cfg(windows)]
    {
        use std::os::windows::process::CommandExt;
        command.creation_flags(0x0800_0000);
    }
    command
}

pub(crate) fn git(directory: &Path, args: &[&str]) -> Result<Vec<u8>> {
    let result = git_process(directory)
        .args(args)
        .output()
        .context("无法运行 Git")?;
    ensure!(
        result.status.success(),
        "git {} 失败：{}",
        args.join(" "),
        String::from_utf8_lossy(&result.stderr).trim_end()
    );
    Ok(result.stdout)
}

fn repository_root(directory: &Path) -> Result<PathBuf> {
    let output = git(directory, &["rev-parse", "--show-toplevel"])?;
    let root = String::from_utf8(output).context("Git 仓库路径须为 UTF-8")?;
    let root = if cfg!(windows) {
        root.strip_suffix("\r\n")
            .or_else(|| root.strip_suffix('\n'))
    } else {
        root.strip_suffix('\n')
    };
    root.map(PathBuf::from).context("Git 未返回仓库根目录")
}

pub(crate) fn git_records(output: &[u8]) -> Result<impl Iterator<Item = &str>> {
    Ok(std::str::from_utf8(output)
        .context("Git 跟踪路径须为 UTF-8")?
        .split('\0')
        .filter(|record| !record.is_empty()))
}

fn tracked_entries(output: &[u8]) -> Result<BTreeSet<Entry>> {
    let mut entries = BTreeSet::new();
    for path in git_records(output)? {
        let components: Vec<_> = path.split('/').map(str::to_owned).collect();
        for depth in 1..components.len() {
            entries.insert((components[..depth].to_vec(), Kind::Directory));
        }
        entries.insert((components, Kind::File));
    }
    Ok(entries)
}

fn register_range(document: &str) -> Result<Option<Range<usize>>> {
    let mut offset = 0;
    let mut start = None;
    let mut end = None;
    for line in document.split_inclusive('\n') {
        match line.trim_end_matches(['\r', '\n']) {
            START => {
                ensure!(
                    start.is_none() && end.is_none(),
                    "登记树起始标记重复或位置有误"
                );
                start = Some(offset + line.len());
            }
            END => {
                ensure!(
                    start.is_some() && end.is_none(),
                    "登记树结束标记重复或位置有误"
                );
                end = Some(offset);
            }
            _ => {}
        }
        offset += line.len();
    }
    match (start, end) {
        (None, None) => Ok(None),
        (Some(start), Some(end)) => Ok(Some(start..end)),
        _ => bail!("登记树缺少结束标记"),
    }
}

fn parse_entry(line: &str) -> Result<(usize, Kind, String, &str)> {
    let content = line.trim_start_matches(' ');
    let indentation = line.len() - content.len();
    ensure!(indentation % INDENT.len() == 0, "条目缩进须为两格的倍数");
    let (kind, rest) = if let Some(rest) = content.strip_prefix("目录 ") {
        (Kind::Directory, rest)
    } else if let Some(rest) = content.strip_prefix("文件 ") {
        (Kind::File, rest)
    } else {
        bail!("条目须以「目录」或「文件」开头");
    };
    let mut name = serde_json::Deserializer::from_str(rest).into_iter::<String>();
    let component = name.next().context("缺少条目名称")??;
    ensure!(
        !component.is_empty() && component != "." && component != ".." && !component.contains('/'),
        "条目名称须为单个路径组件"
    );
    let tail = &rest[name.byte_offset()..];
    let description = tail.strip_prefix(SEPARATOR).unwrap_or_default();
    ensure!(
        tail.is_empty() || tail.starts_with(SEPARATOR),
        "名称与说明之间须用「 — 」分隔"
    );
    Ok((indentation / INDENT.len(), kind, component, description))
}

fn read_register(body: &str) -> Result<Register> {
    let mut register = Register::default();
    let mut lines = body.lines();
    ensure!(
        lines.next() == Some(concat!("```", "text")),
        "登记树须使用 text 代码块"
    );
    ensure!(lines.next_back() == Some(FENCE), "登记树的代码块没有闭合");
    let mut parents = Vec::new();
    for (index, line) in lines.enumerate() {
        let (depth, kind, component, description) =
            parse_entry(line).with_context(|| format!("无法读取登记树第 {} 个条目", index + 1))?;
        ensure!(depth <= parents.len(), "条目 {component:?} 缺少直接父目录");
        parents.truncate(depth);
        let mut path = parents.clone();
        path.push(component.clone());
        if kind == Kind::Directory {
            parents.push(component);
        }
        match register.descriptions.entry((path, kind)) {
            btree_map::Entry::Vacant(slot) => {
                slot.insert(description.to_owned());
            }
            btree_map::Entry::Occupied(mut slot) => {
                register.duplicates.insert(slot.key().clone());
                if missing_description(slot.get()) {
                    slot.insert(description.to_owned());
                } else if !missing_description(description) && slot.get() != description {
                    register.conflicts.insert(slot.key().clone());
                }
            }
        }
    }
    Ok(register)
}

fn missing_description(description: &str) -> bool {
    matches!(description.trim(), "" | PENDING)
}

fn describe(entry: &Entry) -> String {
    format!("{} {:?}", entry.1.label(), entry.0.join("/"))
}

fn render_tree(entries: &BTreeSet<Entry>, register: &Register, newline: &str) -> Result<String> {
    let mut result = format!("{FENCE}text{newline}");
    for entry @ (path, kind) in entries {
        let description = register
            .descriptions
            .get(entry)
            .map(String::as_str)
            .unwrap_or(PENDING);
        let description = if missing_description(description) {
            PENDING
        } else {
            description
        };
        let indent = INDENT.repeat(path.len() - 1);
        let name = serde_json::to_string(path.last().context("登记路径为空")?)?;
        let kind = kind.label();
        write!(
            result,
            "{indent}{kind} {name}{SEPARATOR}{description}{newline}"
        )?;
    }
    write!(result, "{FENCE}{newline}")?;
    Ok(result)
}

fn synchronize(document: &str, range: Option<Range<usize>>, tree: &str, newline: &str) -> String {
    if let Some(range) = range {
        return format!(
            "{}{tree}{}",
            &document[..range.start],
            &document[range.end..]
        );
    }
    let gap = if document.ends_with(&format!("{newline}{newline}")) {
        String::new()
    } else if document.ends_with(newline) {
        newline.to_owned()
    } else {
        format!("{newline}{newline}")
    };
    format!(
        "{document}{gap}## 全仓目录与文件{newline}{newline}{START}{newline}{tree}{END}{newline}"
    )
}

pub(crate) fn run(directory: Option<&Path>, action: Action) -> Result<()> {
    let cwd = std::env::current_dir().context("无法打开当前目录")?;
    let root = repository_root(directory.unwrap_or(&cwd))?;
    let entries = tracked_entries(&git(&root, &["ls-files", "-z"])?)?;
    let path = root.join(DOCUMENT);
    let document =
        fs::read_to_string(&path).with_context(|| format!("无法读取 {}", path.display()))?;
    let range = register_range(&document)?;
    let register = match range.as_ref() {
        Some(range) => read_register(&document[range.clone()])?,
        None => Register::default(),
    };
    let mut missing = 0;
    let mut pending = 0;
    let mut stale = 0;
    for entry in &entries {
        match register.descriptions.get(entry) {
            None => {
                println!("遗漏登记：{}", describe(entry));
                missing += 1;
            }
            Some(description) if missing_description(description) => {
                println!("缺少用途说明：{}", describe(entry));
                pending += 1;
            }
            Some(_) => {}
        }
    }
    for entry in register
        .descriptions
        .keys()
        .filter(|entry| !entries.contains(*entry))
    {
        println!("路径失效：{}", describe(entry));
        stale += 1;
    }
    for entry in &register.duplicates {
        println!("重复登记：{}", describe(entry));
    }
    for entry in &register.conflicts {
        println!("重复条目的用途说明不同：{}", describe(entry));
    }
    let duplicates = register.duplicates.len();
    println!(
        "Git 跟踪条目共 {} 项，遗漏 {missing}，失效 {stale}，重复 {duplicates}，缺少用途说明 {pending}。",
        entries.len()
    );
    match action {
        Action::Check => ensure!(
            missing + stale + duplicates + pending == 0,
            "目录与文件登记检查未通过"
        ),
        Action::Update => {
            ensure!(
                register.conflicts.is_empty(),
                "请先合并重复条目的人工说明，再同步登记树"
            );
            let newline = if document
                .split_once('\n')
                .is_some_and(|(line, _)| line.ends_with('\r'))
            {
                "\r\n"
            } else {
                "\n"
            };
            let tree = render_tree(&entries, &register, newline)?;
            let updated = synchronize(&document, range, &tree, newline);
            if updated != document {
                let parent = path.parent().context("找不到目录地图的父目录")?;
                let mut temporary = tempfile::NamedTempFile::new_in(parent)?;
                temporary.write_all(updated.as_bytes())?;
                temporary
                    .as_file()
                    .set_permissions(fs::metadata(&path)?.permissions())?;
                temporary.as_file().sync_all()?;
                temporary
                    .persist(&path)
                    .with_context(|| format!("无法保存 {}", path.display()))?;
            }
            println!("登记已同步，待填写用途说明 {} 项。", missing + pending);
        }
    }
    Ok(())
}
