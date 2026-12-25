# 小鲸童 Live2D · 验收口径与操作清单

依据：DSH Go v2.3.3 官方 `docs/live2d/README.md`、`stage.js` 源码（v2.3.0 的 stage.js/float.js 与 v2.3.3 逐字节相同）及疏影的技术研究 `research/live2d-stage-validation.md`、`research/live2d-interaction-matrix.md`（m9k8v 侧文件；本文为其中与验收相关要点的摘要，最终以原文/源码为准）。**状态：Android x86_64 单页面验收器已由听雨在 WHPX 加速 AVD 上实测 PASS（仅测试环境），报告见 [`AVD-ACCEPTANCE-2026-12-25.md`](AVD-ACCEPTANCE-2026-12-25.md)；Windows 正式 DSH Go 2.3.0+12230019 已于 2026-12-25 实跑：ZIP 导入、名单手动往返切换与恢复鲸鱼娘 PASS，舞台显示 FAIL（导入前鲸鱼娘与导入后小鲸童均报 Null check 错误），表情/动作 NOT RUN；Android 正式客户端仍 NOT RUN。详见 §5 与 [Windows 验收记录](../../evidence/live2d-windows-2026-12-25/README.md)。**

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
| 发布到独立 Live2D Release | **已发布预发布 `v1.1.0-rc.1`（非稳定版）** | 候选包与源工程已发布为 Pre-release；Windows 舞台 FAIL 未解决前不升正式稳定版，不覆盖附属像素 Release |

**任何一层通过都不能替代另一层；未实测不写 PASS。**

## 6. v1.2.0-rc.1 动作/表情扩充候选（2026-12-25，tftok4）

此候选只在 v1.1.0-rc.1 既有模型/绑定上增加 3 个原生表情与 4 个原生动作（见 `evidence/live2d-motion-pack-2026-12-25/README.md`）；旧候选资产与发布不覆盖。

| 层级 | 状态 | 说明 |
| --- | --- | --- |
| 离线结构（`tests/live2d/pack_check.py`） | **PASS** | 新 ZIP 722,337 B、SHA-256 `973a4247…17c8c8`；18 个 character 文件、6 表情/7 动作、MOC3 v6、4096×1024 贴图、无 runtime。 |
| Cubism Core 6.0.1 离线（`tests/live2d/motion_pack_check.cjs`） | **PASS** | 50 drawables/20 参数；7 个新动作/表情均非零顶点位移，7 动作全时长按 fps 采样不越界，两个循环首尾参数差 0；旧资源仍有效。非 GPU/正式客户端。 |
| Android x86_64 单页验收器（复用官方舞台代码） | **PASS（仅新增 native 动作/表情）** | WHPX AVD/Android14/x86_64；导入最终 ZIP 后 ready 列 6 表情/7 动作（50 drawables、20 参数）；听雨实看并记录 `soft_smile`、`drowsy`、`singing_joy`、`curious_glance`、`cozy_idle`、`sleepy_nod`、`hum_soft` 的真实触发/可见变化。`cozy_idle` 全闭眼瞬间只有 Core 曲线与回收中段截图，未写全闭实帧；口型太小已修订重测。 |
| DSH Go 正式客户端 · Windows（2.3.0+12230019，v1.2.0-rc.1） | **FAIL（导入/名单恢复 PASS；舞台 FAIL）** | 2026-12-25 实跑（`tn9m60`）：导入新 ZIP PASS，活动伙伴为「小鲸童 Deepy Boy」，v1.1.0 与 v1.2.0 两候选均在 shelf；舞台仍报「角色加载失败（Null check operator used on a null value）」，重试同样失败；状态联动、动作、表情 NOT RUN；切回鲸鱼娘后活动包恢复 PASS，但其舞台仍报同错。证据：[Windows v1.2.0 复验](../../evidence/live2d-windows-2026-12-25/recheck-v1.2.0/README.md)。 |
| DSH Go 正式客户端 · Android | **NOT RUN** | 官方 v2.3.3 APK 仅 `arm64-v8a`，当前 x86_64 AVD 安装返回 `INSTALL_FAILED_NO_MATCHING_ABIS`；m9k8v 手机 Agent 无 DSH Go 自身界面 GUI 权限，需持 GUI 的真机验收人。 |
| AVD 单页验收器（当前 1.0.2-avd-harness；`tn9m60` 复跑） | **PASS（仅单页测试）** | 清数据冷启动导入 18 文件/864,394 B，ready 4,412 ms、6 表情/7 动作、50 drawables/20 参数；听雨实看新 3 表情、4 动作与 mood 命令响应。后期自适应 `quality` 降至 0.5（软件渲染），`cozy_idle` 仅捕到眼睑回收中段、未捕全闭。见 [AVD 复跑记录](../../evidence/live2d-avd-recheck-2026-12-25/README.md)。不替代正式客户端。 |
| 发布 | **未新建 Release/Tag** | 仅新候选包/源/证据归档在 master；不更改 v1.1.0-rc.1 预发布资产，不写正式稳定版。 |

边界：无音频文件、真实歌声或口型音轨同步、道具/摇摇车绑定或新增分层；审美仍待用户确认。新增动作都是模型自带资源，在「试一下」/native 按钮下显示，不假设宿主自动循环。
