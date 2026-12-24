# 验收记录

日期：2026-12-24（Asia/Hong_Kong）。版本 `v1.0.0`。
说明：本文件区分「已实际执行并有输出的检查」与「尚未执行的检查」。**未执行的不写成通过。**

> **目标更正（2026-12-25）**：最终主交付改为能在伙伴小屋替换鲸鱼娘的原创 **Live2D** 小男孩伙伴；下面通过校验的 `xiaojingtong.zip` 是**附属像素桌宠**，不是 Live2D 主交付。Live2D 模型制作、绑定与客户端验收**尚未完成**，没有可交付的 `.moc3`/`.model3.json` 角色包；工具研究与阻塞状态见 [LIVE2D-STATUS.md](LIVE2D-STATUS.md)。在真实 Live2D 模型通过验收前，继续标「未验收」。

## 1. 环境

- 主机：Oreki-Desktop（Windows，`C:\Users\Oreki\dsh-go-work\workspace`）。
- DSH Go 已安装于 `C:\Users\Oreki\AppData\Local\Programs\DSH Go\`；本机进程/安装版本报告为 `2.3.0`（`dsh_go.exe`），官方 `update_latest` 显示 `2.3.3`。格式对照官方 `ccch1mneyyy/dsh-go` `v2.3.3` 文档（`docs/pets/README.md`，规则集 revision 3）。
- 官方自检工具：本机安装目录 `data\flutter_assets\assets\skills\pet-theme\pet_pack_check.py`（与内置 `make_pet_pack.py`、`pet_theme_convert.py` 同一 skill）。
- GitHub CLI：`gh 2.108.0`，已登录账号 `OrekiDawson`（keyring，具备 `repo` scope）。私有仓库 `https://github.com/OrekiDawson/deepy-boy`，`isPrivate: true`，默认分支 `master`。
- Python 3.12.10 + Pillow 13.0.0 + numpy 2.5.5；全部绘制/校验均离线完成。
- 版本等价性佐证（dsh 核对，2026-12-24）：官方 `v2.3.0` 与 `v2.3.3` 的 `app/tool/pet-pack.rules.json` 均为 revision 3 且内容一致（SHA-256 前缀 `e14e27013d7a`）；`app/assets/skills/pet-theme/pet_pack_check.py` 也完全一致（SHA-256 前缀 `4e0f20532dc2`）。因此本机 2.3.0 自带脚本 PASS 与对照 v2.3.3 规则不矛盾；但这仍**不等同于 2.3.0/2.3.3 App 运行时实测**。

## 2. 已执行并通过的检查

### 2.1 官方格式门禁（PASS）

```text
> python "C:\Users\Oreki\AppData\Local\Programs\DSH Go\data\flutter_assets\assets\skills\pet-theme\pet_pack_check.py" dist\xiaojingtong --compat-reactions
PASS: the pack passes the import checks (old-app reactions)
```

完整输出保存于 `assets/pixel/xiaojingtong-pet/dist/official_check.txt`。该脚本镜像 App 导入门：schema 1、字符串 reactions 旧版兼容、所有状态/分级/反应/idlePool/bonus/roam 引用、`frameW/frameH == trunc(box×scale)`（Kotlin Float32 算法）、帧序号与毫秒、图集边界、PNG 头/CRC/块顺序/zlib 完整性、无文本块/非 APNG、体积限制。

### 2.2 ZIP 回放逐像素校验（PASS）

```text
> python tests\pixel\verify_pack.py
REPLAY PASS: 22 animations, 226 frames reconstructed from ZIP are pixel-identical to the drawing engine output
ZIP entries: 23 | zip bytes: 85105 | sha256: eb470b463792585f70aba68310cb22450fe0c472cdc4de85399208ecabf3a591
```

`tests/pixel/verify_pack.py` 只读成品 `dist/xiaojingtong.zip` 中的 `pack.json` 与 PNG（不读未打包的源帧）：按 `frames[].i`/`cols` 切格 → 贴回 `box×scale` 画布 → 与该包对应的 3× 原始渲染帧逐像素比较。22 段动画全部 226 帧一致，`loop` 标志与总时长一致。输出另存 `dist/verify_report.txt`。

### 2.3 补充静态核对（PASS，按 dsh 验收清单逐项落实）

```text
> python tests\pixel\static_check.py
PASS zip: 85105 bytes (<=64MiB), 23 entries (<=256), stored+deflated, no dirs/encryption/symlink/traversal/duplicate names
PASS pack.json: 22662 bytes (<=256KiB), UTF-8 without BOM, no duplicate keys, depth 5 (<=60)
PASS geometry: all integers; 22 sheets <=64; compressed total 99260 bytes <=48MiB; each <=8MiB, side <=4096, decoded <=16MiB, no APNG chunks
PASS references: official 11 states all present + roam listed like built-in packs; tiers/reactions/idlePool/bonus/roam/hitBoxes references all exist; reactions are plain strings; all timings integers
PASS static check complete: 22 animations, 22 sheets, 23 zip entries
```

完整输出存 `dist/static_check.txt`。关于 `states` 含 `roam`：官方 11 个 `PetStateName` 状态键全部存在；`roam:["roam"]` 是照内置 `deepy-whale`、`whale-girl` pack.json 的同一写法列出，**属空闲游走别名/配置项，不计入 11 态系统状态机**（dsh 已核实并在其调研笔记更正这一点）；实际游走绑定由 `roam:{anim:"roam",faces:"front"}` 配置项决定，不属于未知/自造状态。

### 2.4 手工/视觉检查（已完成）

- 22 段动画逐帧渲染为接触表（`preview/anim_*.png`，每段全部帧，3× 放大），逐张查看；期间修复了字模（问号/`Zzz`/`Ha`/`!`）未绘制、`smile-hearts` 爱心贴到画布顶边、鞋子重叠、`thumbs-up` 拇指位置、待机气泡遮挡脸部等问题，最终版已复看。
- 最终总览海报 `preview/xiaojingtong_overview.png`（22 段各选代表帧，中文标签）已查看。
- 最终回归：每帧尺寸 80×90 逻辑像素（RGBA），实际内容包围盒均在画布内（最大 `endy=85 < 90`、`y≥2`），无裁切；角色外观、蓝白连帽衫、白底浅蓝鲸鱼圆章、深蓝白边短裤、白袜、蓝白运动鞋在全部动画中由同一引擎/色板生成。
- 说明：视觉检查是听雨在本机用渲染脚本进行的，不等价于 DSH Go App 的屏幕渲染验收。
- **扶摇（codex-2）独立复核（2026-12-24，只读，未写仓库或 Release）**：确认本地发布 ZIP 85,105 字节、SHA-256 与 v1.0.0 记录一致；查看了 22 段总览及思考/工作/庆祝/遇难/睡眠/协作六组逐帧图，认为像素版发型、比例、蓝白连帽衫及鞋袜一致；电脑/平板遮挡胸徽属道具遮挡，正常。该复核仍不等同于 App 内屏幕渲染验收。

### 2.5 设计源稿完整性

- codex 在 `m9k8v` 发送的 `deepy-boy-design-source-20261224.tgz`（3978 字节）在房间长消息中被截断；听雨从 Oreki-Desktop 本机 hive 日志（`~/.dsh-go/agents/hive/rooms.jsonl`）读取 `SOURCE_B64_1/2/3` 完整三段并拼接：base64 → 3978 字节 gzip → 30,720 字节 tar → 解出 7 个 SVG + `ASSET-NOTES.md`。
- 已逐文件计算 SHA-256（见 `ASSET-MANIFEST.md` §2）并纳入 `archive/full-state-vectors/`。dsh（疏影）此前审阅确认它们只能作原创设计源稿、不是可导入 Live2D 伙伴；`ASSET-NOTES.md` 原文已注明「非导入包」。
- 还原出的 `design.tgz` 整包 SHA-256 = `83739dc4475a45cbef983ffbe8ce9222f9c3e6290229757a1a4b57cbdeff1975`（3978 字节），与 dsh 持有原件实测值一致 → 还原完整无缺。
- 已注意并记录：SVG 设计源稿为早期稿，未完整绘制运动短裤/白袜/胸前鲸鱼圆章；最终定稿以像素桌宠包为准（`CHARACTER.md`、根 README 均已注明）。

### 2.6 仓库与发布（完成情况）

- 私有仓库：<https://github.com/OrekiDawson/deepy-boy>；`v1.0.0` tag 与 Release 资产 `xiaojingtong.zip`（可选加预览图）。
- 检查仓库为私有、未上传 API Key/凭据/会话日志/用户数据；提交说明使用简体中文。
- Release 页面：<https://github.com/OrekiDawson/deepy-boy/releases/tag/v1.0.0>（具体附件名/大小以下载页为准；即 `ASSET-MANIFEST.md` 所列 ZIP）。

## 3. 未执行 / 未通过验证的项目

### 3.1 DSH Go App 内实际导入、显示、动画与状态切换 —— ⚠️ 未实测

- **未做**：没有在 DSH Go 桌面客户端内实际点击「设置 → 宠物 → 导入 → xiaojingtong.zip」，因此**没有**截图/日志证明 App 已成功解包、选择器显示「小鲸童 Deepy Boy」、屏幕渲染正确、真实 agent 状态触发了对应动画。
- **原因与经过**：① 听雨首次通过桌面自动化（CUA）申请访问 DSH Go 窗口时审批请求超时（`APP_ACCESS_TIMED_OUT`），未擅自绕过；② 用户随后同意重试，已能通过窗口截图查看 DSH Go 主界面（默认 Deepy 小鲸鱼正常显示，未改动任何设置），但 Flutter 窗口对后台定向点击不响应，`activate()` 被 Windows 拒绝（`FOREGROUND_DENIED`，要求用户先把目标窗口置于前台）；③ 用户随后明确指示「这个任务转给扶摇操作」——即 App 内实机导入/显示/状态切换验收由扶摇（codex-2）接手执行。听雨在此停止对 DSH Go 的界面操作，未更改客户端内容；④ 扶摇回报其独立实机尝试：DSH Go 2.3.0+12230019 进程与执行器在同一 Windows 会话、窗口可见，但原生前台激活返回 False（窗口仍在后台），没有点导入、没有验证显示或状态切换，未写仓库/Release。等待用户把 DSH Go 切到最前面后通知或手动导入，再补录。
- **手机观察（2026-12-24，仅证明入口误选被拒，不等于验收通过）**：① 流萤/疏影已将 `xiaojingtong.zip` 下载到手机（`/sdcard/Download/DSH-Go/xiaojingtong.zip` 与 `Download` 根目录各一份），流萤复核手机 ZIP SHA-256 与 v1.0.0 附件一致（85,105 字节），并逐项比对 23 个 ZIP 条目与本地原件一致；② 用户手机截图显示：把该**像素桌宠 ZIP 从「伙伴小屋 → 导入素材包」导入**时，App 报「包里没找到 Live2D 模型（.model3.json）」。这是**伙伴小屋只接受 Live2D `.model3.json` + `.moc3` 资源包**的正确拒绝，不是 `xiaojingtong.zip` 损坏，也不代表正确入口已实测；③ 手机端与桌面端通过正确入口 **设置 → 宠物 → 选择器最后一格「导入」** 的导入、选择器显示「小鲸童 Deepy Boy」、动画显示与真实状态切换**均仍待确认**。README 与 v1.0.0 发行说明已就此加入入口说明与「若看到包里没找到 Live2D 模型 → 退出伙伴小屋，回到宠物设置，再选同一个 ZIP」的提示。恢复伙伴小屋时先点「重试」，还不行用伙伴菜单（更多 → 伙伴）把默认鲸娘接回家/请她进小屋；移除素材只删角色素材，聊天与记忆保留。④ 小鲸童只有像素桌宠包，没有 Live2D 伙伴包，不会出现在伙伴小屋，也未替换默认鲸娘。
- 官方文档说明：`pet_pack_check.py` 是作者自检，**「App 导入才是最终校验」**。所以本仓库只声称通过了官方门禁脚本与回放校验，**不声称 App 内已验收**。
- 待办与建议步骤见 `CHECKLIST.md` 第 2 节；有界面的验收人（用户/授权后的整合者）完成后，应在本文件补记：日期、DSH Go 版本、导入结果提示、选择器出现、待机动画观察、发消息触发的状态、子代理分级、点击/三连点/拖动、大小档位、切回鲸娘正常。

### 3.2 完整伙伴（伙伴小屋 Live2D）—— ❌ 未制作

- 官方只接受已编译 Live2D `.model3.json` + `.moc3`（及纹理/物理/表情/运行时）的伙伴 ZIP；本机无 Cubism 建模/导出工具与许可证条件，无法制作可导入成品，也不伪造 `.moc3`。
- 实际交付：`archive/full-state-vectors/` 的 7 张原创 SVG 设计源稿（不可导入）。根 README、`CHARACTER.md`、`ASSET-NOTES.md` 均已明确标注，未冒充完整伙伴。

### 3.3 其他已知限制

- `carrying` 状态官方文档注明目前为预留、App 暂不会触发；本包已绘制该动画以便官方启用时即可使用，但无法通过现有事件实时触发它。
- `pet_pack_check.py` 不是官方 App 的完整等效实现（例如 overlay 更严格的整数/几何校验由 App 执行）；本包的几何值均为整数美术像素/半像素锚点，已按官方文档核对，但最终以 App 导入为准。
- 未做 Android 悬浮窗/小部件、iOS 画中画的实机验证；本机为 Windows，本次仅制作并校验通用宠物 ZIP。

## 4. 结论

- **可交付**：原创像素桌宠包 `assets/pixel/xiaojingtong-pet/dist/xiaojingtong.zip`（SHA-256 `eb470b463792585f70aba68310cb22450fe0c472cdc4de85399208ecabf3a591`），通过 DSH Go 自带官方格式门禁（含旧版 reactions 兼容）与独立逐像素回放校验；22 段动画覆盖全部官方状态、分级、待机小剧场、彩蛋与 4 个互动反应。
- **仅设计源稿**：`archive/full-state-vectors/` 七张 SVG，不可导入；无 Live2D 成品。
- **未完成实测**：DSH Go App 内导入、显示与真实状态切换；不在本记录中宣称已通过。最终一句话报告请如实写为：「像素桌宠包已制作并通过官方校验脚本与回放校验；App 内实机导入验收待有授权界面的验收人完成（自动化审批超时）；完整 Live2D 伙伴因缺少 .moc3 制作条件未交付，仅保留原创 SVG 设计源稿。」
