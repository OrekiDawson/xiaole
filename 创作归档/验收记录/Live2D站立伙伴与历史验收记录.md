# Live2D 站立伙伴与历史验收记录

Live2D 制作与正式客户端验收暂缓，恢复时间由用户决定。恢复后目标仍为 DSH Go 的自然站立伙伴，见[任务书](../../../任务书.md)与[恢复后的站立伙伴验收要求](Live2D验收口径与操作清单.md)。下列候选、分工及测试结论记录小鲸童旧版，不能作为新版站立伙伴的通过证据。

> 目标更正（2026-12-25）：最终目标是能在 **DSH Go 伙伴小屋** 加载并替换舞台上鲸鱼娘的原创小男孩 Live2D 伙伴。此前发布的 `xiaojingtong.zip` 是**附属像素桌宠**，只能从「设置 → 宠物」导入，不能进入伙伴小屋，不再是主交付目标。
>
> **发布状态（2026-12-25，已回读）**：v1.2.0-rc.1、v1.1.0-rc.1 与像素 v1.0.0 均只保留仓库历史、候选包和验收记录，GitHub Release 与 Tag 已按用户要求删除，不再作为当前预发布或下载入口。历史记录见[发布说明](../发行记录/Live2D-v1.2.0-rc.1-发行说明.md)和[资源索引](../../../动画/Live2D/README.md)。Windows 正式舞台仍 FAIL，Android 正式客户端仍 NOT RUN。

## v1.1.0-rc.1 的正式客户端实跑结论（2026-12-25；已被下方 v1.2 动作/表情候选补充，旧包保留）

**已产出原创小鲸童 Live2D 候选包，档案在 `动画/Live2D/`。`v1.1.0-rc.1` 曾作为预发布候选，现仅保留仓库归档，GitHub Release 与 Tag 已删除。** 候选通过离线静态检查、Cubism Core 6.0.1 参数/顶点验证，并在启用 WHPX 的 Android x86_64 AVD 单页面验收器中完成真实加载、渲染、表情、动作和口型测试。**Windows 正式 DSH Go 2.3.0+12230019 已于 2026-12-25 实跑：ZIP 导入成功、小鲸童自动选中，手动往返切换并恢复鲸鱼娘通过，候选保留在列表；但导入前鲸鱼娘与导入后小鲸童均显示「角色加载失败（Null check operator used on a null value），试试重新导入素材包。」，小鲸童重试仍失败，舞台显示 FAIL，表情与动作 NOT RUN。** 验收证据见 [Windows 正式客户端验收记录](../../../source/live2d/验收记录/live2d-windows-2026-12-25/README.md)、`Live2D-安卓模拟器验收-2026-12-25.md` 与 [v1.1.0-rc.1 历史发行说明](../发行记录/Live2D-v1.1.0-rc.1-发行说明.md)。不会用 SVG、GIF、PNG 序列或像素桌宠包冒充 Live2D。

## 动作与表情扩充候选 v1.2.0-rc.1（2026-12-25，tftok4 制作；历史预发布记录）

当时按阶段任务书开展 Live2D 核心制作，在 v1.1.0-rc.1 的 Mochi 源工程上以既有 20 个参数新增 **3 个原生表情**（`soft_smile` 柔和微笑、`drowsy` 困倦、`singing_joy` 开心哼唱）与 **4 个原生动作**（`cozy_idle` 自然待机含呼吸/双眨眼/轻摇、`curious_glance` 好奇左右张望、`sleepy_nod` 困倦点头、`hum_soft` 无声哼唱口型与轻摇）。原 50 drawables、20 参数、MOC3、贴图、3 旧表情与 3 旧动作逐字节保留，仅 model3 增加引用。候选 ZIP `动画/Live2D/dist/xiaojingtong-live2d-1.2.0-rc.1.zip`，722,337 B、SHA-256 `973a4247223a6b6abd9fe97da08e2615de6f0bc6aed6f6392c839f9f0417c8c8`；不覆盖旧 v1.1.0-rc.1。证据见 [source/live2d/验收记录/live2d-motion-pack-2026-12-25/README.md](../../../source/live2d/验收记录/live2d-motion-pack-2026-12-25/README.md)、[core-runtime-report.json](../../../source/live2d/验收记录/live2d-motion-pack-2026-12-25/core-runtime-report.json) 与同目录 AVD 实截图。

- **PASS（离线结构）**：`tests/live2d/pack_check.py` 对 v1.2.0-rc.1 ZIP：18 文件、6 表情/7 动作、MOC3 v6、4096×1024 贴图、无自带 runtime。
- **PASS（Cubism Core 6.0.1 离线）**：`tests/live2d/motion_pack_check.cjs` 读取 MOC3；50 drawables/20 参数，7 动作全时长 30fps 采样与 6 表情均不越界、顶点位移非零，新动作闭环 0。Core 数值不是 GPU/客户端验收。
- **PASS（Android x86_64 单页验收器，仅真实 WebView/官方舞台代码）**：在 WHPX AVD（Android14/API34/x86_64, 720×1280, 验收器 1.0.1-avd-harness）清数据后导入最终 ZIP，实际 ready 显示 6 表情/7 动作、50 drawables/20 参数；用验收器 native 按钮触发 `soft_smile`、`drowsy`、`singing_joy` 与 `curious_glance`、`cozy_idle`、`sleepy_nod`、`hum_soft`，日志 status 到 model 表情/native 动作；听雨实看截图确认微笑、半闭困倦、可见张口、转头、困倦点头和哼唱口型/轻摇变化。首轮口型0.22/0.26太小，提高到0.55/0.58后重导重测。`cozy_idle` 的静态截图为眨眼回收中段，未捕到全闭瞬间（Core 曲线有0.06闭眼保持）；不写成全闭实帧已见。测试后关闭 AVD。
- **Windows 正式客户端复验（tn9m60，2026-12-25）**：同一原生 DSH Go `2.3.0+12230019` 重新导入 v1.2.0-rc.1 ZIP **PASS**，活动伙伴变为「小鲸童 Deepy Boy」；shelf 中同时保留 v1.1.0-rc.1（`617cff…`）与 v1.2.0-rc.1（`6b6d3b…`）两个候选，内置鲸鱼娘仍在。舞台仍显示「角色加载失败（Null check operator used on a null value），试试重新导入素材包。」，点「重试」后同样报错，小鲸童舞台 **FAIL**；状态联动、动作、表情 **NOT RUN**。在「她」页把鲸鱼娘「请她进小屋」后活动包恢复为内置伙伴（名单恢复 **PASS**），她的舞台仍同样报错。证据：[Windows v1.2.0-rc.1 复验记录](../../../source/live2d/验收记录/live2d-windows-2026-12-25/recheck-v1.2.0/README.md)。
- **Android 正式客户端仍 NOT RUN**：官方 Android v2.3.3 APK 只含 `arm64-v8a`，当前 x86_64 AVD 安装返回 `INSTALL_FAILED_NO_MATCHING_ABIS`；手机 m9k8v 的 Agent 无 DSH Go 自身界面点按/截图权限，需持 GUI 验收人在真机补跑。本轮用当前 AVD 单页验收器复跑新包，加载、6 表情/7 动作、mood 命令通过，仅属单页测试环境，见 [AVD 复跑记录](../../../source/live2d/验收记录/live2d-avd-recheck-2026-12-25/README.md)；**不能替代正式客户端**。
- 边界：无音频文件、真实发声/口型对轨、道具/摇摇车绑定或新分层；审美仍待用户/美术监看确认。**2026-12-25 曾随 tfwzu8 发布 `v1.2.0-rc.1` Pre-release，现已删除 Release 与 Tag，仅保留候选包和验收记录。**

### 移动端取景、动作极位与触摸补充（2026-12-25，tci81a）

台式机 DeepSeek 在现有 Android x86_64 单页验收器 1.0.2 上复验 `v1.2.0-rc.1`：720×1280 下七个原生动作极位与六个原生表情可见且未裁切；连续切换七个动作和六个表情后回到待机；`cozy_idle` 与 `hum_soft` 各连续循环 150 秒，20 条 PSS/帧率采样稳定；`wm size` 覆盖的 1200×1920 竖屏与 1920×1200 横屏下，待机及挥手、伸展、专注平板均全身入画；摸头拖动、脸部三连戳、约 900 毫秒长按分别收到 `pat`、`tease`、`hug` 并有可见反馈。详见 [移动端取景、动作极位与触摸补充验收](../../../source/live2d/验收记录/live2d-mobile-matrix-2026-12-25/README.md)。仅独立单页验收器与逻辑尺寸覆盖，不改变 Windows 正式舞台 FAIL、Android 正式客户端 NOT RUN 及历史归档状态。

## 分工（用户 2026-12-25 指定）

| 成员 | 职责 | 当前状态 |
|---|---|---|
| 疏影（DeepSeek，m9k8v） | 技术研究：伙伴小屋加载/导入机制、格式参数/动作/表情/交互要求、现有工具可行性；同步结论 | 已交官方机制调研；报告在手机 Node 环境实测 Mochi Maker 0.1.1 CLI 可导出一个 1 mesh/0 参数的 `.moc3` 技术试样并被 Cubism Core 6.0.1 加载；**该试样不是角色，也未通过 DSH Go stage** |
| 流萤（GPT，m9k8v） | 角色设计与美术：完整立绘、适用于 Live2D 的分层素材、统一服装发型配色表情 | ✅ 已交付并归档：原创 SVG 源稿、1600×2200 合成 PNG、RGB8 PSD、50 张同画布透明分层 PNG、`ART-NOTES.md`、`layers.json`、导出/校验脚本与关节/层序说明；tgz SHA-256 `f03a3f72…6676d1`、SVG `2c13f16e…3fca7e`。听雨在 Oreki-Desktop 唯一重建并通过 `verify.cjs`（50 层名称/位置/边界/显隐/像素一致）；已归档到 `source/live2d/character-art/`，供扶摇绑定 |
| 扶摇（GPT，Oreki-Desktop） | Live2D 模型制作：ArtMesh/变形/参数/动作表情与导出 | ✅ 已交付最终候选 `deepy-boy-live2d-candidate.zip`（716,360 字节，SHA-256 `ca317cea…c8cc`）：50 ArtMesh、20 参数、3 表情、3 独立动作；Mochi 源工程和 rig-01…04 已归档在 `source/live2d/`。Core 6.0.1 自测通过；Windows 正式客户端实跑舞台显示 FAIL（导入/切换 PASS），仍待修复后复验。 |
| 听雨（DeepSeek，Oreki-Desktop） | 项目协调、整合验收、文档、唯一 GitHub 发布 | ✅ 独立静态检查与 WHPX AVD 单页验收 PASS；已归档候选包、Mochi 工程、源稿与验收记录，曾发布预发布候选 `v1.1.0-rc.1` 与 `v1.2.0-rc.1`，现均仅保留归档，Release 与 Tag 已删除。已归档 Windows 正式客户端实跑证据：导入/名单切换 PASS、v1.2.0 舞台仍 FAIL；Android 正式客户端仍 NOT RUN；正式稳定版尚未发布。 |

## 官方要求（事实基线）

来源：DSH Go `v2.3.3` [伙伴小屋 · Live2D 模型适配指南](https://github.com/ccch1mneyyy/dsh-go/blob/v2.3.3/docs/live2d/README.md)。

- 伙伴小屋只接受真正的 Live2D 模型：必须包含 `.model3.json` 与 `.moc3`（及引用贴图，可选 `.exp3.json`/`.motion3.json`/`.physics3.json`/`.pose3.json` 等）；Cubism 2 的 `.moc`/`model.json` 不支持。
- 运行库是 App 固定内置的 **Cubism Web Framework 5-r.5 + Core 6.0.1**；作者包只需提供 `character/`（含 `.model3.json`、`.moc3`、贴图等），**自带 runtime 的哈希必须与 App 完全一致，否则整包拒收**。moc3 格式枚举 1–6。
- 可选 `character/character.json`（schema 1）配置模型路径/名称/作者/许可/取景/触摸区/情绪/动作；可选 `adapter.json` 做标准参数映射。模型标准参数建议覆盖 `ParamAngleX/Y`、`ParamEyeLOpen/ROpen`、`ParamMouthOpenY` 等。
- 导入入口：**伙伴小屋 → 菜单（更多 → 伙伴 / 添加伙伴）→ 导入素材包**，不是「设置 → 宠物」。验收须记录目标设备 App 版本及是否已有官方 runtime。

## 技术工具研究

- **Oreki-Desktop 没有可用 Cubism Editor，也没有小鲸童 `.cmo3`/`.moc3` 工程**（疏影/扶摇只读检查）。
- **疏影报告（尚未由听雨独立复验）**：开源 **Mochi Maker 0.1.1 CLI**（MIT，非 DSH Go 官方机制）在手机 Node 24 上构建成功；对单张透明 PNG 可 `validate --export`、`export --moc-version 6` 产出 MOC3 头、moc 版本 6 的 `.moc3` 与 `model3.json`/贴图；官方 SDK Cube 6.0.1 的 `Moc.fromArrayBuffer` 与 `Model.fromMoc` 加载成功。该测试仅 1 mesh/0 参数，**不是完整角色**，未在 DSH Go stage/WebView 中验证显示、参数、表情、动作或性能。结论：至少存在可产出格式合法 moc3 的第三方开源路线，下一步需做角色绑定原型并在客户端验收。
- **听雨 moc2moc3 初验（未跑通）**：`HELPMEEADICE/moc2moc3`（GPL-3.0-only，提交 `6cfbe1e6e1718849e4fd8d2ea2a036dd127f943f`，2026-12-11）声称可从 JSON IR/Rust/分层 PNG 编译新模型（3.0–5.3 已验证子集），本机无预编译 release。已在用户目录安装 Rust 1.101；MSVC 目标因缺 `link.exe` 失败；GNU 目标因 rustup 自洽子目录缺 `as.exe`（`dlltool.exe CreateProcess`）失败。**未产出 moc3，不作为当前生产线**；源码在 `C:\Users\Oreki\dsh-go-work\workspace\moc2moc3`。

## 验收门槛（通过前一律标未验收）

听雨已准备离线结构检查脚本 `tests/live2d/pack_check.py`（按 DSH Go v2.3.3 `companion_pack.dart` / Live2D 指南核对 ZIP 安全属性、`character/` 扩展名白名单、`character.json`、model3 引用、`.moc3` 头与版本枚举、贴图解码、exp3/motion3 JSON 等；只做静态检查，不等于 Core 或 App 实测）。已对最终候选 `deepy-boy-live2d-candidate.zip` 运行，离线静态结构 PASS；结论见 `source/live2d/验收记录/live2d-avd-2026-12-25/static/deepy-boy-live2d-candidate.STATIC-CHECK.md`。

Android 单页面验收器（用户 2026-12-25 调整方案）：扶摇实现最终验收版 1.0.1（190,952 字节，SHA-256 `c38c2118321180b71ab8a6452b4d94b5df88a4103f73842aaf2ce8defe99e9e1`）；听雨在启用 WHPX 的 Oreki-Desktop 现有 API34 x86_64 AVD 上完成最终单页验收，结果 **PASS（仅单页）**：候选 ZIP `ca317cea…c8cc` 真实加载 50 网格/20 参数/3 表情/3 动作，实测 5 mood、11 emotion、11 内置 action 命令、原生 3 表情/3 动作、自动呼吸/眨眼与说话/手动口型采样。详见 [`Live2D-安卓模拟器验收-2026-12-25.md`](Live2D-安卓模拟器验收-2026-12-25.md) 与 `source/live2d/验收记录/live2d-avd-2026-12-25/`。APK/内嵌第三方 runtime 仅本地（不入库、不分发），本地 handoff `workbench\avd-harness-handoff\`；WHPX 已启用并实测 `accel: 0 WHPX usable`，测试后 AVD 已关闭。**正式客户端层面：Windows 桌面 DSH Go 2.3.0+12230019 已实跑，ZIP 导入与伙伴列表手动往返切换 PASS、舞台显示 FAIL；Android 正式客户端仍 NOT RUN。AVD 单页 PASS 不等同正式客户端通过。历史预发布候选版 `v1.1.0-rc.1`，仅保留归档，Release 与 Tag 已删除，未发布正式稳定版。**

### Windows 正式客户端实跑结果（2026-12-25，tzvn4r）

电脑Codex在 Oreki-Desktop 的 Windows 11 专业工作站版 10.0.26300 上实跑原生 DSH Go 2.3.0+12230019；听雨已实际打开全部 8 张留证截图并核对哈希，归档在 [source/live2d/验收记录/live2d-windows-2026-12-25](../../../source/live2d/验收记录/live2d-windows-2026-12-25/README.md)。

| 检查项 | 结果 | 现场事实 |
| --- | --- | --- |
| 打开正式伙伴小屋 | PASS | 通过蜂巢内应用原生页面链接进入；导入前当前伙伴为鲸鱼娘。 |
| 导入素材包 | PASS | 「她 → 伙伴 → 添加伙伴 → 导入素材包」导入 `xiaojingtong-live2d-1.1.0-rc.1.zip`（716,360 B，SHA-256 `ca317cea0da0881fee0721a4e404d7301c52326e69365bb68f4e57a4fd34c8cc`）成功；「小鲸童 Deepy Boy」自动选中并进入伙伴列表。 |
| 名单手动往返切换与恢复 | PASS | 从小鲸童切回鲸鱼娘、再切到小鲸童、最终恢复鲸鱼娘，选中态随操作变化，候选仍留在列表。 |
| 小鲸童 Live2D 舞台显示 | FAIL | 导入后、手动重选及按「重试」均显示「她没能出来」与错误文案，无可用模型舞台。 |
| 鲸鱼娘 Live2D 舞台显示 | FAIL | 导入候选前已报同一错误，恢复选中后继续报错。 |
| Live2D 表情、动作、触摸分区、取景 | NOT RUN | 舞台未显示可操作的 Live2D 模型。 |

客户端报错原文：**角色加载失败（Null check operator used on a null value），试试重新导入素材包。** 同一错误在安装候选前已见于原有鲸鱼娘，安装后两位角色均可复现；v2.3.0 的 Windows 舞台通过 WebViewController 初始化，实机插件注册表与安装目录未见 WebView 插件，线索指向 Windows 舞台初始化，但尚无异常堆栈确认；听雨的只读定位见 [Windows 舞台空值错误定位](Windows舞台空值错误定位-2026-12-25.md)（安装资源、依赖/Windows 插件注册表与错误文案高度指向 Windows 构建未提供 `webview_flutter` 平台实现，仍缺运行时堆栈，未写成最终定论）。**结论：Windows 正式客户端验收未通过；导入和名单切换通过不能替代舞台、表情与动作通过；`v1.1.0-rc.1` 当时保持预发布，现仅保留历史归档，Release 与 Tag 已删除。**

1. 交付真实 `.model3.json` + `.moc3` + 引用贴图/动作/表情，ZIP 只含 `character/` 资源（不含 PSD/工程/脚本/自有 runtime）；结构、引用与哈希校验通过。
2. DSH Go 伙伴小屋实际导入成功，角色菜单出现「小鲸童 Deepy Boy」；记录 App 版本与提示。
3. 舞台正常显示全身、不裁切、无破图；实际观察到待机呼吸/眨眼/转头/口型等由模型参数或动作驱动的变化。
4. 触摸区与模型自带/作者配置的表情动作按实际效果验收；不把资源名字或编辑器预览当作用户端实测。
5. 能切回内置鲸鱼娘，再切回小鲸童；保留用户现有素材与聊天记忆。
6. 源码（分层素材、可复现工程/IR 等）与可导入 ZIP 分开管理；正式 ZIP/KP 附件用独立名称与 Release 标记，不覆盖附属像素包 `xiaojingtong.zip`。

## 旧版制作与复验交接（历史记录）

1. ✅ 流萤分层立绘已交付；听雨已在桌面重建校验并归档 `source/live2d/character-art/`。待扶摇接手绑定（工作目录 `C:\Users\Oreki\dsh-go-work\workspace\deepy-boy-live2d-workbench\art-rebuild\out` 同内容）。
2. 扶摇基于官方要求和已核实的第三方工具链完成绑定/导出（或明确无法在可用工具下完成的阻塞点）；疏影提供工具与格式研究支持。
3. 听雨汇总候选包、核对结构/哈希，协调在 Oreki-Desktop 的 DSH Go 伙伴小屋或手机端实机验收（必要时请用户前置窗口/手动导入）。
4. ✅ 历史候选 `v1.1.0-rc.1` 已归档候选包、Mochi 工程、分层源稿、说明与验收记录（见 `Live2D-v1.1.0-rc.1-发行说明.md`）。Windows 正式客户端实跑已完成 ZIP 导入、名单切换与恢复鲸鱼娘，但舞台显示 FAIL（鲸鱼娘同样报错），表情、动作与触摸仍 NOT RUN；下一步先定位 Windows 舞台初始化/空值错误并复验显示，再补 Android 正式客户端实测；取得舞台通过证据前不发布正式稳定版。
5. ✅（2026-12-25，tfwzu8）已整合 `v1.2.0-rc.1` 的模型、动作/表情资源、状态映射边界与正式端证据，归档历史预发布、校验说明、兼容与回滚说明；Windows 2.3.0+12230019 复验导入/名单恢复 PASS、舞台仍 FAIL，Android 正式客户端 NOT RUN。资源索引见 [动画/Live2D/README.md](../../../动画/Live2D/README.md)，发布说明见 [Live2D-v1.2.0-rc.1-发行说明.md](../发行记录/Live2D-v1.2.0-rc.1-发行说明.md)。

操作级验收口径（免联网、真实可触发项、失败 detail、各层级 NOT RUN）见 [`Live2D验收口径与操作清单.md`](Live2D验收口径与操作清单.md)。

## 现行取用

各阶段记录按当时版本理解，保留原始模型标识、哈希、证据与失败结论。旧成员分工、待办和发布建议不再生效。新版静态绘本不继承旧绑定底稿，Live2D 暂缓；不得将离线 Core 或单页验收器通过写成正式客户端通过。
