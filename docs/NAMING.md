# 仓库命名规范

翻开仓库时，创作者和读者应能顺手找到小乐的衣柜、玩具屋与校园画稿。这里约定面向人的中文名称，也保留程序、宿主和历史记录需要识别的名字。人物名称见[角色设定](CHARACTER.md)。

## 一、摇摇车英文术语与文件命名（2026-12-25 用户明确）

本项目统一使用 **Kiddie Ride** 作为投币式儿童摇摇车的英文名称。

| 用途 | 标准写法 |
| --- | --- |
| 单数英文名称 | `Kiddie Ride` |
| 复数英文名称 | `Kiddie Rides` |
| 英文技术文件及目录 | `kiddie-ride` 或 `kiddie-rides` |
| 程序变量命名 | `kiddieRide` 或 `kiddie_ride` |
| 类型及类名 | `KiddieRide` |

文件命名示例：

- `kiddie-ride-concept.png`：摇摇车概念图
- `kiddie-ride-side-view.png`：摇摇车侧视图
- `kiddie-ride-mechanism.png`：摇摇车机械结构图
- `kiddie-ride-motor.png`：摇摇车电机素材
- `kiddie-ride-coin-insert.motion3.json`：投币动作
- `kiddie-ride-rocking-loop.motion3.json`：循环摇摆动作
- `kiddie-ride-start.motion3.json`：启动动作
- `kiddie-ride-stop.motion3.json`：停止动作

- **车型变体（2026-12-25 用户明确）**：小汽车款使用 `kiddie-ride-car`，如 `kiddie-ride-car-concept.png`、`kiddie-ride-car-side-view.png`、`kiddie-ride-car-mechanism.png`、`kiddie-ride-car-rocking-loop.motion3.json`；通用前缀仍为 `kiddie-ride`，汽车款文件和资产不得覆盖或改名已有鲸鱼款 `kiddie-ride` 资产；未来车型（小飞机、小火车、小巴士等）在 `kiddie-ride` 前缀下另用清晰变体名。

不得以下列词语代替投币式儿童摇摇车：`rocking horse`、`rocking chair`、`rocking car`、`swing car`、`bumper car`、`carousel`。它们分别对应其他玩具、家具或游乐设施，不是本项目摇摇车的标准名称。

执行要求：

- 读者看到的名称和创作用路径优先用“摇摇车”，相应英文技术标识、运行文件、程序和英文文档沿用 `kiddie-ride` 系列。
- 整理已有错误命名时，同步修复路径引用及动画配置，避免破坏兼容性；历史提交与既有 Release 附件不因更名而重写。
- GitHub 提交说明、README 及发布说明使用简体中文，中文统一称为“摇摇车”；需要英文术语时使用 `Kiddie Ride`／`Kiddie Rides`。
- 本规范只约束命名，不改变已确认的角色形象、摇摇车机械基准或发布历史。

## 二、本次已落实的命名调整

- 原 `assets/design/rocking-ride/` 目录更名为 `assets/design/kiddie-ride/`。
- 结构基准文件更名为 `kiddie-ride-d2-structure-r2.svg` 与其渲染预览 `kiddie-ride-d2-structure-r2.png`；美术资产清单 `assets/design/manifest.json` 与登记说明中的路径已同步；结构基准 ID `RIDE-D2-R2-01` 保留用于追溯，不改变文件内容或审阅结论。
- 手机工作区若仍有 `assets/pixel-v2/rocking-ride-study/` 等旧目录或摇摇车素材文件名，由手机Codex在移交/整理时按本规范更名并修复引用；不在本次桌面正式仓库改动范围内临时移动手机文件。

## 三、通用约定

面向创作者和读者的目录、专业文档、原画分类、索引及文件名优先用简洁、自然的简体中文。可以直接写“角色设定”“美术规范”“制作时间线”“服装”“玩具”“儿童乐园”“校园生活”或“宠物”，让人一眼知道该去哪儿找。新美术资产及配套说明照此命名，现行英文目录与文档随制作逐步迁移。

对照用途保留稳定的技术标识、角色内部 ID、模型参数、代码接口与宿主必需文件名。Live2D、像素桌宠、工具脚本和安装包等依赖兼容性的目录沿用有效路径，英文技术文件可用短横线命名；Python 和类名使用项目已有风格。历史归档、旧安装包、已发布版本及 ZIP 内部路径不必追溯改名。原始参考、生成记录与旧证据遵循其原有保存口径。

正式原画和现行候选尽量直接放在方便浏览的中文主题目录。想找乐园或校园的画，可以从主题直接选图。无需给每张图分配一个文件夹，也避免再套日期、模型、实验批次和制作阶段。原始生成图、历史版本、技术证据及源工程独立归档。版本关系、生成参数、原件与编辑说明登记在对应专业文档及索引里，保证从画稿能找回依据。保留技术兼容所需的英文路径、内部标识及工程层级，目录深度、文件数量和名称长度按实际阅读与维护需要决定。

逐批用 Git 移动，同步修正相对路径、图片、文档、资产清单和工具配置，验证原图入口及受影响工具能找到新位置，保留 Git 历史，不另存重复版本。迁移负责人更新 README 路径，整体作者化布局与展示内容交用户指定的 GPT 主笔。整理随正常制作推进，无需停下创作或另做治理审计。

## 四、宠物猫资产命名（2026-12-25 用户明确）

小乐的两只常驻宠物猫，绘本角色名与现实原型名分开使用：

| 绘本角色 | 现实原型 | 中文项目用名 | 英文资产标识 |
| --- | --- | --- | --- |
| 布丁（Pudding） | 小桔宝 | 布丁 | `pudding` |
| 曲奇（Cookie） | 小狸花 | 曲奇 | `cookie` |

- 两只均为公猫。角色规范、看板、创作目录和素材标题使用“布丁”“曲奇”；已有的内部资产、动画、图层和代码标识沿用 `pudding`、`cookie`。不添加 `cat-` 前缀，不用 `cat-jubao`、`cat-lihua` 或其他自造项目标识。
- “小桔宝”“小狸花”只作为现实参考来源、照片归档说明及溯源使用，不作为项目角色名、资产名、动画名或程序标识。
- 文件命名示例：`pudding-concept.png`、`pudding-three-view.png`、`pudding-idle.motion3.json`、`cookie-groom.motion3.json`、`cookie-cat-tree.png`；本目录的宠物用品如需独立资产，可使用 `pet-` 前缀（例如 `pet-bed.png`），但两只猫各自的角色与动作始终分别带 `pudding`/`cookie`。
- 美术与动画资产须先经用户确认真实毛色、外貌与个体性格；照片未到位时保留待确认，不擅自定稿花纹或性格。
- 以后新建文件不得使用旧工作名；若在本地发现含旧名的未提交素材，先按本规范更名并同步引用再提交，历史提交与既有记录不重写。

## 五、角色品牌与仓库命名（2026-12-25 用户明确）

- 现行角色中文名：**小乐**；英文名：**Xiaole**；GitHub 仓库：**`OrekiDawson/xiaole`**。品牌主题：童年、快乐、好奇心与陪伴。
- 原名“小鲸童（Deepy Boy）”及旧仓库名“deepy-boy”仅用于历史版本、历史提交、归档素材、旧发布记录、原始参考素材、宿主兼容内部文件名与旧链接重定向；不篡改历史。本轮迁移落实见第六节。
- 角色基准 ID（如 `HEAD-ARK55-01`、`CH-PROP-ARK-55-01`）、宠物内部标识（`pudding`、`cookie`）和摇摇车技术标识 `kiddie-ride` 保持稳定。现行创作路径按第三节逐步迁移，历史记录和旧包保留。内部角色 ID、素材包标识与安装路径按宿主兼容性维护。
- 新版经典运动服采用无鲸鱼徽章设计；历史带鲸鱼胸章的正式原画、素材与发行保留，不批量重绘。不将鲸鱼作为品牌或生活世界的统一主题，也不强制所有新资产加入鲸鱼或新标志；如后续采用新原创标志，由用户确认后命名与建立。
- 新版素材包与发布版本使用小乐品牌；旧版本保持原名与原内容。历史发布、标签及下载入口不因仓库更名而改写。

## 六、品牌命名统一迁移落实（2026-12-25）

按用户明确要求继续完成品牌命名迁移；历史发行包、历史记录与原始参考素材保留，不重新生成或重绘美术，不扩充 AGENTS.md。

- **像素桌宠**：项目目录由 `assets/pixel/xiaojingtong-pet/` 迁移为 `assets/pixel/xiaole-pet/`。现行包为 `dist/xiaole.zip`（85,088 B，SHA-256 `3eeda5c4…e77e`；解包 `dist/xiaole/`），`pack.json` 使用 `id: xiaole`、显示名 **小乐 Xiaole**；22 张像素图集与旧 v1.0.0 包逐字节相同，仅重封装身份/显示名与包名。旧 `dist/xiaojingtong.zip`、`dist/xiaojingtong/`（v1.0.0 原始发行，旧 id/显示名）及旧报告/校验/预览保留，不覆盖；旧已安装宠物不自动改名，新包以独立 id 并存。相关构建与校验脚本已改为新目录与 Xiaole 包名。
- **Live2D**：旧 `xiaojingtong-live2d-1.1.0-rc.1.zip`、`xiaojingtong-live2d-1.2.0-rc.1.zip`、对应解包 `packages/xiaojingtong-live2d-*` 在仓库保留原字节与原文件名。旧 Release 与 Tag 已删除。另据宿主兼容性研究重封装 Xiaole 品牌候选 `assets/live2d/dist/xiaole-live2d-1.2.0-rc.1.zip`（722,608 B，SHA-256 `5fa1f3b5…111c`，解包 `packages/xiaole-live2d-1.2.0-rc.1/`）：只改 `character.json.name` 为 **小乐 Xiaole**、`source` 为新仓库 URL，其余 17 个文件与内部模型文件名 `deepy-boy.model3.json`/`.moc3`/`.cdi3.json`/`.4096/` 保留。离线结构检查 PASS；新包未重新做 Windows/Android/AVD 运行验收、未上传 Release，旧包的正式端验收历史不冒充新包结果。
- **设计资产**：现行 `xiaojingtong-plush-whale-idle-01.png/.json` 改名为 `xiaole-plush-whale-idle-01.png/.json`；儿童乐园现行攀爬稿 `whale-park-climbing-original.png/.json`、`whale-park-climbing-gpt-raw.png/.json`、`whale-park-climbing-refined-1584x2816.png` 改名为 `playground-climbing-*`（内容均未改）。原始角色基准参考 `assets/design/baselines/HEAD-ARK55-01/seedream55-xiaojingtong-proof.png` 属原始参考素材，保留原文件名；历史生成记录中的原始输入/输出文件名、旧 Git 分支名与资产 ID（`HEAD-ARK55-01`、`WPARK-*` 等）不盲改。素材清单、文档链接、脚本路径与生成/验证引用已同步到新文件名与像素目录。
- **保留的旧字符串口径**：仅限历史发行包/发行说明、历史验收与生成记录、原始参考素材、旧分支名，以及宿主/工具兼容内部标识（Live2D 内部模型文件名 `deepy-boy.*`、Android 验收器包 `com.oreki.deepyboy.harness`、DSH 内置 `deepy`/`deepy-whale` 等）。现行可展示名称、新包 ID/ZIP 与新增资产使用 Xiaole／小乐；不要为消除历史字样而批量改写记录或强制重命名内部 ID。
