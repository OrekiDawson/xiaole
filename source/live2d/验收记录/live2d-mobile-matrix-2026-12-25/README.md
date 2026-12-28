# 小乐 Live2D 移动端取景、动作极位与触摸补充验收

- 历史测试日期：2026-12-25（Asia/Hong_Kong），台式机移动适配专项。
- 测试对象：`动画/Live2D/dist/xiaojingtong-live2d-1.2.0-rc.1.zip`，722,337 B，SHA-256 `973a4247223a6b6abd9fe97da08e2615de6f0bc6aed6f6392c839f9f0417c8c8`。候选包未作任何修改，仍是 Pre-release。

## 结论与边界

上一份[移动端取景预验](../live2d-mobile-layout-2026-12-25/README.md)仍把平板、动作极位、循环耐久、拖动和长按列为未测。本轮在台式机现有 Android x86_64 单页验收器上补测了这些项目：

- **PASS（仅 Android x86_64 单页验收器 1.0.2）**：720×1280 下七个原生动作的极值相位与六个原生表情均可见；连续切换七个动作和六个表情后回到待机；`cozy_idle`、`hum_soft` 各循环 150 秒，内存与帧率采样稳定。
- **PASS（仅单页验收器，取景）**：同一 AVD 用 `wm size` 覆盖为 1200×1920 与 1920×1200 的平板竖、横屏尺寸后，待机与挥手、伸展、专注平板等动作极位仍全身可见，没有裁掉头发、手或鞋。
- **PASS（仅单页验收器，舞台事件与可见反馈）**：摸头拖动、脸部三连戳、脸部约 900 毫秒长按分别收到 `pat`、`tease`、`hug`，截图能看到相应表情或提示。
- **不改变既有结论**：实体 Android 的 DSH Go 正式客户端仍为 NOT RUN；Windows 正式 DSH Go 2.3.0+12230019 的舞台仍为先前记录的 FAIL。本轮没有在真机、真平板或 GPU 环境做性能验收，没有修改模型、验收器 APK、DSH Go 或本项目其他资产，没有新发布版本。

这些是在**独立单页验收器**上复用 DSH Go 官方舞台代码得到的结果，不能替代正式客户端验收。平板尺寸也只是同一台 720×1280 AVD 上的逻辑显示尺寸覆盖，不是另一台真实平板设备。

## 环境与工具

- Oreki-Desktop，Windows 11 专业工作站版 10.0.26300（沿用前次记录）。
- 现有 WHPX 加速 AVD `deepy_api34`：Android 14 / API 34 / x86_64；物理屏幕 720×1280、320 dpi；emulator 37.3.10。测试结束已执行 `adb emu kill`，`adb devices` 无残留设备。
- 已安装的验收器：`com.oreki.deepyboy.harness`，`1.0.2-avd-harness`，versionCode 3。本轮从设备拉回 `base.apk` 核对：190,952 B，SHA-256 `99cca440cc45037fdc1958fe9b4b094c49fa4fdda72c824d2414969e92f8e6fc`，与前次复跑记录一致；未重建或重装验收器，也没有把 APK/runtime 放入仓库。
- 候选 ZIP 先经 `adb push`、`run-as cp` 放到验收器私有目录 `files/import.zip`，并执行过 `pm clear` 冷启动导入。写入 18 个 `character/` 文件、864,394 B；冷启动 ready 用时 4,437 ms，`diag` 显示 50 drawables，`post ready` 列出 6 个表情、7 个动作。之后的重启沿用已导入文件，ready 约 4.5～4.7 秒。
- 软件渲染：验收器在操作过程中会按自身逻辑降低 `quality`（例如 1 → 0.85 → 0.7 → 0.5），画布随之缩小并显示在 720×1280 或平板大小的屏幕截图上。因此后段截图的渲染分辨率不代表模型或图片资源的原始分辨率；各段 `diag` 的实测值见下文。

## 复验方法与操作注意

- 动作与表情均用验收器面板上的**原生动作（native）按钮**或**原生表情按钮**触发，命令从 `adb logcat -s DeepyLive2DHarness:I` 读取，截图用 `adb shell screencap -p` 写入 `/sdcard` 后 `adb pull` 取得，保留原 PNG 字节。
- 动作极位截图在点完动作按钮后立刻点「收起面板」，使整个舞台露出再截图；文件名的 `t` 值表示触发后的**近似目标秒数**（含输入与截图指令开销，实际相位会略有滞后）。表情保持面板展开，因为脸部在面板上方可见；动作与表情按钮所在的滚动位置在面板收起再展开后会保留，但应用重启后会回到面板顶部，需要重新滚到原生按钮区。
- 早期尝试中曾出现 `input tap` 偶发未生效、面板收起点击晚于截图、以及舞台在长时间无触控后自动进入 `sleeping` 的情况（舞台代码为 3 分钟无触控入睡；验收器面板按钮不会刷新 `lastTouch`）。最终有效运行通过按住式 `input swipe x y x y 120` 点击按钮、每步之间点空白舞台背景保持唤醒、并对开合状态逐张像素检查后重抓。证据目录只保留最终有效运行；被替代的草稿不在仓库内。
- 连续切换：在同一原生按钮区约每 0.8～0.9 秒点一个按钮；紧接着的 `logcat` 时间戳与 `post touch`/`命令 →` 记录可复查。循环耐久每 15 秒采一次 `dumpsys meminfo com.oreki.deepyboy.harness` 的 `TOTAL PSS` 与最后一条 `diag`。

## 手机竖屏 720×1280

### 冷启动与待机

`pm clear` 后冷启动（`logcat-cold-start.txt`）：`import staged: files=18 bytes=864394 models=[deepy-boy.model3.json]`，ready 4,437 ms；`01-idle-720x1280.png` 中角色从头到鞋完整入画，呆毛与两鞋贴边均未被裁掉，展开按钮位于右上角不遮角色。`02-panel-open.png`、`03-panel-native-buttons.png` 记录向下面板滚动到原生按钮区的位置。

### 七个原生动作的极位

以下 10 张均在实际触发后收起面板截取全身；命令见 `logcat-phone-valid.txt`（15:54:45–15:56:14）。

| 动作 | 文件（约秒） | 实看 | 取景 |
| --- | --- | --- | --- |
| `wave_hello` | `10-act-wave_hello-peak.png`（约 0.8 s 相位） | 右臂向右抬平伸出，袖口和手在右侧气泡前，仍有余量 | 头发、另一只手、双脚都在画面内 |
| `stretch` | `11-act-stretch-t1.15.png` | 抬头张口微笑，身体轻微侧倾 | 全身完整 |
| `work_focus` | `11-act-work_focus-t1.15.png` | 低头看手中平板，双手和浅蓝色平板都清楚，表情专注 | 平板、双手和鞋均未被遮挡 |
| `cozy_idle` | `11-act-cozy_idle-t1.80.png`、`11-act-cozy_idle-t2.05.png` | 轻微左右摇摆与呼吸相位；本组截图**没有捕到完全闭眼的瞬间** | 全身完整；未见黑块或破图 |
| `curious_glance` | `11-act-curious_glance-t1.15.png`、`11-act-curious_glance-t2.25.png` | 两个方向的好奇张望，头和眼神转向，身体略随动 | 全身完整 |
| `sleepy_nod` | `11-act-sleepy_nod-t2.20.png` | 眼睑半合、头低垂，困倦表情明显 | 全身完整 |
| `hum_soft` | `11-act-hum_soft-t1.60.png`、`11-act-hum_soft-t2.50.png` | 有可见张口，约 2.5 s 时口型更大，并有轻摇 | 全身完整 |

这一段的 `diag` 为 `canvas=[360,568]`、`quality=0.5`（验收器在之前展开面板、滚动等操作后已自适应降低），软件渲染约 15～23 fps；这是验收器软件渲染的行为，不是候选资源被改小。极位构图以完整 720×1280 截图的屏幕坐标核对。

### 六个原生表情

全部经面板原生按钮触发并记录 `emotion ... hold:5200, native:true`，截图见 `12-expr-*.png` 与 `review-expressions.png`：`cheerful` 开怀、`bashful` 含羞（脸红更明显）、`puzzled` 疑惑、`soft_smile` 柔和微笑、`drowsy` 眼睑半闭、`singing_joy` 张口笑。面板保持展开，脸部都清楚可见；这组只评价脸部与头部变化，不作为全身取景证据。

### 连续切换

`13-switch-actions-mid.png`、`13-switch-actions-end.png`：15:57:37.539 至 15:57:43.380 的约 5.8 秒内依次送出 `wave_hello → stretch → work_focus → cozy_idle → curious_glance → sleepy_nod → hum_soft`，7 条命令全部记录，之后等待动作落回并截到待机。
`13-switch-expressions-mid.png`、`13-switch-expressions-end.png`：15:57:54.077 至 15:57:59.411 的约 5.3 秒内依次送出六个原生表情，全部记录；6.2 秒后恢复 `emotion=calm`。这一段 `logcat` 没有 `error`、`FAIL`、`Exception` 或 Null check 行。该进程切换前后 `dumpsys meminfo` 的 `TOTAL PSS` 为 102,619 → 101,545 KB，没有上升。

### 循环耐久

`cozy_idle.motion3.json` 与 `hum_soft.motion3.json` 的 `Meta.Loop` 均为 `true`（时长 7.2 s、6.4 s）。分别触发后各等待 150 秒，每 15 秒采一次，共 20 条样本（`endurance-samples.json`）：

- `cozy_idle`：`TOTAL PSS` 101,493～102,401 KB；`fps` 16.9～19.7；10 次采样均为 `mood=idle | emotion=calm | canvas=[360,568] | quality=0.5`。
- `hum_soft`：`TOTAL PSS` 102,450～102,586 KB；`fps` 18.1～19.0；10 次采样同上。
- 15、60、105、150 秒的截图分别见 `20-endurance-cozy_idle-t015.png` 等 8 张（`review-endurance.png`）；全程未观察到崩溃、报错、白屏或重启，后期画面仍在正常渲染。

这是这台软件渲染 AVD 上合计 300 秒的有限观察，不是 GPU 或真机续航/性能结论，也不能推断更长时间不会出问题。

## 平板尺寸（同一 AVD 的 `wm size` 覆盖）

### 1200×1920 竖屏

`adb shell wm size 1200x1920` 后重启应用，ready 4,736 ms；初始 `diag` 为 `canvas=[1200,1752]`、`quality=1`，软件渲染 `fps` 8.3～11.6（3 次采样），之后自适应降到 `canvas=[1020,1489]`/`quality=0.85` 与 `canvas=[840,1226]`/`quality=0.7`。`30-tablet-portrait-1200x1920-idle.png` 中头顶呆毛、双手、双腿与两只鞋全部在画面内，角色左右仍留有空背景。随后在该尺寸下实际触发并抓取 `wave_hello`（右臂外展）、`work_focus`（双手持平板）、`stretch`，见 `36-...`、`37-...`、`38-...` 三张；从横屏切回后这段处于 `canvas=[600,876]`、`quality=0.5`（软件渲染 `fps` 8.4～11.8），三种姿态仍完整入画。

### 1920×1200 横屏

`adb shell wm size 1920x1200` 后活动自适应旋转；`31-tablet-landscape-1920x1200-idle.png` 中角色等比居中，发顶、双手、双脚完整，左右背景道具也在画面内。该段 `diag` 从 `canvas=[1056,568]`、`quality=0.55` 自适应到 `canvas=[960,516]`、`quality=0.5`，`fps` 约 7.7～13.1。随后实际触发 `wave_hello`、`stretch`、`work_focus`，见 `32-...`、`33-...`、`34-...`；挥手时手在右半区但离右边缘仍有较大余量，专注平板时双手和平板完整可见，无裁切。之后已 `wm size reset` 恢复 720×1280。

## 触摸手势补充

在恢复 720×1280 并重启后的收起面板状态，真实输入以下触摸（`logcat-final-touch.txt`、`review-touch.png`）：

| 手势 | 输入 | 舞台回报 | 截图实看 |
| --- | --- | --- | --- |
| 摸头拖动 | `(360,230) → (470,230)`，500 ms | `{"type":"touch","zone":"head","kind":"pat"}` | `41-touch-pat-head.png`：闭眼笑、脸颊发红、头边爱心 |
| 脸部三连戳 | 同点 `(360,400)` 快速三次（日志时间 16:06:58.822、59.014、59.245，跨度约 0.42 s） | 前两次 `face/tap`，第三次 `face/tease` | `43-touch-tease-face.png`：眯起眼、头侧出现红色蒸汽状提示 |
| 脸部约 900 ms 长按 | 同点 `(360,400)` 按住 900 ms | `{"type":"touch","zone":"face","kind":"hug"}` | `42-touch-hug-face.png`：脸红、头侧爱心，保持站立 |

此前[移动端取景预验](../live2d-mobile-layout-2026-12-25/README.md)记录的三区域轻点和前后台返回继续有效，本轮没有重跑这些项目。上述手势是单页验收器里官方舞台代码的真实触摸事件，不等同于正式 DSH Go 客户端的区域命中与互动验收。

## 未覆盖范围

- 正式 Android 客户端导入、取景、触摸、前后台：**NOT RUN**（沿用既有记录；当前 x86_64 AVD 装不了 arm64 APK，若未来恢复专项，真机测试需获得 GUI 操作授权）。
- Windows 正式 DSH Go 舞台：**FAIL（先前记录，未改变）**；本轮没有重跑客户端。
- 真机、真实平板、GPU 渲染、长时间（>300 秒）耐久、内存总量（独立渲染进程）与所有新绘本动作：**NOT RUN**。
- 没有新的模型绑定、分层、动作文件或 Release；`v1.2.0-rc.1` 及其余资产保持原样。

## 证据文件

- 基线：`01-idle-720x1280.png`、`02-panel-open.png`、`03-panel-native-buttons.png`、`40-touch-baseline-idle-720x1280.png`。
- 动作极位：`10-act-wave_hello-peak.png`、`11-act-stretch-t1.15.png`、`11-act-work_focus-t1.15.png`、`11-act-cozy_idle-t1.80.png`、`11-act-cozy_idle-t2.05.png`、`11-act-curious_glance-t1.15.png`、`11-act-curious_glance-t2.25.png`、`11-act-sleepy_nod-t2.20.png`、`11-act-hum_soft-t1.60.png`、`11-act-hum_soft-t2.50.png`。
- 表情：`12-expr-{cheerful,bashful,puzzled,soft_smile,drowsy,singing_joy}.png`。
- 连续切换：`13-switch-actions-mid.png`、`13-switch-actions-end.png`、`13-switch-expressions-mid.png`、`13-switch-expressions-end.png`。
- 循环耐久：`20-endurance-cozy_idle-t{015,060,105,150}.png`、`20-endurance-hum_soft-t{015,060,105,150}.png`、`endurance-samples.json`。
- 平板尺寸：`30-tablet-portrait-1200x1920-idle.png`、`31-tablet-landscape-1920x1200-idle.png`、`32-tablet-landscape-1920x1200-wave.png`、`33-tablet-landscape-1920x1200-stretch.png`、`34-tablet-landscape-1920x1200-work_focus.png`、`36-tablet-portrait-1200x1920-wave.png`、`37-tablet-portrait-1200x1920-work_focus.png`、`38-tablet-portrait-1200x1920-stretch.png`。
- 触摸：`41-touch-pat-head.png`、`43-touch-tease-face.png`、`42-touch-hug-face.png`。
- 总览拼图：`review-motions.png`、`review-expressions.png`、`review-switch.png`、`review-endurance.png`、`review-tablet-landscape.png`、`review-tablet-portrait.png`、`review-touch.png`。
- 原始记录：`logcat-cold-start.txt`、`logcat-phone-valid.txt`（15:54:45–16:03:59 有效段，31 条命令记录）、`logcat-tablet.txt`（16:04:05–16:06:36，含 7 条平板动作命令）、`logcat-final-touch.txt`（16:06:39 起，含全部触摸回报）、`device-info.txt`、`meminfo-before-switch.txt`、`meminfo-after-switch.txt`。

## 现行使用边界

本页为 2026-12-25 的历史技术验证资料，测试结论仅对应当时的版本与环境。现行项目优先制作静态绘本，Live2D 暂停；保留既有模型、日志、截图、发行包及复现方法，不要求重新运行验收、补齐未测项目或发布新版本。恢复专项须另行明确安排。现行制作流程见[制作规范](../../../../docs/制作规范.md)。
