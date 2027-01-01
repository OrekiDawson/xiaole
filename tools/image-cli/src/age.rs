use std::{
    collections::BTreeMap,
    num::{NonZeroU8, NonZeroU16},
    path::{Path, PathBuf},
};

use anyhow::{Context, Result, ensure};
use clap::ValueEnum;
use serde::{Deserialize, Serialize};

use crate::prompt::{Activity, Scene};

#[derive(Clone, Deserialize, Serialize)]
#[serde(untagged)]
pub enum VisualHeight {
    Single(NonZeroU16),
    Range([NonZeroU16; 2]),
}

impl VisualHeight {
    pub fn text(&self) -> Result<String> {
        Ok(match self {
            Self::Single(height) => format!("约 {height}"),
            Self::Range([low, high]) => {
                ensure!(low < high, "视觉身高范围须按升序给出两个不同的值。");
                format!("{low}～{high}")
            }
        })
    }
}

#[derive(Deserialize)]
#[serde(deny_unknown_fields)]
pub struct AgeStage {
    pub label: String,
    template: PathBuf,
    negative_template: Option<PathBuf>,
    barefoot_height: NonZeroU16,
    ordinary_height: VisualHeight,
    children_height: VisualHeight,
    pub identity: Option<StageIdentity>,
    #[serde(default)]
    pub identity_views: BTreeMap<String, StageIdentity>,
    pub wardrobe_registry: Option<PathBuf>,
    pub watch: Option<WatchAssets>,
    #[serde(default)]
    pub primary_school_rules: bool,
    #[serde(default)]
    pub contexts: BTreeMap<String, Vec<String>>,
    #[serde(default)]
    pub activities: BTreeMap<String, Vec<String>>,
    school_grades: Option<[NonZeroU8; 2]>,
    pioneer_scarf: Option<PioneerScarf>,
}

#[derive(Clone, Copy, Deserialize, Serialize, ValueEnum, PartialEq, Eq)]
#[serde(rename_all = "kebab-case")]
pub enum PioneerStatus {
    NotJoined,
    Member,
    Left,
}

#[derive(Clone, Copy, Default)]
pub struct SchoolContext {
    pub grade: Option<NonZeroU8>,
    pub pioneer_status: Option<PioneerStatus>,
}

#[derive(Deserialize)]
#[serde(deny_unknown_fields)]
struct PioneerScarf {
    template: PathBuf,
    last_grade: NonZeroU8,
    leaving_ceremony_grade: Option<NonZeroU8>,
}

#[derive(Clone, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct CoCharacter {
    pub age_stage: String,
    pub placement: String,
    pub action: String,
    pub identity_view: Option<String>,
    pub visual_height: Option<NonZeroU16>,
    pub wardrobe_id: Option<String>,
    pub school_grade: Option<NonZeroU8>,
    pub pioneer_status: Option<PioneerStatus>,
    #[serde(default)]
    pub activities: Vec<Activity>,
}

impl CoCharacter {
    pub fn parse(value: &str) -> Result<Self, String> {
        serde_json::from_str(value).map_err(|error| error.to_string())
    }
}

#[derive(Clone, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct StageIdentity {
    pub path: PathBuf,
    pub sha256: String,
    pub asset_id: String,
    #[serde(default)]
    pub accepted: bool,
}

#[derive(Deserialize)]
#[serde(deny_unknown_fields)]
pub struct WatchAssets {
    pub prop: String,
    pub wearing: String,
}

pub struct SelectedStage<'a> {
    pub id: &'a str,
    pub config: &'a AgeStage,
    pub identity: Option<&'a StageIdentity>,
    pub text: String,
    pub negative: Option<String>,
    pub height: String,
    pub standard_height: bool,
    pub binding: Option<&'a CoCharacter>,
    pub school: SchoolContext,
    pub wears_pioneer_scarf: bool,
}

impl AgeStage {
    fn scarf_template(
        &self,
        id: &str,
        school: SchoolContext,
        activities: &[Activity],
    ) -> Result<Option<&Path>> {
        let Some(grade) = school.grade else {
            return Ok(None);
        };
        ensure!(
            self.school_grades
                .is_some_and(|[first, last]| (first..=last).contains(&grade)),
            "角色阶段 {id} 不适用 {grade} 年级。"
        );
        let Some(rule) = &self.pioneer_scarf else {
            return Ok(None);
        };
        let permitted_activity = if activities.contains(&Activity::PioneerLeavingCeremony) {
            rule.leaving_ceremony_grade == Some(grade)
        } else {
            activities.contains(&Activity::PioneerActivity)
        };
        Ok((grade <= rule.last_grade
            && school.pioneer_status == Some(PioneerStatus::Member)
            && permitted_activity)
            .then_some(rule.template.as_path()))
    }

    pub fn select<'a>(
        &'a self,
        id: &'a str,
        root: &Path,
        scene: Scene,
        standard_height: bool,
        override_height: Option<NonZeroU16>,
        identity_view: Option<&str>,
        designing: bool,
        contexts: &[String],
        activities: &[Activity],
        binding: Option<&'a CoCharacter>,
        school: SchoolContext,
    ) -> Result<SelectedStage<'a>> {
        ensure!(
            !self.label.trim().is_empty() && !self.label.contains(['\r', '\n']),
            "角色阶段 {id} 须有非空的单行名称。"
        );
        let height = if standard_height {
            ensure!(
                override_height.is_none_or(|height| height == self.barefoot_height),
                "正式原画及全阶段同框须采用 {id} 的标准赤足身高。"
            );
            self.barefoot_height.to_string()
        } else {
            let default_height = match scene {
                Scene::Ordinary => &self.ordinary_height,
                Scene::Children => &self.children_height,
            };
            let height = default_height.text()?;
            override_height.map_or(height, |value| format!("约 {value}"))
        };
        let identity = if designing {
            ensure!(
                identity_view.is_none(),
                "初始角色设计不使用正式身份机位参数。"
            );
            None
        } else if let Some(view) = identity_view {
            Some(
                self.identity_views
                    .get(view)
                    .with_context(|| format!("角色阶段 {id} 未登记正式身份机位 {view}。"))?,
            )
        } else {
            Some(self.identity.as_ref().with_context(|| {
                format!("角色阶段 {id} 尚无正式身份参考。初始设计须显式指定 character-design 和 design= 参考。")
            })?)
        };
        if let Some(reference) = identity {
            ensure!(reference.accepted, "角色阶段 {id} 的身份参考尚未验收。");
        }
        let active = contexts
            .iter()
            .map(|context| {
                self.contexts
                    .get(context)
                    .with_context(|| format!("角色阶段 {id} 未登记场景条件 {context}。"))
            })
            .collect::<Result<Vec<_>>>()?;
        let mut text = read_template(root, &self.template)?;
        let activity_sections = activities.iter().filter_map(|activity| {
            let name = activity.to_possible_value()?;
            self.activities.get(name.get_name())
        });
        for section in active.into_iter().chain(activity_sections).flatten() {
            if !text.lines().any(|line| line == section) {
                text.push('\n');
                text.push_str(section);
            }
        }
        let scarf_template = self.scarf_template(id, school, activities)?;
        if let Some(path) = scarf_template {
            text.push('\n');
            text.push_str(&read_template(root, path)?);
        }
        let negative = self
            .negative_template
            .as_deref()
            .map(|path| read_template(root, path))
            .transpose()?;
        Ok(SelectedStage {
            id,
            config: self,
            identity,
            text,
            negative,
            height,
            standard_height,
            binding,
            school,
            wears_pioneer_scarf: scarf_template.is_some(),
        })
    }
}

impl SelectedStage<'_> {
    pub fn barefoot_height(&self) -> NonZeroU16 {
        self.config.barefoot_height
    }
}

fn read_template(root: &Path, path: &Path) -> Result<String> {
    let text = xiaole_text::Text::read(&root.join(path))
        .with_context(|| format!("无法读取角色阶段模板 {}。", path.display()))?
        .content;
    let text = text.trim_start_matches('\u{feff}').trim();
    ensure!(
        !text.is_empty(),
        "角色阶段模板 {} 不能为空。",
        path.display()
    );
    Ok(text.to_owned())
}
