use std::collections::HashMap;
use std::fs;
use std::path::{Path, PathBuf};

use anyhow::{Context, Result, ensure};
use clap::ValueEnum;
use serde::{Deserialize, Serialize};
use serde_json::json;

use crate::age::{AgeStage, SchoolContext, SelectedStage};
use crate::artwork::{Reference, Role};
use crate::cache::{Cache, digest};
use crate::{Scope, Task};

#[derive(Clone, Copy, PartialEq, ValueEnum, Deserialize, Serialize)]
#[serde(rename_all = "kebab-case")]
pub enum Scene {
    Children,
    Ordinary,
}

#[derive(Clone, Copy, PartialEq, ValueEnum, Deserialize, Serialize)]
#[serde(rename_all = "kebab-case")]
pub enum Creation {
    Illustration,
    PoseReference,
    WardrobeReference,
    CharacterPortrait,
    CharacterDesign,
    Asset,
    PropSheet,
    BackgroundPlate,
}

#[derive(Clone, Copy, ValueEnum, Deserialize, Serialize)]
#[serde(rename_all = "kebab-case")]
pub enum Season {
    Spring,
    Summer,
    Autumn,
    Winter,
}

#[derive(Clone, Copy, ValueEnum, Deserialize, Serialize)]
#[serde(rename_all = "kebab-case")]
pub enum TimeOfDay {
    Morning,
    Day,
    Evening,
    Night,
}

#[derive(Clone, Copy, PartialEq, ValueEnum, Deserialize, Serialize)]
#[serde(rename_all = "kebab-case")]
pub enum Activity {
    Study,
    PaperReading,
    ToyPlay,
    Gymnastics,
    MilitaryTraining,
    MilitaryBreak,
    WatchPhoto,
    WatchCall,
    WatchPair,
    PioneerActivity,
    PioneerLeavingCeremony,
}

#[derive(Clone, Copy, PartialEq, ValueEnum, Deserialize, Serialize)]
#[serde(rename_all = "kebab-case")]
pub enum Expression {
    Neutral,
    Focused,
    Serious,
    Joyful,
    Curious,
    Tired,
}

#[derive(Clone, Copy, ValueEnum, Deserialize, Serialize)]
#[serde(rename_all = "kebab-case")]
pub enum Shot {
    CloseUp,
    Medium,
    FullBody,
    Wide,
}

#[derive(Clone, Copy, PartialEq, ValueEnum, Deserialize, Serialize)]
#[serde(rename_all = "kebab-case")]
pub enum Accessory {
    WatchWorn,
    WatchRemoved,
    RedScarf,
}

#[derive(Clone, Copy, ValueEnum, Deserialize)]
#[serde(rename_all = "kebab-case")]
pub enum WatchContext {
    Sleep,
    Bathing,
    UnsuitableSport,
}

pub enum WatchIntent {
    Ignore,
    Preserve,
    Remove,
    Wear { expressly_requested: bool },
}

pub enum WatchPrompt {
    Ignore,
    Preserve,
    Remove,
    Pending,
    Wear,
    WearFromDescription(String),
}

impl WatchIntent {
    pub fn for_task(task: &Task, editing: bool) -> Result<Self> {
        if task.scope != Scope::Character {
            ensure!(task.watch_context.is_none(), "手表情境例外仅用于角色任务。");
            return Ok(Self::Ignore);
        }
        let worn = task.accessories.contains(&Accessory::WatchWorn);
        let using_watch = task.activities.iter().any(|activity| {
            matches!(
                activity,
                Activity::WatchPhoto | Activity::WatchCall | Activity::WatchPair
            )
        });
        let removed = task.accessories.contains(&Accessory::WatchRemoved);
        ensure!(
            !(removed || task.watch_context.is_some()) || !(worn || using_watch),
            "摘下手表或不宜佩戴的情境不能与佩戴或使用手表同时指定。"
        );
        if removed {
            return Ok(Self::Remove);
        }
        if worn || using_watch {
            return Ok(Self::Wear {
                expressly_requested: true,
            });
        }
        if editing && matches!(task.edit_mode.unwrap_or_default(), EditMode::Local) {
            return Ok(Self::Preserve);
        }
        if task.watch_context.is_some() {
            return Ok(Self::Remove);
        }
        Ok(Self::Wear {
            expressly_requested: false,
        })
    }
}

#[derive(Clone, Copy, PartialEq, Debug, ValueEnum, Deserialize, Serialize)]
#[serde(rename_all = "kebab-case")]
pub enum Cast {
    Fixed,
    Extras,
    Mixed,
}

#[derive(Clone, Copy, ValueEnum, Deserialize, Serialize)]
#[serde(rename_all = "kebab-case")]
pub enum Background {
    Environment,
    Paper,
    Transparent,
}

#[derive(Clone, Copy, Default, ValueEnum, Deserialize, Serialize)]
#[serde(rename_all = "kebab-case")]
pub enum EditMode {
    #[default]
    Local,
    GlobalAdjustment,
}

fn key(prefix: &str, value: impl ValueEnum) -> String {
    format!(
        "{prefix}.{}",
        value.to_possible_value().expect("选项均公开").get_name()
    )
}

fn include(parts: &mut Vec<(String, Option<String>)>, section: impl Into<String>) {
    parts.push((section.into(), None));
}

fn assign(parts: &mut Vec<(String, Option<String>)>, section: &str, value: impl ToString) {
    parts.push((section.into(), Some(value.to_string())));
}

fn mentions_readable_paper(text: &str) -> bool {
    let chinese = [
        "书本",
        "书页",
        "课本",
        "教材跨页",
        "绘本跨页",
        "作业本",
        "练习册",
        "试卷",
        "答题卡",
        "笔记本上",
        "笔记本里",
        "课堂笔记",
        "绘画纸",
        "画纸",
        "练习纸",
        "格纸",
        "广播稿",
        "批改符号",
        "批改勾",
        "订正错题",
    ];
    let english = [
        "book page",
        "open book",
        "textbook",
        "exercise book",
        "workbook",
        "worksheet",
        "exam paper",
        "answer sheet",
        "handwritten notes",
        "drawing paper",
        "sketchbook",
        "teacher's check mark",
        "grading marks",
    ];
    let lower = text.to_ascii_lowercase();
    chinese.iter().any(|term| text.contains(term))
        || english.iter().any(|term| lower.contains(term))
}

pub const PROJECT_FILE: &str = "tools/image-cli/project.json";

#[derive(Deserialize)]
pub struct Project {
    template: PathBuf,
    stage_template: Option<PathBuf>,
    #[serde(default)]
    version_sources: Vec<PathBuf>,
    pub identity_path: PathBuf,
    pub identity_sha256: String,
    pub asset_manifest: PathBuf,
    pub wardrobe_registry: PathBuf,
    default_age_stage: Option<String>,
    #[serde(default)]
    age_stages: HashMap<String, AgeStage>,
}

impl Project {
    pub fn identity_stage(&self, digest: &str) -> Result<Option<&str>> {
        let mut matches = self.age_stages.iter().filter_map(|(id, stage)| {
            stage
                .identity
                .iter()
                .chain(stage.identity_views.values())
                .any(|identity| identity.accepted && identity.sha256 == digest)
                .then_some(id.as_str())
        });
        let result = matches.next();
        ensure!(
            matches.next().is_none(),
            "同一张正式身份图不能登记到多个阶段。"
        );
        Ok(result)
    }
}

pub struct Templates {
    sections: HashMap<String, String>,
    standalone_prefix: String,
    pub project: Option<Project>,
    pub version: String,
    pub legacy: bool,
}

fn parse_sections(source: &str) -> Result<HashMap<String, String>> {
    let mut sections = HashMap::<String, String>::new();
    let mut current = None;
    for line in source.trim_start_matches('\u{feff}').lines() {
        let heading = line
            .trim()
            .strip_prefix('[')
            .and_then(|name| name.strip_suffix(']'));
        if let Some(name) = heading {
            ensure!(
                !name.is_empty() && !sections.contains_key(name),
                "提示词模板含空名称或重复段落 {name}。"
            );
            current = Some(name);
            sections.insert(name.to_owned(), String::new());
        } else if let Some(name) = current {
            let section = sections.get_mut(name).expect("标题已登记");
            section.push_str(line);
            section.push('\n');
        } else {
            ensure!(line.trim().is_empty(), "提示词模板正文须在段落标题之后。");
        }
    }
    Ok(sections)
}

fn uses_stage_options(task: &Task) -> bool {
    task.age_stage.is_some()
        || !task.co_age_stages.is_empty()
        || !task.co_characters.is_empty()
        || !task.stage_contexts.is_empty()
        || task.school_grade.is_some()
        || task.pioneer_status.is_some()
        || task.identity_view.is_some()
        || matches!(
            task.creation,
            Some(Creation::CharacterDesign | Creation::CharacterPortrait)
        )
        || task.activities.iter().any(|activity| {
            matches!(
                activity,
                Activity::PioneerActivity | Activity::PioneerLeavingCeremony
            )
        })
}

impl Templates {
    pub fn resolve_stages<'a>(
        &'a self,
        root: &Path,
        task: &'a Task,
    ) -> Result<Vec<SelectedStage<'a>>> {
        if self.legacy {
            return Ok(Vec::new());
        }
        let explicit = uses_stage_options(task);
        let stages = self
            .project
            .as_ref()
            .filter(|project| !project.age_stages.is_empty());
        let Some(project) = stages.filter(|_| task.scope == Scope::Character) else {
            ensure!(!explicit, "年龄阶段参数须用于配置了阶段的角色任务。");
            return Ok(Vec::new());
        };
        let scene = task
            .scene
            .context("角色任务须明确指定 --scene children 或 ordinary。")?;
        let id = task
            .age_stage
            .as_deref()
            .or(project.default_age_stage.as_deref())
            .context("年龄阶段配置缺少默认阶段，请明确指定 --age-stage。")?;
        let designing = task.creation == Some(Creation::CharacterDesign);
        let all_stages = 1 + task.co_age_stages.len() + task.co_characters.len();
        let standard_height = matches!(
            task.creation,
            Some(
                Creation::CharacterDesign
                    | Creation::CharacterPortrait
                    | Creation::WardrobeReference
            )
        ) || (all_stages > 1 && all_stages == project.age_stages.len());
        ensure!(
            !designing || (task.co_age_stages.is_empty() && task.co_characters.is_empty()),
            "同框任务只使用已验收的身份参考。"
        );
        let ids = std::iter::once((id, None))
            .chain(task.co_age_stages.iter().map(|id| (id.as_str(), None)))
            .chain(
                task.co_characters
                    .iter()
                    .map(|binding| (binding.age_stage.as_str(), Some(binding))),
            );
        let mut used = std::collections::HashSet::new();
        ids.enumerate()
            .map(|(index, (id, binding))| {
                ensure!(used.insert(id), "同框年龄阶段 {id} 重复。");
                if let Some(binding) = binding {
                    ensure!(
                        [&binding.placement, &binding.action].iter().all(|value| {
                            !value.trim().is_empty() && !value.contains(['\r', '\n'])
                        }),
                        "同框角色的位置和动作须为非空单行文字。"
                    );
                }
                let stage = project
                    .age_stages
                    .get(id)
                    .with_context(|| format!("未登记角色阶段 {id}。"))?;
                let principal = index == 0;
                let (school, activities) = if principal {
                    (
                        SchoolContext {
                            grade: task.school_grade,
                            pioneer_status: task.pioneer_status,
                        },
                        task.activities.as_slice(),
                    )
                } else if let Some(actor) = binding {
                    (
                        SchoolContext {
                            grade: actor.school_grade,
                            pioneer_status: actor.pioneer_status,
                        },
                        actor.activities.as_slice(),
                    )
                } else {
                    (SchoolContext::default(), &[][..])
                };
                stage.select(
                    id,
                    root,
                    scene,
                    standard_height,
                    task.visual_height
                        .filter(|_| principal)
                        .or(binding.and_then(|actor| actor.visual_height)),
                    task.identity_view
                        .as_deref()
                        .filter(|_| principal)
                        .or(binding.and_then(|actor| actor.identity_view.as_deref())),
                    designing,
                    if principal { &task.stage_contexts } else { &[] },
                    activities,
                    binding,
                    school,
                )
            })
            .collect()
    }

    pub fn identity_count(&self, task: &Task, stages: &[SelectedStage<'_>]) -> usize {
        if stages.is_empty() {
            usize::from(self.project.is_some() && task.scope == Scope::Character)
        } else {
            stages
                .iter()
                .filter(|stage| stage.identity.is_some())
                .count()
        }
    }

    pub fn load_for_task(
        root: &Path,
        project_path: Option<&Path>,
        template_override: Option<&Path>,
        task: Option<&Task>,
    ) -> Result<Self> {
        let default_project = root.join(PROJECT_FILE);
        let project_path = project_path.or_else(|| {
            default_project
                .is_file()
                .then_some(default_project.as_path())
        });
        let Some(project_path) = project_path else {
            let prefix = match template_override {
                Some(path) => fs::read_to_string(path).with_context(|| {
                    format!("无法读取 UTF-8 通用提示词模板 {}。", path.display())
                })?,
                None => String::new(),
            };
            let prefix = prefix.trim_start_matches('\u{feff}').trim().to_owned();
            return Ok(Self {
                sections: HashMap::new(),
                version: digest(prefix.as_bytes()),
                standalone_prefix: prefix,
                project: None,
                legacy: false,
            });
        };
        let data = fs::read_to_string(project_path).context("无法读取 UTF-8 绘本项目配置。")?;
        let project: Project =
            crate::parse_document(project_path, &data).context("绘本项目配置无效。")?;
        let legacy = project.stage_template.is_some()
            && task.is_some_and(|task| {
                !uses_stage_options(task)
                    && (task.scope == Scope::Assets
                        || project.default_age_stage.as_deref() == Some("primary-upper"))
            });
        let template =
            template_override.map_or_else(|| root.join(&project.template), Path::to_path_buf);
        let source = fs::read_to_string(&template)
            .with_context(|| format!("无法读取提示词模板 {}。", template.display()))?;
        let mut sections = parse_sections(&source)?;
        let mut version = vec![(&project.template, digest(source.as_bytes()))];
        if !legacy && template_override.is_none() {
            if let Some(path) = &project.stage_template {
                let source = fs::read_to_string(root.join(path))
                    .with_context(|| format!("无法读取阶段提示词模板 {}。", path.display()))?;
                sections.extend(parse_sections(&source)?);
                version.push((path, digest(source.as_bytes())));
            }
        }
        for file in &project.version_sources {
            let content = fs::read(root.join(file))
                .with_context(|| format!("无法读取提示词依据 {}。", file.display()))?;
            version.push((file, digest(&content)));
        }
        let version = digest(&serde_json::to_vec(&version)?);
        Ok(Self {
            sections,
            standalone_prefix: String::new(),
            legacy,
            project: Some(project),
            version,
        })
    }

    pub fn compose(
        &self,
        task: &Task,
        text: &str,
        references: &[Reference],
        watch: WatchPrompt,
        stages: &[SelectedStage<'_>],
        cache: Option<&Cache>,
    ) -> Result<String> {
        if self.project.is_none() {
            return Ok(if self.standalone_prefix.is_empty() {
                text.to_owned()
            } else {
                format!("{}\n\n{text}", self.standalone_prefix)
            });
        }
        let has = |role| references.iter().any(|reference| reference.role == role);
        let character = task.scope == Scope::Character;
        let primary_rules = stages
            .first()
            .is_none_or(|stage| stage.config.primary_school_rules);
        let editing = has(Role::Edit);
        let formal_drill = task.activities.contains(&Activity::MilitaryTraining);
        let fixed = matches!(task.cast, Some(Cast::Fixed | Cast::Mixed))
            || !task.fixed_characters.is_empty();
        ensure!(
            character == task.scene.is_some(),
            "角色任务须明确指定 --scene children 或 ordinary；独立素材省略 --scene。"
        );
        ensure!(
            character
                || (task.visual_height.is_none()
                    && !has(Role::Wardrobe)
                    && task.accessories.is_empty()),
            "独立素材不能指定小乐的视觉身高、服装或配饰。"
        );
        ensure!(
            editing || task.edit_mode.is_none(),
            "--edit-mode 仅用于有 edit= 参考的任务。"
        );
        ensure!(
            task.location
                .iter()
                .chain(&task.fixed_characters)
                .all(|value| !value.trim().is_empty() && !value.contains(['\r', '\n'])),
            "地点和固定人物名称须为非空的单行文字。"
        );
        ensure!(
            !formal_drill
                || (!task.activities.contains(&Activity::MilitaryBreak)
                    && task.expression != Some(Expression::Joyful)),
            "正式军训不能同时选择军训休息或开心表情。"
        );
        let watch_call_or_pair = task
            .activities
            .iter()
            .any(|activity| matches!(activity, Activity::WatchCall | Activity::WatchPair));
        ensure!(
            !character || !watch_call_or_pair || task.scene == Some(Scene::Children),
            "手表通话及碰一碰须指定 --scene children。"
        );
        ensure!(
            task.cast != Some(Cast::Extras) || !fixed,
            "仅群众演员的任务不能同时指定固定人物。"
        );
        ensure!(
            !has(Role::Cast) || fixed,
            "cast= 参考须同时指定固定人物或 --cast fixed/mixed。"
        );
        if task.activities.contains(&Activity::Gymnastics) {
            ensure!(has(Role::Pose), "广播体操须用 pose= 指定标准示范截图。");
            ensure!(
                task.wardrobe_id
                    .as_deref()
                    .is_none_or(|id| !primary_rules || id == "WARDROBE-SCHOOL-SPRING-AUTUMN-01"),
                "广播体操的正式款式编号为 WARDROBE-SCHOOL-SPRING-AUTUMN-01。"
            );
        }
        if let Some(creation) = task.creation {
            let for_character = matches!(
                creation,
                Creation::Illustration
                    | Creation::PoseReference
                    | Creation::WardrobeReference
                    | Creation::CharacterPortrait
                    | Creation::CharacterDesign
            );
            ensure!(
                for_character == character,
                "创作类型与 --scope 冲突，请查看帮助。"
            );
        }

        let mut parts = Vec::new();
        let guide: Vec<_> = references
            .iter()
            .enumerate()
            .map(|(index, reference)| {
                let section = if !primary_rules && reference.role == Role::Watch {
                    "reference.stage-watch".to_owned()
                } else {
                    format!("reference.{}", reference.role.label())
                };
                let label = self
                    .sections
                    .get(&section)
                    .map(|text| text.trim())
                    .filter(|text| !text.is_empty())
                    .with_context(|| format!("提示词模板缺少段落 {section}。"))?;
                let age_label = reference.age_stage.as_deref().and_then(|id| {
                    stages
                        .iter()
                        .find(|stage| stage.id == id)
                        .map(|stage| stage.config.label.as_str())
                });
                Ok(match age_label {
                    Some(age) => format!("图 {}：{age}的{label}。", index + 1),
                    None => format!("图 {}：{label}。", index + 1),
                })
            })
            .collect::<Result<_>>()?;
        include(&mut parts, "global");
        for section in [
            ("primary.tools", primary_rules),
            (
                "primary.campus",
                primary_rules
                    && character
                    && (stages.is_empty()
                        || task
                            .stage_contexts
                            .iter()
                            .any(|context| context == "campus")),
            ),
        ] {
            if section.1 && self.sections.contains_key(section.0) {
                include(&mut parts, section.0);
            }
        }
        if let Some(scene) = task.scene {
            if stages.is_empty() {
                let index = references
                    .iter()
                    .position(|reference| reference.role == Role::Identity)
                    .context("缺少已登记的角色正式原画。")?;
                assign(&mut parts, "character", index + 1);
            }
            include(&mut parts, "scale");
            if stages.is_empty() {
                include(&mut parts, key("scale", scene));
                if let Some(height) = task.visual_height {
                    assign(&mut parts, "height.override", height);
                } else {
                    include(&mut parts, key("height", scene));
                }
            } else {
                let scene_section = key("scene", scene);
                if self.sections.contains_key(&scene_section) {
                    include(&mut parts, scene_section);
                }
                if stages.len() > 1 && self.sections.contains_key("age.ensemble") {
                    include(&mut parts, "age.ensemble");
                }
            }
            if primary_rules {
                include(&mut parts, "wardrobe.no-pink");
            }
            if has(Role::Wardrobe) {
                include(&mut parts, "wardrobe");
                if let Some(id) = &task.wardrobe_id {
                    assign(&mut parts, "wardrobe.id", id);
                }
            } else if primary_rules
                && !matches!(
                    task.creation,
                    Some(Creation::WardrobeReference | Creation::PoseReference)
                )
            {
                include(&mut parts, "wardrobe.reuse");
            }
        } else {
            include(&mut parts, "assets");
        }
        match watch {
            WatchPrompt::Ignore => {}
            WatchPrompt::Preserve => include(&mut parts, "accessory.watch-preserve"),
            WatchPrompt::Remove => include(
                &mut parts,
                if primary_rules {
                    "accessory.watch-removed"
                } else {
                    "accessory.stage-watch-removed"
                },
            ),
            WatchPrompt::Pending => include(
                &mut parts,
                if primary_rules {
                    "accessory.watch-pending"
                } else {
                    "accessory.stage-watch-pending"
                },
            ),
            WatchPrompt::Wear => include(
                &mut parts,
                if primary_rules {
                    "accessory.watch-worn"
                } else {
                    "accessory.stage-watch-worn"
                },
            ),
            WatchPrompt::WearFromDescription(description) => {
                let section = if primary_rules {
                    "accessory.watch-description"
                } else {
                    "accessory.stage-watch-description"
                };
                assign(&mut parts, section, description);
            }
        }
        if fixed {
            include(&mut parts, "cast.fixed");
            if !task.fixed_characters.is_empty() {
                assign(&mut parts, "cast.names", task.fixed_characters.join("、"));
            }
        }
        if matches!(task.cast, Some(Cast::Extras | Cast::Mixed)) {
            include(&mut parts, "cast.extras");
        }
        if let Some(location) = &task.location {
            assign(&mut parts, "location", location.trim());
        }
        for section in [
            task.creation.map(|v| key("creation", v)),
            task.season.map(|v| key("season", v)),
            task.time_of_day.map(|v| key("time", v)),
            task.expression.map(|v| key("expression", v)),
            task.shot.map(|v| key("shot", v)),
            task.background.map(|v| key("background", v)),
        ]
        .into_iter()
        .flatten()
        {
            include(&mut parts, section);
        }
        for activity in &task.activities {
            if primary_rules || *activity != Activity::Study {
                include(&mut parts, key("activity", *activity));
            }
            if character && primary_rules && *activity == Activity::Gymnastics {
                include(&mut parts, "character.gymnastics");
            }
        }
        if mentions_readable_paper(text) {
            include(&mut parts, key("activity", Activity::PaperReading));
        }
        if task.accessories.contains(&Accessory::RedScarf) {
            if !stages.is_empty() {
                ensure!(
                    stages
                        .first()
                        .is_some_and(|stage| stage.wears_pioneer_scarf),
                    "显式红领巾与当前年级、队员状态或活动不符。"
                );
            } else {
                include(&mut parts, "accessory.red-scarf");
            }
        }
        if editing {
            include(&mut parts, key("edit", task.edit_mode.unwrap_or_default()));
        }

        let mut unique = std::collections::HashSet::new();
        parts.retain(|(section, _)| unique.insert(section.clone()));
        let profiles = stages.iter().enumerate().map(|(index, stage)| {
            let camera = references.iter().position(|reference| {
                reference.role == Role::Identity && reference.age_stage.as_deref() == Some(stage.id)
            });
            let reference = match camera {
                Some(camera) => format!("本阶段的正式身份只以图 {} 为准；其他参考图不得改变角色身份。", camera + 1),
                None => "显式设计参考仅用于建立本阶段初始造型，关系和比例由本阶段设定确定。".to_owned(),
            };
            let purpose = if index == 0 { "主体" } else { "同框人物" };
            let scale = if stage.standard_height {
                "采用标准赤足身高为全身比例基准。".to_owned()
            } else {
                let gap = if stage.height.starts_with('约') { "" } else { " " };
                format!("本画视觉身高倾向{gap}{} 厘米。", stage.height)
            };
            let negative = stage.negative.as_deref().map(|text| format!("\n本阶段画面限制：{text}")).unwrap_or_default();
            let binding = stage.binding.map(|actor| {
                let wardrobe = actor.wardrobe_id.as_deref().map(|id| format!("，服装采用已登记款式 {id}")).unwrap_or_default();
                format!("画面位置：{}；动作：{}{wardrobe}。\n", actor.placement, actor.action)
            }).unwrap_or_default();
            format!(
                "{purpose}角色阶段：{}（{}）。{reference}\n{binding}标准赤足身高 {} 厘米。\n{scale}\n{}{negative}",
                stage.config.label, stage.id, stage.barefoot_height(), stage.text
            )
        }).collect::<Vec<_>>();
        let memo = if profiles.is_empty() {
            json!([self.version, guide, parts, text])
        } else {
            json!([self.version, guide, parts, profiles, text])
        };
        let memo_key = digest(&serde_json::to_vec(&memo)?);
        if let Some(bytes) = cache.and_then(|cache| cache.read("prompt", &memo_key)) {
            if let Ok(prompt) = String::from_utf8(bytes) {
                return Ok(prompt);
            }
        }
        let mut assembled = Vec::new();
        if !guide.is_empty() {
            assembled.push(guide.join("\n"));
        }
        assembled.extend(profiles);
        for (section, value) in parts {
            let template = self
                .sections
                .get(&section)
                .map(|text| text.trim())
                .filter(|text| !text.is_empty())
                .with_context(|| format!("提示词模板缺少段落 {section}。"))?;
            ensure!(
                template.contains("{value}") == value.is_some(),
                "提示词模板段落 {section} 的占位符与条件不符。"
            );
            assembled.push(match value {
                Some(value) => template.replace("{value}", &value),
                None => template.to_owned(),
            });
        }
        assembled.push(text.to_owned());
        let prompt = assembled.join("\n\n");
        if let Some(cache) = cache {
            cache.memo("prompt", &memo_key, prompt.as_bytes());
        }
        Ok(prompt)
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    fn assert_variants<T: ValueEnum + Copy>(templates: &Templates, prefix: &str) {
        for &variant in T::value_variants() {
            let section = key(prefix, variant);
            let contents = templates
                .sections
                .get(&section)
                .unwrap_or_else(|| panic!("公开选项缺少模板段 {section}"));
            assert!(
                !contents.trim().is_empty(),
                "公开选项的模板段为空 {section}"
            );
            assert!(
                !contents.contains("{value}"),
                "公开选项的静态模板段不能含动态占位 {section}"
            );
        }
    }

    #[test]
    fn every_public_prompt_enum_has_a_template_mapping() -> Result<()> {
        let root = Path::new(env!("CARGO_MANIFEST_DIR")).join("../..");
        let templates = Templates::load_for_task(&root, None, None, None)?;
        assert_variants::<Scene>(&templates, "scale");
        assert_variants::<Scene>(&templates, "height");
        assert_variants::<Creation>(&templates, "creation");
        assert_variants::<Season>(&templates, "season");
        assert_variants::<TimeOfDay>(&templates, "time");
        assert_variants::<Activity>(&templates, "activity");
        assert_variants::<Expression>(&templates, "expression");
        assert_variants::<Shot>(&templates, "shot");
        assert_variants::<Accessory>(&templates, "accessory");
        assert!(Cast::value_variants() == [Cast::Fixed, Cast::Extras, Cast::Mixed]);
        for section in ["cast.fixed", "cast.extras"] {
            assert!(
                templates
                    .sections
                    .get(section)
                    .is_some_and(|contents| !contents.trim().is_empty()),
                "缺少配角模板段 {section}"
            );
        }
        assert_variants::<Background>(&templates, "background");
        assert_variants::<EditMode>(&templates, "edit");
        for section in [
            "global",
            "character",
            "assets",
            "scale",
            "character.gymnastics",
            "height.override",
            "wardrobe",
            "wardrobe.id",
            "wardrobe.no-pink",
            "wardrobe.reuse",
            "accessory.watch-preserve",
            "accessory.watch-pending",
            "accessory.watch-description",
            "location",
            "cast.names",
        ] {
            assert!(
                templates
                    .sections
                    .get(section)
                    .is_some_and(|contents| !contents.trim().is_empty()),
                "缺少基础模板段 {section}"
            );
        }
        Ok(())
    }
}
