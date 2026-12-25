# 小鲸童 Live2D · 验收口径与操作清单

依据为 DSH Go v2.3.3 的 Live2D 文档与舞台源码，以及现有客户端实跑记录。视觉与角色标准见 [美术规范](../ART-STYLE.md)，Windows 舞台的已知问题见 [只读定位记录](WINDOWS-STAGE-NULLCHECK-2026-12-25.md)。

**当前实测。** Android x86_64 单页验收器已加载候选并观察到动作。Windows 正式 DSH Go 2.3.0+12230019 对 v1.1.0-rc.1 和 v1.2.0-rc.1 均可导入、切换伙伴并恢复原伙伴，舞台显示仍失败，正式舞台动作未测。实体 Android 正式客户端尚未实跑。详见 [v1.2.0 Windows 复验](../../evidence/live2d-windows-2026-12-25/recheck-v1.2.0/README.md) 与下方分层记录。

## 从绘本原画到舞台

**原画与分层。** 抱鲸鱼候选展示当前水粉笔触、服饰和道具。19 张透明层保留原画像素，眼睛、手、袖子和玩偶可分别编辑。角色身份由 [HEAD-ARK55-01](../../assets/design/baselines/HEAD-ARK55-01/README.md) 定义。[抱鲸鱼高清原画](../../assets/design/character-proposals/2026-12-25-plush-whale-idle/xiaole-plush-whale-idle-01.png) · [图层示例与清单](https://github.com/OrekiDawson/deepy-boy/blob/5f9a0c4711bf71e6cb98d3bcf13d07620c4d07ca/assets/design/character-proposals/2026-12-25-plush-whale-idle/layers-v1/README.md)

**动作预演。** 抱鲸速览里的眨眼、抚摸和轻抱来自绘本图层动画，供检查节奏、关节与接触。绑定与客户端验收另行记录。[查看 12 秒无声速览](https://github.com/OrekiDawson/deepy-boy/blob/c7c71342c869cc2f479ff60c1667e6da9601ecb9/assets/design/character-proposals/2026-12-25-plush-whale-idle/actions-v4/review/library-showreel.gif)

**绑定候选与模拟器截图。** v1.2.0-rc.1 沿用早期绑定底稿，截图展示该候选的困倦点头过程。上方控制栏与下方按钮属于 Android x86_64 单页验收器。截图保留原测试界面，用于识别验收环境和观察表情变化。新版绘本角色效果看原画与预演。[可编辑绑定工程](../../source/live2d/mochi-project-1.2/README.md) · [候选动作证据](../../evidence/live2d-motion-pack-2026-12-25/README.md)

[![Android x86_64 单页验收器里的困倦点头，早期绑定候选](../../evidence/live2d-motion-pack-2026-12-25/07-sleepy_nod.png)](../../evidence/live2d-motion-pack-2026-12-25/07-sleepy_nod.png)

## 1. 包与共存

- 手机上（2.3.3）已有鲸娘，说明既有官方 runtime 在位；作者包**只放 `character/`**（`.model3.json`、`.moc3`、贴图、可选 exp3/motion3/physics3/pose3、`character.json`、可选 `adapter.json`），**不要带 runtime/SDK/PSD/工程/密钥/日志**。
- 验收**不要移除用户现用素材**。添加新伙伴后内置鲸娘可能进 shelf；仍应能在「更多 → 伙伴」切回。切回后确认鲸娘可正常显示，再切回小鲸童。
- 故障时不要把内置鲸娘或任何第三方模型当作小鲸童素材/交付物。

## 2. 免联网验收（不触发 AI 自动适配）

1. 导入前，在当前伙伴 **更多 → 适配这个模型** 中先关闭「导入新模型时自动适配」。
2. 导入**完整作者配置**的候选包：建议 18 个标准参数齐备、`zones` 用模型实际几何、`emotions` 写可见脸部增量、无尾巴就不要写 tail-like 参数、有 `adapter.json` 时 `moc` 必须是该次 `.moc3` 的 SHA-256。
3. 不点「适配 / 让 AI 适配」；正常情况下不应出现适配卡、不应发生模型外发或计费。
4. 若仍出现联网/适配提示，停止并记录实际界面与 App 版本；不要盲点同意。

## 3. 真实可触发项（验收需观察并分别记录）

- **18 个标准参数**：舞台每帧驱动呼吸、眨眼、视线、头部、口型等；不是只让模型静止显示。
- **头/脸/身体点按**（内置反应）：`head → happy + nodSmall`、`face → shy + recoil`、`body → surprised + duck`（实际以模型 `zones`/默认分区及最终观察为准）。
- **头部拖动**：摸头；**按住约 650ms**：抱抱；**1.1 秒内三连戳**：tickle 等互动；记录实际看到的表情/动作。
- **自动行为**：眨眼、呼吸、目光/视线、mood（`idle/listening/thinking/speaking/sleeping`）、说话时口型、待机小动作。
- **模型自带的 `.exp3.json` / `.motion3.json`**：只在「动作和表情 → 试一下」逐条试播，或经 AI 标记触发（若适用）；不要假设它们会随宿主状态自动播放。
- 七种设计姿态**不会**按宿主状态自动播放；11 态映射只属于悬浮 FLOAT 态，不是伙伴小屋舞台的行为。`wave` 之类动作需作者/模型实际提供并可见。
- 区分：舞台标准参数驱动的变化（转头/眨眼/口型/呼吸） vs 仅模型自带动作资源 vs 仅 AI 适配表配置；不得把加载成功/名字像表情当作可见效果证明。

## 4. 失败与 detail（记录 App 实际提示）

已知类别：缺 `.model3.json`（如「包里没有找到 Live2D 模型」）、缺 runtime（「这个包只有角色，手机上还没有运行库」）、旧 Cubism 2 `.moc`/`model.json`、包太大（>400MB 或 >4000 文件）、素材包 runtime 摘要不匹配、素材包路径/扩展名不允许、stage 失败、moc 版本过新（>6）等。

源码观察：在已有健康角色时，从「添加伙伴」导入坏包，**错误可能不显示在 stage 页**；验收必须同时核对当前角色及角色列表是否被替换/保留，不能只看成功弹窗或错误弹窗。出现失败时保留 App 实际文案/detail 与界面截图，记为 FAIL 或 BLOCKED；不要自行清理用户现有素材。

手机/桌面 App 自身界面由持有 GUI 的验收人观察；听雨不直接操作 DSH Go 自身界面（此前经用户同意的桌面自动化也因窗口无法前台、无授权而被阻塞）。2026-12-25 电脑 Codex 已在 Oreki-Desktop 的 Windows 正式 DSH Go 2.3.0+12230019 上实跑，并将截图交听雨核对归档；Android 正式客户端与其余交互项仍待有 GUI 的验收人执行。Android 单页面验收器已实测（见 §5）。

## 5. 验收层级（必须分开写）

| 层级 | 状态 | 说明 |
|---|---|---|
| 离线结构校验（`tests/live2d/pack_check.py`） | **PASS（候选 `ca317cea…c8cc`）** | 11 文件、无 runtime、moc3 v6、4096×1024 PNG、3 exp3、3 独立动作 group；只证明结构合规，不代表可加载 |
| 最终候选实际 Core 加载 + 参数变形/动作 | **PASS（扶摇自测 + 听雨 AVD 复现加载/渲染）** | Core 6.0.1；AVD ready 报 50 网格/20 参数/3 表情/3 动作；疏影双网格 smoke 仍只是工具链验证，不是交付 |
| Android x86_64 单页面验收器（扶摇实现最终验收版；听雨在 WHPX AVD 加 ADB 实测） | **PASS（仅单页；2026-12-25）** | 最终 APK SHA `c38c2118…e9e1`；候选 `ca317cea…c8cc`；已完成安装/导入/渲染/5 mood/11 emotion/11 action 命令/3+3 native/自动呼吸眨眼与口型采样，并在测试后关 AVD。证据 `AVD-ACCEPTANCE-2026-12-25.md`、`evidence/live2d-avd-2026-12-25/`；runtime/APK 仅本地。单页通过 ≠ 正式客户端通过 |
| DSH Go 正式客户端导入（Android） | NOT RUN | 需有 GUI 的验收人按本节步骤实际观察并记录版本/提示/显示/互动/切回鲸娘 |
| DSH Go 桌面客户端（2.3.0+12230019，Windows 11 10.0.26300） | **FAIL（导入/切换 PASS；舞台 FAIL）** | 2026-12-25 实跑：「她 → 伙伴 → 添加伙伴 → 导入素材包」导入 `v1.1.0-rc.1` ZIP 成功并自动选中「小鲸童 Deepy Boy」；手动切回鲸鱼娘、再切小鲸童、最终恢复鲸鱼娘通过，候选留在列表。舞台显示 FAIL：导入前鲸鱼娘、导入后小鲸童均报「角色加载失败（Null check operator used on a null value），试试重新导入素材包。」，重试仍失败；表情、动作、触摸、取景 NOT RUN。证据：[Windows 验收 README](../../evidence/live2d-windows-2026-12-25/README.md) 与同目录 8 张截图。 |
| 发布到独立 Live2D Release | **历史预发布 `v1.1.0-rc.1`（非稳定版，Release 与 Tag 已删除）** | 仓库保留候选包与源工程。当时仅预发布候选，Windows 舞台验收仍为 FAIL。 |

**任何一层通过都不能替代另一层；未实测不写 PASS。**

## 6. v1.2.0-rc.1 动作/表情扩充候选（2026-12-25，tftok4）

此候选只在 v1.1.0-rc.1 既有模型/绑定上增加 3 个原生表情与 4 个原生动作（见 `evidence/live2d-motion-pack-2026-12-25/README.md`）；旧候选资产在仓库保留。

| 层级 | 状态 | 说明 |
| --- | --- | --- |
| 离线结构（`tests/live2d/pack_check.py`） | **PASS** | 新 ZIP 722,337 B、SHA-256 `973a4247…17c8c8`；18 个 character 文件、6 表情/7 动作、MOC3 v6、4096×1024 贴图、无 runtime。 |
| Cubism Core 6.0.1 离线（`tests/live2d/motion_pack_check.cjs`） | **PASS** | 50 drawables/20 参数；7 个新动作/表情均非零顶点位移，7 动作全时长按 fps 采样不越界，两个循环首尾参数差 0；旧资源仍有效。非 GPU/正式客户端。 |
| Android x86_64 单页验收器（复用官方舞台代码） | **PASS（仅新增 native 动作/表情）** | WHPX AVD/Android14/x86_64；导入最终 ZIP 后 ready 列 6 表情/7 动作（50 drawables、20 参数）；听雨实看并记录 `soft_smile`、`drowsy`、`singing_joy`、`curious_glance`、`cozy_idle`、`sleepy_nod`、`hum_soft` 的真实触发/可见变化。`cozy_idle` 全闭眼瞬间只有 Core 曲线与回收中段截图，未写全闭实帧；口型太小已修订重测。 |
| Windows 正式客户端（2.3.0+12230019） | **导入、名单切换及恢复 PASS；舞台显示 FAIL** | 已用 v1.2.0-rc.1 复验（`tn9m60`）：活动伙伴变为「小鲸童 Deepy Boy」，v1.1.0 与 v1.2.0 两候选均在 shelf；内置鲸鱼娘及小鲸童舞台仍报空值错误，重试同样失败；正式舞台的状态联动、动作与表情均 NOT RUN。切回鲸鱼娘后活动包恢复 PASS，但其舞台仍同错。[Windows 复验证据](../../evidence/live2d-windows-2026-12-25/recheck-v1.2.0/README.md) |
| 实体 Android 正式客户端 | **NOT RUN（v1.2.0）** | 竖屏取景、触摸、切换、资源表现和恢复原伙伴待实跑；按 [移动端适配](#7-移动端适配) 逐项记录。官方 v2.3.3 APK 仅 `arm64-v8a`，当前 x86_64 AVD 安装返回 `INSTALL_FAILED_NO_MATCHING_ABIS`；m9k8v 手机 Agent 无 DSH Go 自身界面 GUI 权限，需持 GUI 的真机验收人。 |
| AVD 单页验收器（当前 1.0.2-avd-harness；`tn9m60` 复跑） | **PASS（仅单页测试）** | 清数据冷启动导入 18 文件/864,394 B，ready 4,412 ms、6 表情/7 动作、50 drawables/20 参数；听雨实看新 3 表情、4 动作与 mood 命令响应。后期自适应 `quality` 降至 0.5（软件渲染），`cozy_idle` 仅捕到眼睑回收中段、未捕全闭。见 [AVD 复跑记录](../../evidence/live2d-avd-recheck-2026-12-25/README.md)。不替代正式客户端。 |
| 发布 | **历史 Pre-release `v1.2.0-rc.1`（Release 与 Tag 已删除）** | 2026-12-25（tfwzu8）：附件 `xiaojingtong-live2d-1.2.0-rc.1.zip` 722,337 B、SHA-256 `973a4247…17c8c8`；旧 `v1.1.0-rc.1` 与像素 `v1.0.0` 保留，不覆盖；正式稳定版未发布。见 [RELEASE-LIVE2D-v1.2.0-rc.1.md](../releases/RELEASE-LIVE2D-v1.2.0-rc.1.md) 与 [assets/live2d/README.md](../../assets/live2d/README.md)。 |

边界：无音频文件、真实歌声或口型音轨同步、道具/摇摇车绑定或新增分层；审美仍待用户确认。新增动作都是模型自带资源，在「试一下」/native 按钮下显示，不假设宿主自动循环。

## 7. 移动端适配

移动端和桌面端使用同一套角色美术与可编辑源工程。新模型或动作进入制作时即在手机竖屏比例下校样，按当前可用资产逐项验证。

2026-12-25 补充（台式机 DeepSeek，`tci81a`）：在现有 Android x86_64 单页验收器 1.0.2 上对 `v1.2.0-rc.1` 补测：720×1280 的七个原生动作极位与六个原生表情可见且未裁切；连续切换七个动作、六个表情后回到待机；`cozy_idle` 与 `hum_soft` 各连续循环 150 秒，内存与帧率采样平稳；`wm size` 覆盖的 1200×1920、1920×1200 平板竖横屏下，待机与挥手、伸展、专注平板均全身入画；摸头拖动、脸部三连戳、约 900 毫秒长按分别收到 `pat`、`tease`、`hug` 并有可见反馈。详见 [移动端取景、动作极位与触摸补充验收](../../evidence/live2d-mobile-matrix-2026-12-25/README.md)。仍是独立单页测试环境，不改变正式 Android 客户端 NOT RUN、Windows 正式舞台 FAIL 与候选的历史归档状态。

### 舞台与触摸

- 以正式客户端「伙伴小屋」实际可用的舞台区域为准，记录有效尺寸和被界面遮挡的区域。用等比缩放和位置调整保证全身在画面内，脸、鲸鱼徽章、鞋袜及主要接触细节清晰。兼顾横屏、平板与桌面尺寸，避免按单一屏幕硬编码。
- 实看待机和当前交付动作的起始、位移极值、接触与收势。对唱歌、拍手、踏步、蹦跳、玩具互动和摇摇车分别观察手脚、脸部与道具是否被意外裁切。尚未进入候选包的动作标为未测试，原画、分层和预演可用于预先校样。
- 依据本节之前列出的正式客户端交互入口核对触摸。实测头、脸、身体区域的有效命中和可见反馈，同时点按边界与附近常用界面操作，检查区域过小、误触及交互冲突。长按、拖动或连续点按只按目标版本所支持、且能实跑的入口记录。改动限于现有宿主支持的布局、角色包和区域配置。

### 运行资源与稳定性

- 记录候选包大小、图集尺寸与数量、模型复杂度和动作资源体积。保留原始高清资产与可编辑源工程。若调整运行贴图、图集或动作资源，在相同舞台与机型上对照优化前后，检查脸部表情、服饰和纸面笔触的可读性。
- 记录首次加载、待机时长、循环试播、连续切换动作、应用切至后台后返回的实测表现。解释能观察到的卡顿、黑屏、输入失效和重新加载情况。可测时记录内存与帧率，同时注明采样工具、方法和实际时长。

### 环境与放行

1. 台式机 Android x86_64 模拟器用于快速验证取景与运行资源。报告注明测试对象是独立舞台还是正式 App，并分别保存证据。
2. 实体 Android 手机使用正式 DSH Go 客户端做最终验收。逐项记录候选标识和校验值、客户端与系统版本、机型、方向、实际可用舞台、触发入口、证据和结果。候选发生影响运行的变更后，复验受影响项。
3. 各环境独立标记通过、失败、阻塞或未测试。模拟器、单页验收器及桌面正式客户端的结果各自有效。实体手机的正式适配结论以该设备实跑证据为准，其他平台同样按实际环境报告。
