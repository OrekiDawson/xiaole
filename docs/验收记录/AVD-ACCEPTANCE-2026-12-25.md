# 小鲸童 Live2D · Android x86_64 单页面验收报告

日期：2026-12-25（Asia/Hong_Kong）｜主机：Oreki-Desktop｜执行：听雨（唯一 AVD/ADB 操作人）｜验收器实现：扶摇。

> 后续（2026-12-25）：Windows 正式 DSH Go 2.3.0+12230019 已由电脑Codex另做实跑——ZIP 导入、伙伴名单手动往返切换与恢复鲸鱼娘 PASS；舞台显示 FAIL（导入前鲸鱼娘与导入后小鲸童均报 Null check 加载错误），表情/动作 NOT RUN。见 [Windows 验收记录](../../evidence/live2d-windows-2026-12-25/README.md)。本报告仍只记录当时的 Android 单页测试环境，正式客户端最新口径以该记录与 `LIVE2D-STATUS.md` 为准。

## 结论

- **PASS（仅 Android x86_64 单页面验收器）**：最终验收版 APK 在真实运行的 WHPX 加速 AVD（Android 14 / API 34 / x86_64）中安装、启动、导入最终候选 ZIP、真实 WebView + 官方 stage/runtime 加载并显示小鲸童；5 个舞台 mood、11 个内置 emotion、11 个内置 action 的命令、3 个模型自带表情、3 个模型自带动作、自动呼吸/眨眼采样、自动说话/手动口型均按下列范围实际测试。
- **NOT RUN（正式 DSH Go 客户端验收）**：DSH Go 伙伴小屋（桌面/手机）导入、正式客户端触摸分区、摸头/长按/三连戳、取景/切回鲸娘等未在正式客户端实测，不能用本报告代替。
- **NOT RUN（发布）**：这是单页面测试环境结果；未发布 Live2D Release，未覆盖现有 v1.0.0 附属像素附件。
- 与静态检查、扶摇自测的 Core 验证严格分开：静态 PASS 见 `evidence/live2d-avd-2026-12-25/static/deepy-boy-live2d-candidate.STATIC-CHECK.md`；本报告只记录听雨在最终 APK + AVD 上实际观察到的结果。

## 环境与工具链

- Windows 11 专业工作站版 10.0.26300；SVM 已启用；通过 Windows 内置 sudo 提升启用 `HypervisorPlatform`（WHPX）并重启后：`HypervisorPresent=True`；`emulator.exe -accel-check` → `accel: 0 WHPX(10.0.26300) is installed and usable.`（未安装 AEHD、未关闭安全功能）。
- emulator 37.3.10；现有 AVD `deepy_api34`（`workspace\android-tools\avd\deepy_api34`）；720×1280 / 320dpi / 2048M / 4 cores / swiftshader_indirect；无窗口、无音频、无快照、无 `-accel off`；未新建第二台。
- 设备实测（`device-info.txt`）：`ro.build.version.release=14`、`sdk=34`、`ro.product.cpu.abi=x86_64`、`wm size=Physical size: 720x1280`、density 320。
- **最终验收 APK**：`deepy-boy-live2d-workbench\avd-harness-handoff\dist-acceptance\deepy-live2d-harness-x86_64.apk`，190,952 bytes，SHA-256 `c38c2118321180b71ab8a6452b4d94b5df88a4103f73842aaf2ce8defe99e9e1`；versionCode 2 / versionName `1.0.1-avd-harness`；包/入口 `com.oreki.deepyboy.harness/.MainActivity`。安装时 `adb uninstall` 旧原型后 `adb install` 成功；从设备拉回 base.apk 重算 SHA-256 与本地一致（`final-installed-base.apk` 仅本地证据，不提交）。APK 与内嵌第三方 runtime **仅本地**，按验收器负责人要求不入库、不分发。
- **最终候选模型**：`deepy-boy-live2d-workbench\models\deepy-boy-live2d-candidate.zip`，716,360 bytes，SHA-256 `ca317cea0da0881fee0721a4e404d7301c52326e69365bb68f4e57a4fd34c8cc`；独立静态检查 PASS（`tests/live2d/pack_check.py`，仅结构）。
- 导入方式：`adb push` 到 `/data/local/tmp/candidate.zip` → `run-as com.oreki.deepyboy.harness mkdir -p files` + `cp ... files/import.zip` → 冷启动自动导入（未用 SAF 文件选择器）。

## 实测结果与证据

全部截图/日志在 `evidence/live2d-avd-2026-12-25/`（本报告可复读）。截图通过 `adb shell screencap` + `adb pull`，日志 `adb logcat -s DeepyLive2DHarness:I`。

### 1. 安装、导入、真实加载/渲染

| 项目 | 实测 |
| --- | --- |
| 无模型启动错误路径 | 首次空数据启动时实际出现 `post error {"type":"error","message":"model3"}` 与 `舞台错误：model3`（非静默）；随后放入候选导入。 |
| 导入 | `import staged: files=11 bytes=828221 models=[deepy-boy.model3.json]`；未改 DSH Go 源。 |
| Core/runtime | console `Live2D Cubism SDK Core Version 6.0.1`；WebView 页面 `https://appassets.androidplatform.net/app/index.html?hour=12` 加载本地资源。 |
| ready | `ms=4585`；name 小鲸童 Deepy Boy；expressions `[cheerful,bashful,puzzled]`；motions `[wave_hello,work_focus,stretch]`；probe `mocVersion:6, parameterCount:20, drawables:50, masks:{sets:3,textures:1,precise:false}, textures:[[4096,1024]]`；参数列表含 18 标准 + ParamWaveArm + ParamWorkTablet。 |
| 渲染观察 | `f01-final-idle.png`：角色完整可见、比例正常、服装/鲸标/鞋袜/背景正常，无黑块/明显穿帮；fps 约 18–22（面板打开时因自适应缩放约 17–19、quality=0.5；合上面板 quality=1）。 |
| 重启持久加载 | 强制停止并重新启动（不再 import）：`post ready` `ms=4468`、mood=idle/emotion=calm/drawables=50；`final-idle-after-restart.png`。 |

日志：`final-logcat-start.txt`、`final-logcat-restart.txt`；截图：`f01-final-idle.png`、`f02-final-panel.png`、`final-idle-after-restart.png`。

### 2. 场景 mood（5/5 实测）

依次点选并实际收到命令及 `diag mood=`：`idle`（含自动采样时设置）、`listening`、`thinking`、`speaking`、`sleeping`。命令形态 `{"type":"mood","mood":"<id>"}`，日志同时有 `post mood`/`舞台 mood → ...`。截图 `final-mood-{idle,listening,thinking,speaking,sleeping}.png`；日志 `final-logcat-moods-emotions1.txt`、`final-logcat-moods-emotions2.txt`。
说明：`working`/完成/异常不是该舞台支持的 mood，验收器没有伪造，只提供模型动作/表情与内置动作测试。

### 3. 内置表情 emotion（11/11 实测）

依次点选并收到命令 `{"type":"emotion","name":"...","hold":5200}`：calm、happy、shy、surprised、confused、worried、sad、sleepy、angry、smug、dizzy。日志内诊断 `emotion=...` 覆盖全部 11 个值。截图 `final-emotion-*.png`；日志同上。**观察范围**：命令/舞台 emotion 状态命中及截图；没有对每个内置 emotion 做逐参数定量变化测量，不把状态命中夸大为全部像素级视觉验证。

### 4. 内置动作 action（11/11 命令实测）

依次点选：nod、nodSmall、shake、tilt、tiltLeft、lookUp、recoil、duck、sway、stretch、yawn；日志均收到对应 `{"type":"action","name":"<id>"}`。日志 `final-logcat-actions1.txt`、`final-logcat-actions2.txt`。**观察范围**：11 个命令全部真实送达 stage；未对 11 个动作逐一截图/定量核对视觉幅度（内置动作的精细观感属后续人工复核项），不写全部视觉 PASS。

### 5. 模型自带表情与动作（3+3 实测）

- 表情：cheerful、bashful、puzzled → 命令 `{type:"emotion", name, hold:5200, native:true}`；diag 分别出现 `emotion=model:cheerful/bashful/puzzled`；截图 `final-native-expr-*.png`（可见细微表情差异，未做逐参数定量）。
- 动作：wave_hello、work_focus、stretch → `{type:"action", name, native:true}`；截图 `final-native-motion-wave_hello.png` 可见右臂抬起挥手；`final-native-motion-work_focus.png` 可见双手持平板、低头专注；`final-native-motion-stretch.png` 可见抬头/伸懒腰姿态。日志 `final-logcat-native.txt`。
- `work_focus` 仅是模型动作；不宣称宿主 `working` 状态自动触发，平板/持握手为动作内真实显隐/姿态切换（截图可见）。

### 6. 自动驱动采样（最终验收器新增，真实测量）

- **自动呼吸/眨眼**：点「呼吸/眨眼观察」（设置 idle 后采样 10 秒）→ `采样 自动呼吸/眨眼 frames=189 ParamBreath=0.000–1.000 ParamEyeLOpen=0.316–1.000 ParamEyeROpen=0.316–1.000`（`final-logcat-autosample.txt`；结束画面 `final-auto-sample-end.png`）。证明自动呼吸与双眼开合在 AVD 真实变化，不只是静态角色。
- **自动说话口型**：点「说话口型 say(24)」→ 命令 mouth=null → mood speaking → say 24；3 秒采样 `采样 自动说话 frames=59 ParamMouthOpenY=0.000–0.848`（`final-logcat-speech-sample.txt`）。
- **手动口型覆盖**：点口型 0 / 0.5 / 1 / 取消覆盖，分别采样（frames=10）得到 `ParamMouthOpenY=0.000–0.000`、`0.500–0.500`、`1.000–1.000`、`null` 后 `0.000–0.000`；命令日志 `{"type":"mouth","value":...}`（`final-logcat-mouth.txt`）；`final-panel-auto-bottom.png` 展示按钮/采样提示。
- **停口型 quiet**：已发送 `{"type":"quiet"}`（`final-logcat-speech-sample.txt`；对应 `final-logcat-mouth.txt` 从 null 采样恢复）。仅把真实采样写入 PASS，不夸大为持久口型质量评估。

### 7. 验收器防误触/错误显示（代码核对与有限实测）

- 新版 `harness.js` 在 `!state.ready` 时禁用面板所有按钮（`syncControls`），`cmd()` 亦先检查 ready；避免了旧原型 ready 前点击被 stage 静默丢弃。
- 40 秒加载超时与主资源错误提示已写入 `harness.js`/`MainActivity`；无模型首次启动实际显示了 `舞台错误：model3`（见上）。**40 秒超时本身未实际等满触发**（只做代码核对 + 无模型错误路径实测），不标独立 PASS。
- 暗色主题/面板开合/滚动后按钮均可点击；调试 logcat tag `DeepyLive2DHarness`。

## 明确未验证 / 不能由本报告覆盖的范围

- 正式 DSH Go 桌面/手机伙伴小屋导入、正式触摸分区（head/face/body/legs）、摸头、长按约 650ms、1.1s 三连戳、取景/缩放、切回鲸娘、FLOAT/封面、坏包与角色列表保留等：**NOT RUN**。
- 实体 Redmi K70（Android 16 / arm64）未测；本报告只有 x86_64 API34 AVD，不把设备/ABI 差异说成已覆盖。旧原型虽为纯 Java/WebView ABI 中立，但本报告未做手机安装。
- SAF 文件选择器：未用 UI 选文件路径，仅用 ADB 自动导入 `files/import.zip`（最终 APK 的导入器/页面真实消费了该 ZIP）；「导入模型 ZIP」按钮存在，SAF 交互留待正式客户端/另测。
- 11 个内置 action 只验证全部命令送达并抽查部分视觉；未逐动作截图/定量。
- 自动采样依赖 `window.stage.debug().model.core.getModel().parameters` 只读读取（官方 stage 的 verification harness 接口）；不修改参数注入，不是 DSH Go 正式自动行为验收。
- 测试完成后已关闭 AVD：`adb emu kill` 返回 `OK: killing emulator, bye bye`；待相关进程退出后确认无 qemu/emulator/netsimd/adb 残留（`emulator -kill -sleep` 辅助进程仅短暂收尾）。旧原型 AVD 烟雾记录在 `evidence/.../PROTOTYPE-SMOKE.md`，不用于最终验收结论。

## 归档清单

- 本报告：`AVD-ACCEPTANCE-2026-12-25.md`
- 最终截图 28 张（f01/f02、重启后 idle、5 mood、11 emotion、3 native 表情、3 native 动作、面板状态）及原始 logcat/设备信息/可用性说明：`evidence/live2d-avd-2026-12-25/`
- 候选静态检查报告与 manifest 摘要：`evidence/live2d-avd-2026-12-25/static/`
- 最终 APK、设备拉回的 base.apk、第三方 runtime 与原型副本：仅本地，不入库。
