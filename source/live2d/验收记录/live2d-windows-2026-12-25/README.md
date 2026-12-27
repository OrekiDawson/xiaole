# Windows 正式 DSH Go 伙伴小屋验收

2026 年 12 月 25 日，Oreki-Desktop，Windows 11 专业工作站版 10.0.26300，原生 DSH Go 2.3.0+12230019。

候选包为 xiaojingtong-live2d-1.1.0-rc.1.zip，716,360 字节。导入前校验 SHA-256 为 ca317cea0da0881fee0721a4e404d7301c52326e69365bb68f4e57a4fd34c8cc。

| 验收项 | 结果 | 现场证据 |
| --- | --- | --- |
| 打开正式伙伴小屋 | PASS | Windows 客户端先切到前台，再由蜂巢内的应用原生页面链接进入。原选中角色为鲸鱼娘。见 [首次舞台状态](companion-open.png) 与[导入前伙伴列表](companion-settings.png)。 |
| 导入 ZIP | PASS | 「她 → 伙伴 → 添加伙伴 → 导入素材包」打开 Windows 选档对话框。提交候选后，「小鲸童 Deepy Boy」进入列表并被自动选中。见[导入入口](add-partner.png)与[导入后列表](roster-after-import.png)。 |
| 伙伴列表手动切换与恢复 | PASS | 依次从小鲸童手动切回鲸鱼娘、再切到小鲸童、最后恢复鲸鱼娘。列表选中项随操作变化。候选包留在列表内。见[手动选中小鲸童](roster-deepy-manual.png)与[最终列表](final-roster.png)。 |
| 小鲸童 Live2D 舞台显示 | FAIL | 导入后、手动重选及在舞台按「重试」均显示「她没能出来」。见[小鲸童舞台重试结果](deepy-retry-fail.png)。 |
| 默认鲸鱼娘 Live2D 舞台显示 | FAIL | 导入候选前，鲸鱼娘已经报同一错误。切回后继续报错。见[导入前状态](companion-open.png)与[恢复选中鲸鱼娘后](whale-stage-after-restore.png)。 |
| Live2D 表情和动作 | NOT RUN | 舞台未能显示可操作的 Live2D 模型。 |

客户端错误原文：角色加载失败（Null check operator used on a null value），试试重新导入素材包。

相同错误在导入候选前已出现，并且可在两位角色上复现。v2.3.0 的舞台通过 WebViewController 初始化，所查 Windows 插件注册表与实机安装目录未见 WebView 插件。这个线索指向 Windows 舞台初始化，尚缺异常堆栈来确认具体故障位置。

- [v2.3.0 舞台源码](https://github.com/ccch1mneyyy/dsh-go/blob/v2.3.0/app/lib/ui/companion/companion_stage.dart#L306)
- [v2.3.0 Windows 插件注册](https://github.com/ccch1mneyyy/dsh-go/blob/v2.3.0/app/windows/flutter/generated_plugin_registrant.cc)

整体结果为 Windows 正式客户端验收未通过。ZIP 导入及伙伴名单切换通过，舞台渲染失败。预发布候选保持原样。此前 Android AVD 单页结果继续独立记录。

## 后续：v1.2.0-rc.1 历史复验（2026-12-25）

同一原生 DSH Go `2.3.0+12230019` 又实跑了动作与表情扩充候选 `xiaojingtong-live2d-1.2.0-rc.1.zip`（722,337 B，SHA-256 `973a4247…17c8c8`）：导入 PASS，活动伙伴变为「小鲸童 Deepy Boy」，v1.1.0-rc.1 与 v1.2.0-rc.1 两个候选保留在 shelf；舞台仍报 `Null check operator used on a null value`，点「重试」仍是同一错误，状态联动、动作、表情 NOT RUN；切回鲸鱼娘后活动包恢复为内置伙伴，但她的舞台同样仍报错。完整证据与原始窗口可访问性文本见 [recheck-v1.2.0/README.md](recheck-v1.2.0/README.md)。

## 现行使用边界

本页为 2026-12-25 的历史技术验证资料，测试结论仅对应当时的版本与环境。现行项目优先制作静态绘本，Live2D 暂停；保留既有模型、日志、截图、发行包及复现方法，不要求重新运行验收、补齐未测项目或发布新版本。恢复专项须另行明确安排。现行制作流程见[制作规范](../../../../docs/制作规范.md)。
