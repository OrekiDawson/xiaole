# AVD 运行时冒烟记录（旧原型 APK，不是最终验收器）

记录：2026-12-25 01:01–01:05（Asia/Hong_Kong）· Oreki-Desktop · 历史 AVD/ADB 实验。

## 环境

- Windows 11，第二次重启后：`HypervisorPresent=True`；`emulator.exe -accel-check` → `accel: 0 WHPX(10.0.26300) is installed and usable.`。
- 现有 AVD `deepy_api34`（`workspace\android-tools\avd\deepy_api34.avd`）；Android 14 / API 34 / x86_64；720×1280，密度 320；单台 emulator-5554，无 `-accel off`。
- emulator 37.3.10；GPU swiftshader_indirect，无窗口/无音频/无快照。
- 安装的 APK：`deepy-boy-live2d-workbench\avd-harness-handoff\dist\deepy-live2d-harness-x86_64.apk`（旧原型，186,856 bytes，SHA-256 `504877425bc8f0918a7406917515cbdd9c12a547766191b353c1266781ed605d`）。**这不是后续版本的单页验收器，也不是正式 DSH Go 客户端；下面的结果只证明旧原型+官方 stage/runtime 能在真实 AVD 中加载并渲染本候选。**
- 包名/入口：`com.oreki.deepyboy.harness/.MainActivity`；`adb install -r` → `Success`（Incremental/Streamed install）。
- 候选：`deepy-boy-live2d-candidate.zip`，716,360 bytes，SHA-256 `ca317cea0da0881fee0721a4e404d7301c52326e69365bb68f4e57a4fd34c8cc`。通过 `adb push` → `/data/local/tmp/candidate.zip`，`run-as ... cp ... files/import.zip` 后冷启动，由原型导入器导入（`import staged: files=11 bytes=828221 models=[deepy-boy.model3.json]`）。

## 实际观察（截图均在本目录，logcat 是原型自定义 tag `DeepyLive2DHarness`）

| 项目 | 观察/证据 | 结果 |
| --- | --- | --- |
| AVD 启动 | `sys.boot_completed=1`；`adb devices` emulator-5554 device；WHPX accel 0 | PASS |
| APK 安装/启动 | `adb install -r` Success；pid 2415，`topResumedActivity=...MainActivity` | PASS（旧原型） |
| 候选导入/模型加载 | `harness UI ready`；Cubism Core 6.0.1 日志；`post ready`：name 小鲸童 Deepy Boy、expressions [cheerful,bashful,puzzled]、motions [wave_hello,work_focus,stretch]、mocVersion 6、parameterCount 20、drawables 50；`模型已加载…耗时 4525ms`；diag drawables=50、canvas=[720,1136]、masks={sets:3,textures:1,precise:false}、zonesFrom=character | PASS（旧原型/仅加载与渲染） |
| 初始画面 | `01-prototype-start.png`：角色完整可见，造型/服装/鲸标/短裤/袜鞋正常，底色与舞台背景正常，无黑块/明显穿帮；fps 约 18–22（面板开合后 canvas/quality 自适应） | PASS（目视） |
| 展开面板 | tap「展开面板」→ `02-prototype-panel.png`；面板显示 mood/emotion/动作/口型/native 按钮与说明 | PASS |
| 思考 mood | tap「思考 thinking」→ 日志 `命令 → {"type":"mood","mood":"thinking"}`、`post mood`、`舞台 mood → thinking`；diag `mood=thinking`；`03-prototype-thinking.png` | PASS（命令到舞台状态） |
| 开心 happy（舞台内置 emotion） | tap「开心 happy」→ `命令 → {"type":"emotion","name":"happy","hold":5200}`；diag `emotion=happy`；`04-prototype-happy.png` | PASS（命令到状态；视觉微笑较细微，未做参数采样） |
| 原生动作 wave_hello | tap → `{"type":"action","name":"wave_hello","native":true}`；`07-prototype-wave_hello.png` 可见角色右臂抬起挥手姿态 | PASS（视觉+命令） |
| 原生动作 work_focus | tap → `work_focus native`；`08-prototype-work_focus.png` 可见角色双手持平板、低头专注；与扶摇报告相符 | PASS（视觉+命令；只做动作，不宣称 working 自动映射） |
| 原生动作 stretch | tap → `stretch native`；`09-prototype-stretch.png` 可见闭眼张嘴伸展姿态 | PASS（视觉+命令） |
| 原生表情 cheerful/bashful/puzzled | tap → 三个 `{"type":"emotion","name":...,"native":true}` 命令；diag `emotion=model:cheerful/bashful/puzzled`；截图 `native-cheerful.png` 等 | PASS（命令+状态；三张图可见轻微表情差异） |
| 口型 say/quiet/mouth | tap say → `{"type":"say","chars":24}`；tap 口型1 → `{"type":"mouth","value":1}`；`11-prototype-mouth1.png` 可见嘴张开；tap quiet → `{"type":"quiet"}` | PASS（命令+静态截图；未验证自动口型周期/参数曲线） |
| 内置动作 nod/tilt | tap → 日志 commands `{"type":"action","name":"nod"}`、`{"type":"action","name":"tilt"}`；截图 `13-prototype-nod.png`、`14-prototype-tilt.png` | 命令已发送；tilt 截图视觉变化不明显，未做参数采样，不写完整视觉 PASS |
| 其他 5 mood/11 emotion/11 action | 面板见全部 label；未逐项完整点测 | 部分未测（仅指本次旧原型） |

其他视觉/观测文件：`02-prototype-panel.png`、`05-prototype-panel-scrolled.png`、`06-prototype-panel-bottom.png`、`12b-prototype-panel-top.png`；`prototype-logcat.txt`（启动+初始）、`prototype-logcat-current.txt`（后续命令）、`device-info.txt`。本目录截图由 `adb shell screencap -p /sdcard/...` + `adb pull` 获取（直接 `exec-out >` 在 PowerShell 会损坏 PNG，已弃用）。

## 明确未验证 / 不通过项

- **最终单页验收器**：当时尚未取得最终 APK（截至记录时没有新 APK）；未测其最终按钮、ready 前禁用、40s 超时、眨眼/呼吸参数采样、最终说明。
- **眨眼、呼吸、视线、口型自动周期**：旧原型只有 mood/emotion/fps/drawables/canvas/masks/quality 诊断，无 `ParamBreath`/`ParamEyeLOpen` 等采样或连续帧证据；不写 PASS。
- **触摸分区/zones、摸头、长按 650ms、1.1s 三连戳、取景/切回鲸娘**：未在正式 DSH Go 伙伴小屋中实测 → NOT RUN。
- **正式客户端验收**：DSH Go 桌面/手机伙伴小屋导入、切回鲸娘、实际 18 标准参数表现：NOT RUN / 待分配；不等同本旧原型冒烟。
- **任何发布**：不把旧原型冒烟或静态 PASS 当模型验收通过；候选仍为测试候选。

## 后续历史记录

后续单页验收见[AVD 复跑](../live2d-avd-recheck-2026-12-25/README.md)及[移动端补充验收](../live2d-mobile-matrix-2026-12-25/README.md)。旧原型的未测项不构成现行制作任务。

现行项目以静态绘本为主，Live2D 暂停。保留本页的原始参数、日志与复现依据，不要求重跑实验、补齐未测项或发布新版；恢复由作者另行决定。
