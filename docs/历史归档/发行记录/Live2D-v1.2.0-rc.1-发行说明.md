# 小乐早期 Live2D v1.2.0-rc.1 历史发行说明

> 原预发布说明归档。Release 与 Tag 已撤销，原附件名称、哈希及包内身份保留；下述操作仅记录当时流程。

小鲸童的 Live2D 伙伴候选又多了一点日常的小动作。这是一份 **预发布候选**：仍使用早期蓝白连帽衫的绑定底稿，不是新版水粉绘本角色的外观定稿。它在 `v1.1.0-rc.1` 的 50 个 ArtMesh、20 个参数与原有表情、动作上，只增加了 3 个原生表情和 4 个原生动作；MOC3、贴图、旧表情、旧动作与模型绑定保持原字节不变。

## 文件与校验

- 附件：`xiaojingtong-live2d-1.2.0-rc.1.zip`，**722,337 字节**，SHA-256 `973a4247223a6b6abd9fe97da08e2615de6f0bc6aed6f6392c839f9f0417c8c8`。
- 包内 18 个 `character/` 文件：`character.json`、`deepy-boy.model3.json`、`deepy-boy.moc3`（MOC3 v6）、`deepy-boy.cdi3.json`、`deepy-boy.4096/texture_00.png`（4096×1024）、6 个 `expressions/*.exp3.json`、7 个 `motions/*.motion3.json`。**不含 `runtime/`、工程、PSD、脚本或密钥。**
- 旧 `v1.1.0-rc.1` 预发布附件（716,360 字节，SHA-256 `ca317cea0da0881fee0721a4e404d7301c52326e69365bb68f4e57a4fd34c8cc`）与像素桌宠 `v1.0.0` 均原样保留，不覆盖、不替换。

## 当时的导入方式

下载压缩包后，在 DSH Go 中依次打开：

`更多 → 伙伴 → 添加伙伴 → 导入素材包`

选择 `xiaojingtong-live2d-1.2.0-rc.1.zip`。如果只想离线试播，可先在「更多 → 适配这个模型」关闭「导入新模型时自动适配」，不要点 AI 适配。导入入口不是「设置 → 宠物」，后者只用于像素桌宠。

## 新增了什么

| 资源 | 类型 | 内容 |
| --- | --- | --- |
| `soft_smile` | 原生表情 | 比原有开心更收敛的柔和微笑，眼形放松 |
| `drowsy` | 原生表情 | 双眼半闭、困倦下垂的表情 |
| `singing_joy` | 原生表情 | 开心地张口微笑的静态表情，无声 |
| `cozy_idle` | 原生动作（7.2 秒循环） | 自然待机：缓慢呼吸、轻摇、小幅点头，含两次主动眨眼 |
| `curious_glance` | 原生动作（4.2 秒） | 好奇地左望、右望，头和视线跟随，随后回正 |
| `sleepy_nod` | 原生动作（5.6 秒） | 困倦点头：眼睑慢慢垂下，头下垂后轻抬 |
| `hum_soft` | 原生动作（6.4 秒循环） | 无声哼唱口型与轻摇，无音频文件 |

原有 `cheerful`、`bashful`、`puzzled` 三个表情和 `wave_hello`、`stretch`、`work_focus` 三个动作仍在包内。

## 已经实测到什么程度

- **离线结构通过**：`tests/live2d/pack_check.py` 确认 18 个文件、6 表情/7 动作、MOC3 v6、4096×1024 贴图、无自带 runtime。
- **Cubism Core 6.0.1 离线验证通过**：50 drawables、20 参数；新旧表情/动作的顶点位移非零且采样不越界，`cozy_idle` 与 `hum_soft` 首尾参数闭合。Core 数值不等于客户端显示。
- **Android x86_64 单页验收器（测试工具，不是正式客户端）通过**：清数据冷启动导入后 ready 显示 6 表情/7 动作；实看 `soft_smile`、`drowsy`、`singing_joy`、`curious_glance`、`cozy_idle`、`sleepy_nod`、`hum_soft` 产生可见变化；`thinking`、`listening`、`speaking`、`idle` 的舞台 mood 命令有日志与截图响应。后期软件渲染下自适应 `quality` 降到 0.5；`cozy_idle` 只捕到眼睑回收中段，未捕到完全闭眼瞬间。
- **Windows 正式 DSH Go 2.3.0+12230019 复验**：导入 `v1.2.0-rc.1` **通过**，活动伙伴变为「小鲸童 Deepy Boy」，`v1.1.0-rc.1` 与 `v1.2.0-rc.1` 都留在伙伴列表中；舞台仍显示「角色加载失败（Null check operator used on a null value），试试重新导入素材包。」，点「重试」仍是同一错误。舞台显示 **FAIL**，状态联动、动作、表情 **NOT RUN**。切回内置鲸鱼娘后活动伙伴恢复，但她的舞台也报同一错误。
- **Android 正式客户端 NOT RUN**：官方 v2.3.3 APK 只含 `arm64-v8a`，当前 x86_64 AVD 安装返回 `INSTALL_FAILED_NO_MATCHING_ABIS`；m9k8v 手机端 Agent 没有 DSH Go 自身界面的点按/截图权限。需要持 GUI 的验收人在 arm64 真机补跑。Windows 的 Null check 是客户端舞台问题（导入前内置鲸鱼娘也报同一错误），不是本候选包独有。

因此 **`v1.2.0-rc.1` 当时仅作为预发布候选**，不是正式稳定版，也没有经过实体 Android 正式客户端验收。证据见仓库 `source/live2d/验收记录/live2d-motion-pack-2026-12-25/`、`source/live2d/验收记录/live2d-windows-2026-12-25/recheck-v1.2.0/`、`source/live2d/验收记录/live2d-avd-recheck-2026-12-25/` 与 `source/live2d/验收记录/live2d-mobile-layout-2026-12-25/`。

## 动作与状态映射的边界

- `character.json` 中宿主情绪只映射到旧三项：`happy → cheerful`、`shy → bashful`、`confused → puzzled`；宿主动作只有 `wave`（`ParamWaveArm` 曲线）。
- 新增的三个表情和四个动作是模型自带资源，**不会随宿主状态自动播放**；在支持的客户端里用「动作和表情 → 试一下」逐条试播，或由明确配置的 AI 标记触发。Windows 正式客户端舞台无法显示，因此正式端试播未运行；单页验收器的按钮结果不等于宿主自动联动。
- 伙伴小屋的 `idle / listening / thinking / speaking / sleeping` 等 mood 由舞台标准参数驱动，不是本包的新资源；单页验收器发过 mood 命令，但正式客户端的自动状态联动未实测。`work_focus` 同样只是可试播动作，不代表宿主工作状态。
- 包内没有音频、歌声口型对轨、道具或摇摇车绑定；也没有 3D 玩具互动的新分层。

## 兼容性与回滚

- 目标是带官方内置 Cubism Web Framework 5-r.5 与 Core 6.0.1 的 DSH Go 伙伴小屋。作者包不携带 runtime；自带 runtime 会被校验拒收。当前只在 DSH Go Windows 2.3.0 与桌面 Android x86_64 单页验收器上实跑，其他平台与版本未验证。
- 本次没有改动 DSH Go 客户端源码、安装或用户数据。Windows 复验结束后活动伙伴已恢复为内置鲸鱼娘，两个小鲸童候选仍留在列表；原始 `v1.1.0-rc.1` ZIP、解包资源与 Mochi 源工程都保留在仓库。
- 想回退：在「她 → 伙伴」选择内置鲸鱼娘并点「请她进小屋」（Windows 已实测恢复选中）；如需回到旧 Live2D 候选，可重新导入保留的 `v1.1.0-rc.1` ZIP，或在列表中选择旧条目（本次仅实测切回内置鲸鱼娘，未单独复跑「把旧 Deepy 条目设为活动」）。不要手工删除 DSH Go 数据目录。列表的「从手机上移除」入口本次未实跑。
- 如果舞台仍报 Null check，先切回或保留鲸鱼娘即可保留原有伙伴；在官方提供含 Windows WebView 平台实现（或后备舞台）的构建之前，换模型包不会消除该错误。

## 给后续版本的已知事项

- 新版绘本水粉角色的外观、分层和完整动画尚未进入本候选；本包仍是早期连帽衫绑定底稿。
- 待实机补测：Android 正式客户端的导入、待机取景、触摸分区、状态联动、动作表情试播与恢复原伙伴；Android 实体机性能、长时间待机与前后台切换；其他平台。
- 完整验收口径与逐项结果见 `docs/历史归档/验收记录/Live2D验收口径与操作清单.md`、`docs/历史归档/验收记录/Live2D站立伙伴与历史验收记录.md`；资源与版本索引见 `动画/Live2D/README.md`。

## 现行取用边界

保留50 ArtMesh、20参数、6表情、7动作及全部历史验收结果。旧包不是新版水粉角色的绑定基准；正式客户端舞台 FAIL、Android 正式端 NOT RUN 不因离线通过而改变。Live2D 暂缓，不自动恢复发行、安装、适配或补测。现行创作见[制作规范](../../制作规范.md)。
