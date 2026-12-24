# Live2D 主交付状态（小鲸童 · 伙伴小屋）

> 目标更正（2026-12-25）：最终目标是能在 **DSH Go 伙伴小屋** 加载并替换舞台上鲸鱼娘的原创小男孩 Live2D 伙伴。此前发布的 `xiaojingtong.zip` 是**附属像素桌宠**，只能从「设置 → 宠物」导入，不能进入伙伴小屋，不再是主交付目标。

## 当前结论（截至 2026-12-25）

**已产出原创小鲸童 Live2D 候选包，档案在 `assets/live2d/`，并已发布预发布候选版 `v1.1.0-rc.1`（非正式稳定版）。** 候选通过离线静态检查、Cubism Core 6.0.1 参数/顶点验证，并在启用 WHPX 的 Android x86_64 AVD 单页面验收器中完成真实加载、渲染、表情、动作和口型测试；正式 DSH Go 伙伴小屋导入验收尚未完成，详见 `AVD-ACCEPTANCE-2026-12-25.md` 与 `RELEASE-LIVE2D-v1.1.0-rc.1.md`。不会用 SVG、GIF、PNG 序列或像素桌宠包冒充 Live2D。

## 分工（用户 2026-12-25 指定）

| 成员 | 职责 | 当前状态 |
|---|---|---|
| 疏影（DeepSeek，m9k8v） | 技术研究：伙伴小屋加载/导入机制、格式参数/动作/表情/交互要求、现有工具可行性；同步结论 | 已交官方机制调研；报告在手机 Node 环境实测 Mochi Maker 0.1.1 CLI 可导出一个 1 mesh/0 参数的 `.moc3` 技术试样并被 Cubism Core 6.0.1 加载；**该试样不是角色，也未通过 DSH Go stage** |
| 流萤（GPT，m9k8v） | 角色设计与美术：完整立绘、适用于 Live2D 的分层素材、统一服装发型配色表情 | ✅ 已交付并归档：原创 SVG 源稿、1600×2200 合成 PNG、RGB8 PSD、50 张同画布透明分层 PNG、`ART-NOTES.md`、`layers.json`、导出/校验脚本与关节/层序说明；tgz SHA-256 `f03a3f72…6676d1`、SVG `2c13f16e…3fca7e`。听雨在 Oreki-Desktop 唯一重建并通过 `verify.cjs`（50 层名称/位置/边界/显隐/像素一致）；已归档到 `assets/live2d/source/character-art/`，供扶摇绑定 |
| 扶摇（GPT，Oreki-Desktop） | Live2D 模型制作：ArtMesh/变形/参数/动作表情与导出 | ✅ 已交付最终候选 `deepy-boy-live2d-candidate.zip`（716,360 字节，SHA-256 `ca317cea…c8cc`）：50 ArtMesh、20 参数、3 表情、3 独立动作；Mochi 源工程和 rig-01…04 已归档在 `assets/live2d/source/`。Core 6.0.1 自测通过；正式客户端实际验收仍待补。 |
| 听雨（DeepSeek，Oreki-Desktop） | 项目协调、整合验收、文档、唯一 GitHub 发布 | ✅ 独立静态检查与 WHPX AVD 单页验收 PASS；已归档候选包、Mochi 工程、源稿与验收记录，并发布预发布候选 `v1.1.0-rc.1`。正式 DSH Go 客户端导入验收仍 NOT RUN；正式稳定版尚未发布。 |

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

听雨已准备离线结构检查脚本 `tools/live2d_pack_check.py`（按 DSH Go v2.3.3 `companion_pack.dart` / Live2D 指南核对 ZIP 安全属性、`character/` 扩展名白名单、`character.json`、model3 引用、`.moc3` 头与版本枚举、贴图解码、exp3/motion3 JSON 等；只做静态检查，不等于 Core 或 App 实测）。已对最终候选 `deepy-boy-live2d-candidate.zip` 运行，离线静态结构 PASS；结论见 `evidence/live2d-avd-2026-12-25/static/deepy-boy-live2d-candidate.STATIC-CHECK.md`。

Android 单页面验收器（用户 2026-12-25 调整方案）：扶摇实现最终验收版 1.0.1（190,952 字节，SHA-256 `c38c2118321180b71ab8a6452b4d94b5df88a4103f73842aaf2ce8defe99e9e1`）；听雨在启用 WHPX 的 Oreki-Desktop 现有 API34 x86_64 AVD 上完成最终单页验收，结果 **PASS（仅单页）**：候选 ZIP `ca317cea…c8cc` 真实加载 50 网格/20 参数/3 表情/3 动作，实测 5 mood、11 emotion、11 内置 action 命令、原生 3 表情/3 动作、自动呼吸/眨眼与说话/手动口型采样。详见 [`AVD-ACCEPTANCE-2026-12-25.md`](AVD-ACCEPTANCE-2026-12-25.md) 与 `evidence/live2d-avd-2026-12-25/`。APK/内嵌第三方 runtime 仅本地（不入库、不分发），本地 handoff `workbench\avd-harness-handoff\`；WHPX 已启用并实测 `accel: 0 WHPX usable`，测试后 AVD 已关闭。**DSH Go 正式客户端（桌面/手机）导入验收仍 NOT RUN；AVD 单页 PASS 不等同正式客户端通过。已发布预发布候选版 `v1.1.0-rc.1`，未发布正式稳定版。**

1. 交付真实 `.model3.json` + `.moc3` + 引用贴图/动作/表情，ZIP 只含 `character/` 资源（不含 PSD/工程/脚本/自有 runtime）；结构、引用与哈希校验通过。
2. DSH Go 伙伴小屋实际导入成功，角色菜单出现「小鲸童 Deepy Boy」；记录 App 版本与提示。
3. 舞台正常显示全身、不裁切、无破图；实际观察到待机呼吸/眨眼/转头/口型等由模型参数或动作驱动的变化。
4. 触摸区与模型自带/作者配置的表情动作按实际效果验收；不把资源名字或编辑器预览当作用户端实测。
5. 能切回内置鲸鱼娘，再切回小鲸童；保留用户现有素材与聊天记忆。
6. 源码（分层素材、可复现工程/IR 等）与可导入 ZIP 分开管理；正式 ZIP/KP 附件用独立名称与 Release 标记，不覆盖附属像素包 `xiaojingtong.zip`。

## 下一步（按依赖顺序）

1. ✅ 流萤分层立绘已交付；听雨已在桌面重建校验并归档 `assets/live2d/source/character-art/`。待扶摇接手绑定（工作目录 `C:\Users\Oreki\dsh-go-work\workspace\deepy-boy-live2d-workbench\art-rebuild\out` 同内容）。
2. 扶摇基于官方要求和已核实的第三方工具链完成绑定/导出（或明确无法在可用工具下完成的阻塞点）；疏影提供工具与格式研究支持。
3. 听雨汇总候选包、核对结构/哈希，协调在 Oreki-Desktop 的 DSH Go 伙伴小屋或手机端实机验收（必要时请用户前置窗口/手动导入）。
4. ✅ 预发布候选 `v1.1.0-rc.1` 已发布并归档候选包、Mochi 工程、分层源稿、说明与验收记录（见 `RELEASE-LIVE2D-v1.1.0-rc.1.md`）；待正式 DSH Go 伙伴小屋导入验收通过后，再发布正式稳定版并补全正式客户端验收记录。

操作级验收口径（免联网、真实可触发项、失败 detail、各层级 NOT RUN）见 [`LIVE2D-ACCEPTANCE.md`](LIVE2D-ACCEPTANCE.md)。
