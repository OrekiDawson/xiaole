# Windows 正式客户端 v1.2.0-rc.1 复验（2026-12-25）

历史测试环境：Oreki-Desktop，Windows 11 专业工作站版 10.0.26300，原生 DSH Go `2.3.0+12230019`（`dsh_go.exe` 299,008 B，SHA-256 `e75c06fdc6b8536b605cb166b46202bb64edc54404c91bedac7b31c6539e44e6`）。复验对象为动作与表情扩充候选 `xiaojingtong-live2d-1.2.0-rc.1.zip`，722,337 B，SHA-256 `973a4247223a6b6abd9fe97da08e2615de6f0bc6aed6f6392c839f9f0417c8c8`。

此前已用 v1.1.0-rc.1 在同一 Windows 构建上实跑导入与名单切换，舞台报同一空值错误，见[上级目录的首次实跑记录](../README.md)与[只读定位](../../../../../docs/历史归档/验收记录/Windows舞台空值错误定位-2026-12-25.md)。本次只复验新动作包在该正式客户端上的实际结果，并记录内置伙伴与候选包均出现相同错误的事实；具体异常位置仍缺堆栈确认。

| 检查项 | 结果 | 本次现场事实 |
| --- | --- | --- |
| 打开正式伙伴小屋 | PASS | 经 DSH Go 应用内页面链接打开伙伴小屋；导入前当前伙伴为内置鲸鱼娘，界面显示「她没能出来」与空值错误。 |
| 导入 v1.2.0-rc.1 ZIP | PASS | 从「导入素材包」打开 Windows 原生文件选择框 `Select File`，选定仓库内已校验的 v1.2.0-rc.1 ZIP。导入后活动伙伴变为「小鲸童 Deepy Boy」，`deepy-boy.model3.json` 为 1786 B，含 6 个表情与 7 个动作；新入库的 shelf 摘要为 `6b6d3bfca2d628d176f296e599b15cfd`，旧 v1.1.0-rc.1（`617cff1683db770ba3076ee5463c3802`）仍保留。 |
| 小鲸童 v1.2.0 舞台显示 | FAIL | 导入后活动伙伴已是 v1.2.0，舞台仍显示「她没能出来」「角色加载失败（Null check operator used on a null value），试试重新导入素材包。」；点「重试」后仍是同一错误。 |
| 小鲸童 v1.2.0 状态联动、动作、表情 | NOT RUN | 舞台没有出现可操作的 Live2D 模型，未进入状态联动或「动作和表情」试播。包内确有 6 个表情和 7 个动作，但未在 Windows 正式客户端显示。 |
| 切回并恢复原伙伴 | PASS（仅名单选中与恢复） | 在「她」页对鲸鱼娘选择「请她进小屋」，活动包回到内置鲸鱼娘，列表显示鲸鱼娘「正在小屋里」；两个小鲸童条目仍在 shelf 中。鲸鱼娘舞台仍显示同一空值错误，Windows 原生舞台显示仍为 FAIL。 |

**Windows 结论：** v1.2.0-rc.1 的导入与伙伴名单往返切换成功，舞台显示仍失败，状态联动、动作、表情为未运行。升级候选 ZIP 没有改变内置鲸鱼娘也存在的客户端错误。复查安装目录的插件 DLL 与 `stage.js` 摘要同[只读定位](../../../../../docs/历史归档/验收记录/Windows舞台空值错误定位-2026-12-25.md)；上游 `v2.3.3` 与 `main`（2026-12-25 抓取，`9a2c6fe`）的 Windows 插件注册仍无 WebView 平台实现，`companion_stage.dart` 仍直接构造 `WebViewController`，最新 Windows 正式发布仍是 `v2.3.0`。没有修改 DSH Go、其配置、源码或模型包内容。复验结束后活动伙伴已恢复为鲸鱼娘，原候选 v1.1.0-rc.1 与 v1.2.0-rc.1 均保留在 shelf；v1.2.0-rc.1 保持预发布候选。

## 本次证据

- `windows-recheck-snapshot.txt`：安装版本与关键文件摘要、活动包、shelf 中原有 v1.1.0 与新增 v1.2.0 的 model3 字节数、摘要、表情与动作列表。
- `01-whale-restored-after-import-tree.txt`、`06-whale-restored-final-tree.txt`：恢复鲸鱼娘后的窗口可访问性文本，仍为空值错误页。
- `02-partner-list-after-restore-tree.txt`、`05-v1.2.0-partner-list-tree.txt`：切换前后的伙伴列表，活动项与两个 Deepy 条目可见。
- `03-v1.2.0-active-stage-error-tree.txt`、`04-v1.2.0-active-retry-error-tree.txt`：活动伙伴为 v1.2.0 时的舞台错误与「重试」后的同一错误。

取证说明：本次 CUA 窗口截图接口在该 app 上反复返回首帧缓存，未把旧画面当作新截图。复验原始证据为 Windows UI Automation 读取 DSH Go 窗口实时可访问性树后落盘的 UTF-8 文本，以及本机只读文件快照；首次 v1.1.0-rc.1 的 8 张真实界面截图仍在上级目录，原样保留。新候选的正式 Android 客户端可视舞台、状态联动与动作表情在当时仍未运行；单页结果见[AVD 复跑](../../live2d-avd-recheck-2026-12-25/README.md)。

现行项目以静态绘本为主，Live2D 暂停。保留本页的原始参数、日志与复现依据，不要求重跑实验、补齐未测项或发布新版；恢复由作者另行决定。
