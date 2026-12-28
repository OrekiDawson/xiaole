# 小鲸童 Live2D v1.2.0-rc.1：动作与表情扩充证据

历史制作记录：Oreki-Desktop｜2026-12-25

本目录保留 **v1.2.0-rc.1 动作与表情扩充候选**在复用 DSH Go 舞台代码的 Android x86_64 单页验收器上的真实截图、日志与 Cubism Core 离线报告。它不代替正式 DSH Go 客户端验收，也不是最终审美定稿。

## 候选包与源工程

- 可导入候选：`动画/Live2D/dist/xiaojingtong-live2d-1.2.0-rc.1.zip`，**722,337 字节**，SHA-256 `973a4247223a6b6abd9fe97da08e2615de6f0bc6aed6f6392c839f9f0417c8c8`。旧 `v1.1.0-rc.1` ZIP/源工程/Release 未覆盖。
- 新包 18 个 `character/` 文件：原模型 `deepy-boy.moc3`、贴图、`deepy-boy.cdi3.json`、`character.json`、3 个旧表情与 3 条旧动作均与 v1.1.0-rc.1 **逐字节相同**；只有 `deepy-boy.model3.json` 增加引用，并新增 3 个 `.exp3.json`、4 个 `.motion3.json`。MOC3 仍是 133,440 B、SHA-256 `f9b023842f516443843824d608ae5e951d7a10d6f825ed7a4e0fab84db39ac73`；未改网格、参数、纹理、角色脸与服装。
- 新 Mochi 源：`source/live2d/mochi-project-1.2/deepy-boy.mochi/`（从 `source/live2d/mochi-project/deepy-boy.mochi/` 的 v1.1.0-rc.1 基线派生，不含临时缓存）。
- 可复算命令：`source/live2d/rig/motion-pack-01-commands.json`（40,054 B，SHA-256 `018151158d63b2ad278640e49e08faf10f0c604be79f7e2ff17c7f70d337a374`）。用 Mochi Maker 0.1.1 `run` 应用到 v1.1.0 基线、`validate --export`、`export --moc-version 6 --atlas 4096 --stem deepy-boy`，再补回原 `character.json` 并打包。
- 离线结构检查：`python tests/live2d/pack_check.py 动画/Live2D/dist/xiaojingtong-live2d-1.2.0-rc.1.zip` → PASS；18 个文件、声明 864,394 B，MOC3 v6，4096×1024 贴图，model3 含 6 表情/7 动作，无自带 runtime。

## 新增动作与表情

所有项只驱动既有 20 个标准/作者参数，范围不越界；未改模型网格与贴图。

| 资源 | 类型 | 时长/循环 | 制作内容 |
| --- | --- | --- | --- |
| `soft_smile` | 原生表情 | 淡入0.35s/淡出0.45s | 比既有 cheerful 收敛的微笑：`ParamMouthForm=0.62`、`ParamEyeSmile=0.42`、眉部轻抬0.17/0.13；不是夸张咧嘴。 |
| `drowsy` | 原生表情 | 淡入0.45s/淡出0.55s | 困倦半闭眼：双眼开合0.42、眼笑0.17、眉0.24下沉、嘴角保持轻微柔和。 |
| `singing_joy` | 原生表情 | 淡入0.30s/淡出0.35s | 开心哼唱静态表情：嘴形0.70、张口0.55、眼笑0.55、眉部轻抬0.18。首轮0.22张口在AVD中读不清，已在最终候选前提高到0.55。 |
| `cozy_idle` | 原生动作 | 7.2s，循环 | 自然待机：约每3.6s一次缓慢呼吸、轻微身体/头部反向摆动和小幅点头，11条参数曲线；两个主动眨眼在约1.92–2.26s与5.10–5.42s，眼开合最低0.06。首尾参数闭合误差0。 |
| `curious_glance` | 原生动作 | 4.2s，单次 | 好奇左望后右望：`ParamAngleX`约−12°→+10.5°、小幅抬头/歪头、躯干轻倾、眼球与眉毛跟随、短暂小张口；随后回到中立。 |
| `sleepy_nod` | 原生动作 | 5.6s，单次 | 困倦点头：眼睑由1降至约0.22再惊醒到1，头下垂−12°后轻抬，配合小张口/呼吸、身体微倾；11/12条曲线只驱动现有参数。 |
| `hum_soft` | 原生动作 | 6.4s，循环 | 无声哼唱预演：左右轻摇/头部小幅摆动、呼吸、眼笑和开心眉；口型按旋律起伏（张口约0.08–0.58，6个音节峰）并回到首尾同值。首轮最大0.26在AVD读不清，已提高口型幅度后重导。无音频、无口型音轨，只是动作数据。 |

## 验证一：Cubism Core 6.0.1 离线读取与顶点位移

脚本：`tests/live2d/motion_pack_check.cjs`（SHA-256 `dd97049a5896689dc395a74b56dfbb6d5c1050660d8f5c509cb12d17597ad315`）。传入工作台本地官方 `live2dcubismcore.min.js` 与新导出目录；读入 MOC3，设置参数后用 Core `model.update()` 比较真实顶点位置。完整输出见 [core-runtime-report.json](core-runtime-report.json)。

- Core 6.0.1；MOC3 133,440 B；50 个 drawables、20 个参数。
- 对 7 个动作按导出 `fps=30` 全时长逐帧采样，对 6 个表情直接应用 Overwrite 并逐项检查范围；全部有限、全部采样在参数 min/max 内，旧 3 表情/3 动作与新 3 表情/4 动作均产生非零顶点位移。`cozy_idle` 与 `hum_soft` 的首尾参数差为 0。

| 新资源 | 最大顶点位移（Core 模型单位） | 受影响 drawable 数 | 备注 |
| --- | --- | ---: | --- |
| soft_smile | 0.003332 | 8 | 轻微；视觉上确实较待机柔和，但不会夸张变脸 |
| drowsy | 0.015588 | 10 | 眼睑、眉与嘴部共同变化 |
| singing_joy | 0.008068 | 8 | 张口与嘴角/眼笑可测 |
| cozy_idle | 0.025617 | 44（峰值时） | 峰值在采样5.2s；闭环 |
| curious_glance | 0.019788 | 44（峰值时） | 峰值在约0.97s |
| sleepy_nod | 0.029293 | 44（峰值时） | 峰值在约2.33s |
| hum_soft | 0.008107 | 44（峰值时） | 峰值在2.5s；闭环 |

边界：以上是离线 Core 顶点验证，不是 GPU 截图、WebView 或正式客户端验收；数值不是屏幕像素位移。

## 验证二：WHPX/AVD 单页验收器真实加载与触发

环境：Oreki-Desktop Windows 11 10.0.26300；WHPX 真实加速 AVD `deepy_api34`，Android 14 / API 34 / x86_64，720×1280，emulator 37.3.10，`-no-window -no-audio -no-boot-anim -no-snapshot -gpu swiftshader_indirect -memory 2048 -cores 4 -accel on`；`-no-metrics` 未加。测试后已 `adb emu kill` 关闭。

验收器：原先最终验收 APK `deepy-boy-live2d-workbench/avd-harness-handoff/dist-acceptance/deepy-live2d-harness-x86_64.apk`，versionCode 2 / versionName `1.0.1-avd-harness`。它只复用本地 DSH Go 的 `stage.js` 等舞台代码；是单页测试器，不是产品、没有联网权限，也不替代正式 DSH Go 客户端。

导入最终 ZIP：`adb push` 到 `/data/local/tmp` → `run-as ... cp ... files/import.zip` → 清数据后冷启动自动导入。

- logcat：`import staged: files=18 bytes=864394 models=[deepy-boy.model3.json]`。
- logcat：`post ready {"type":"ready","ms":5064,"name":"小鲸童 Deepy Boy","expressions":["cheerful","bashful","puzzled","soft_smile","drowsy","singing_joy"],"motions":["wave_hello","work_focus","stretch","curious_glance","cozy_idle","sleepy_nod","hum_soft"],…}`；`模型已加载：小鲸童 Deepy Boy ｜ 自带表情 6 ｜ 自带动作 7`。
- diag：`mood=idle`、`drawables=50`、`canvas=[360,568]`、`masks={"sets":3,"textures":1,"precise":false}`、`zonesFrom=character`；期间约 13.6–18.7 fps（软件渲染 + 保持面板截图），无 loading error。

### 实际触发的 native 表情

以下均由验收器按钮命令触发，日志出现 `{"type":"emotion","name":"…","hold":5200,"native":true}` 且 diag 进入 `emotion=model:<name>`：

- `soft_smile`（11:23:41.884 命令；`v120b` 最终包）：[02-soft_smile.png](02-soft_smile.png)。脸颊和眼形放松、嘴巴较待机更柔和；与既有 cheerful 区分明显。
- `drowsy`（11:23:43.857）：[03-drowsy.png](03-drowsy.png)。双眼睑半闭、困倦感清晰，比浅笑更“没睡醒”。
- `singing_joy`（11:22:20.161）：[04-singing_joy.png](04-singing_joy.png)。最终包张口可见、带微笑；首轮0.22幅度截图过小，因此修改后重导并重测。无歌声/口型音频，不把静态开心张口当作歌唱功能通过。

### 实际触发的 native 动作

以下均由验收器按钮触发，日志出现 `{"type":"action","name":"…","native":true}`；按钮顺序在最终包为 `wave_hello, work_focus, stretch, curious_glance, cozy_idle, sleepy_nod, hum_soft`。所有新动作都通过按钮名直接触发，未假设宿主自动播放。

- `curious_glance`（11:24:20.355 命令）：[05-curious_glance.png](05-curious_glance.png)。约1秒后画面中头/眼向一侧转并略歪，肩身随之轻移；与待机帧有可见差别。
- `cozy_idle`（11:22:51.350 / 11:23:02.791 / 11:23:15.032）：[06-cozy_idle-eyes-closing.png](06-cozy_idle-eyes-closing.png) 是主动眨眼眼睑回收中段的实截屏（比待机眼形收窄），**不是眼睛完全闭合的瞬间**；因为截图时延与循环相位，精确全闭帧未在静态截图里捕获，不用静态图把它写成全闭已见。Core 曲线给出 2.01–2.10s 眼开合0.06；循环状态能继续运行。宿主自身的自动呼吸/眨眼仍由舞台每帧驱动，与本原生动作曲线是否叠加/优先级未单独定量。
- `sleepy_nod`（11:24:26.506）：[07-sleepy_nod.png](07-sleepy_nod.png)。约2.2秒后双眼几乎闭合、头下垂，困倦点头读图清楚；恢复后 diag 返回 calm。截图是真实中间帧，不代表全时序慢速回放审完。
- `hum_soft`（11:22:33.544；约0.5s及后续两帧）：[08-hum_soft-peak1.png](08-hum_soft-peak1.png)、[08b-hum_soft-later-phase.png](08b-hum_soft-later-phase.png)。0.5秒附近口型张开、脸颊带笑，之后口型回落并随轻摇/偏头到另一相位。最终包口型范围0.08–0.58；首轮0.26幅度过小、读不清，因此没有用首轮截图作为最终证据。无音频、无声唱歌词同步；只验证动作/表情可视。

### 收尾与可读性

- 全部截图来自 AVD 的 720×1280 物理帧，经 `adb shell screencap` 保存后原字节归档；`00-contact-sheet.png` 仅裁切面部/上身并加标签便于浏览，不替代原截图。
- 当时已实际打开查看待机、3 个新表情、4 个新动作的关键帧/相邻相位，并检查出第一版哼唱口型太小、之后提高幅度重导重测；没有只凭 Core 数值或文件存在就宣布视觉通过。
- 已关闭 AVD 并确认 adb 无设备残留；没有改 DSH Go 客户端源码、用户现有 Live2D v1.1.0-rc.1 文件、模型/推理/付费服务，也没有启动新的供应商调用。

## 当时的验证边界与后续记录

- **正式客户端尚未验收**：本次只到 Android x86_64 单页验收器（真实 WebView/官方舞台代码）。Windows 正式 DSH Go 2.3.0+12230019 此前对 v1.1.0-rc.1 实跑仍在舞台显示报 Null check（导入/名单切换 PASS）；v1.2.0-rc.1 未在正式桌面客户端或正式 Android 客户端重新导入验收，不能写成正式客户端 PASS。后续正式 Windows 客户端复验见[历史复验记录](../live2d-windows-2026-12-25/recheck-v1.2.0/README.md)，不改变本次单页测试的边界。
- **不改变原定美术/动画成品状态**：新增的是一组可试播的待机、好奇、困倦与无声哼唱动作/表情；无音频文件、无真实发声或口型对轨、无摇摇车/道具物理绑定、无新分层。抱鲸鱼及玩具互动未纳入本候选；不据此新增分层与绑定任务。
- **审美仍待复核**：`drowsy`/`sleepy_nod` 闭眼效果偏明显的半闭，是否符合最终“童趣自然”仍待作者确认；本次不代替用户最终确认。软件渲染帧率仅作运行证据，不是性能验收。
- 本候选只归档为主分支工作候选，未创建新的 GitHub Release/Tag，也未更改 `LIVE2D` 预发布资产附件。

## 现行使用边界

本页为 2026-12-25 的历史技术验证资料，测试结论仅对应当时的版本与环境。现行项目优先制作静态绘本，Live2D 暂停；保留既有模型、日志、截图、发行包及复现方法，不要求重新运行验收、补齐未测项目或发布新版本。恢复专项须另行明确安排。现行制作流程见[制作规范](../../../../docs/制作规范.md)。
