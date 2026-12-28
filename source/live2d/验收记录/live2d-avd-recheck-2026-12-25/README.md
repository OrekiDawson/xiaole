# AVD 单页验收器 v1.2.0-rc.1 复跑（2026-12-25）

历史测试环境：Oreki-Desktop，Windows 11 专业工作站版 10.0.26300；现有 WHPX 加速 AVD `deepy_api34`，Android 14 / API 34 / x86_64，720×1280，320 dpi，emulator 37.3.10。启动参数：`-avd deepy_api34 -no-window -no-audio -no-boot-anim -no-snapshot -gpu swiftshader_indirect -memory 2048 -cores 4 -accel on`。测试后已 `adb emu kill`，`adb devices` 无残留设备。

候选：`动画/Live2D/dist/xiaojingtong-live2d-1.2.0-rc.1.zip`，722,337 B，SHA-256 `973a4247223a6b6abd9fe97da08e2615de6f0bc6aed6f6392c839f9f0417c8c8`。

**层级说明：本轮是现有台式机 Android x86_64 AVD 里的单页验收器（复用本地 DSH Go 的官方 `stage.js`、`scene.js` 与内置 Cubism runtime 的测试工具），不是 DSH Go 正式 Android 客户端，也不是 Windows 正式客户端的替代。** 当前 AVD 上已安装的验收器是 `com.oreki.deepyboy.harness` `1.0.2-avd-harness`（versionCode 3，base.apk 190,952 B，SHA-256 `99cca440cc45037fdc1958fe9b4b094c49fa4fdda72c824d2414969e92f8e6fc`）；仓库里归档的构建记录为 1.0.1（`c38c2118…e9e1`）。本轮没有重建或重装验收器，也没有把其 APK/runtime 纳入仓库。

## 正式 Android 客户端在此 AVD 的实测边界

- 官方 `dsh-go-2.3.3-arm64.apk`（从 `ccch1mneyyy/dsh-go` Release v2.3.3 下载，292,922,234 B，SHA-256 `247c73755d1a64f140fee799ac086170dee08ac05acbdc6b3dfd4bf190bf97fd`，与官方 `SHA256SUMS` 一致；`aapt` 显示 versionName 2.3.3 / versionCode 12231739）实际执行 `adb install -r`，设备返回 `INSTALL_FAILED_NO_MATCHING_ABIS: Failed to extract native libraries, res=-113`。
- AVD `ro.product.cpu.abilist` 只有 `x86_64`，APK 的 `lib/` 只有 `arm64-v8a`（21 个 lib 条目，含 `libflutter.so`、`libapp.so`）。因此官方 Android 正式客户端无法装进当前 AVD；Android 正式客户端本轮仍为 **NOT RUN**，若未来恢复该专项，正式客户端验收需使用兼容的 arm64 真机及授权 GUI 操作。当时手机上的两位测试成员 实测无 DSH Go 自身界面的点按/截图权限（无障碍关闭、ownApp 默认被 SafetyGate 拦截），没有绕过。

## 单页验收器复跑结果

| 检查项 | 结果 | 现场事实 |
| --- | --- | --- |
| 清数据后冷启动导入最终 ZIP | PASS | `adb shell pm clear` 后，把已校验 ZIP 推到 `/data/local/tmp` 并由 `run-as` 写入 `files/import.zip`，启动 `com.oreki.deepyboy.harness/.MainActivity`。logcat：`import staged: files=18 bytes=864394 models=[deepy-boy.model3.json]`。 |
| 真实加载与渲染 | PASS（仅单页验收器） | logcat：`post ready {"type":"ready","ms":4412,"name":"小鲸童 Deepy Boy","expressions":["cheerful","bashful","puzzled","soft_smile","singing_joy","drowsy"],"motions":["wave_hello","stretch","cozy_idle","work_focus","hum_soft","curious_glance","sleepy_nod"],…}`；`模型已加载：小鲸童 Deepy Boy ｜ 自带表情 6 ｜ 自带动作 7 ｜ 耗时 4412ms`。probe 显示 MOC3 v6、20 个参数、50 drawables、3 个 masks set/1 张纹理。`01-idle.png` 实看上全身可见、未明显裁切、无破图。 |
| 三个新增原生表情 | PASS（单页验收器） | 用面板 native 按钮触发，logcat 有对应 `命令 → {"type":"emotion","name":"…","native":true}`，随后 diag 为 `emotion=model:<name>`。当时实看截图：`soft_smile` 眼形放松、嘴角收敛（较待机柔和）；`drowsy` 双眼半闭、上眼睑下垂；`singing_joy` 张口可见、带微笑。见 `10-expr-soft_smile.png`、`10-expr-drowsy.png`、`10-expr-singing_joy.png`。 |
| 四个新增原生动作 | PASS（单页验收器，按可见相位） | `20-act-curious_glance.png`：约 0.95 秒时头/眼转向并略歪，肩身随动；`22-act-sleepy_nod.png`：约 2.2 秒时双眼近乎闭合、头下垂；`23-act-hum_soft-a.png`/`23b-act-hum_soft-b.png`：约 0.6 与 1.5 秒可见张口与轻摇/偏头的相位差；`21-act-cozy_idle-a.png`、`21b-act-cozy_idle-blink-phase.png`、`21c-act-cozy_idle-later.png`：可见细微身体偏移/摆动相位，2.05 秒附近的截图是眼睑回收中段，**未捕到完全闭眼瞬间，不写成全闭实帧已见**。四次命令及 native:true 见 `logcat-run.txt`。 |
| 舞台 mood 命令 | PASS（仅单页验收器按钮） | 依次点「思考 thinking」「聆听 listening」「说话 speaking」「待机 idle」，logcat 有 `命令 → {"type":"mood","mood":"…"}`，diag 依次变为 `mood=thinking/listening/speaking/idle`。实看 `30-mood-thinking.png` 有向右上的视线与思考气泡，`31-mood-listening.png` 为聆听偏头；`32-mood-speaking.png` 的 diag 为 speaking（未加 say 口型时外观变化不强，不把它写成说话口型通过）。这些是验收器按钮向舞台发 mood 命令，不是 DSH Go 宿主自动状态联动，也不是正式客户端状态联动通过。 |
| 原伙伴恢复 | 不适用 | 此单页验收器只加载当前候选，不含内置鲸鱼娘或伙伴名单；Windows 正式客户端的名单恢复结果另见 `source/live2d/验收记录/live2d-windows-2026-12-25/recheck-v1.2.0/README.md`。 |

## 可读性与边界

- 本轮从冷启动到待机初测时 diag 为 `canvas=[720,1136] quality=1 fps≈16.7–18`；展开面板、连续点击/截图后，舞台自适应质量下降，至动作阶段为 `canvas=[360,568] quality=0.5 fps≈18–20`（软件渲染，非性能验收）。因此后期动作截图虽能读出手势/表情，清晰度低于初始待机；先前 v1.2.0-rc.1 的完整证据仍在 `source/live2d/验收记录/live2d-motion-pack-2026-12-25/`，其初始与各动作截图可作对照。
- 本轮没有音频、真实歌声口型对轨、道具/摇摇车绑定或新分层；仅证明这份新候选 ZIP 能在现有 AVD 单页验收器冷启动加载、显示并响应上述 native 表情/动作与 mood 命令。
- 正式 Windows 客户端本轮另已实测 v1.2.0-rc.1：导入与名单往返 PASS，舞台 Null check FAIL，状态联动/动作/表情 NOT RUN（见 Windows recheck 记录）。正式 Android 客户端仍 NOT RUN。因此 `v1.2.0-rc.1` 继续保持预发布候选，不建立新 Release/Tag。

## 原始证据

- `device-info.txt`、`ui-initial.xml`：设备/舞台 WebView 基线。
- `logcat-start.txt`、`logcat-run.txt`：冷启动导入、ready、全部命令与 diag 的原始 logcat（仅过滤 `DeepyLive2DHarness:I`）。
- `01-idle.png`、`02-panel-top.png`、`03-panel-mood-controls.png`：待机与面板。
- `10-expr-*.png`、`20-act-*.png`、`21*-act-cozy_idle-*.png`、`22-act-sleepy_nod.png`、`23*-act-hum_soft-*.png`、`30-mood-*.png`、`31-mood-listening.png`、`32-mood-speaking.png`：720×1280 原始屏幕截图（adb screencap）。

## 现行使用边界

本页为 2026-12-25 的历史技术验证资料，测试结论仅对应当时的版本与环境。现行项目优先制作静态绘本，Live2D 暂停；保留既有模型、日志、截图、发行包及复现方法，不要求重新运行验收、补齐未测项目或发布新版本。恢复专项须另行明确安排。现行制作流程见[制作规范](../../../../docs/制作规范.md)。
