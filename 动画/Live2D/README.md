# 小乐 Live2D 交付与候选归档

新版 Live2D 制作和宿主验收暂缓，恢复时间由用户决定。恢复后仍以 DSH Go 的自然站立伙伴为目标，见[任务书](../../任务书.md)及[验收清单](../../docs/历史归档/验收记录/Live2D验收口径与操作清单.md)。本页下方是旧版与过渡包的实测、兼容和回退记录。

**历史预发布候选 `v1.2.0-rc.1`（2026-12-25）**。这是动作与表情扩充候选：在早期 `v1.1.0-rc.1` 的模型与 50 层绑定不变的基础上，新增 3 个原生表情与 4 个原生动作。它仍是早期蓝白连帽衫绑定底稿，**不是新版水粉绘本角色的外观定稿，也不是正式稳定版**。

- 仓库归档包 `dist/xiaojingtong-live2d-1.2.0-rc.1.zip`，**722,337 字节**，SHA-256 `973a4247223a6b6abd9fe97da08e2615de6f0bc6aed6f6392c839f9f0417c8c8`。
- 发布说明：[Live2D-v1.2.0-rc.1-发行说明.md](../../docs/历史归档/发行记录/Live2D-v1.2.0-rc.1-发行说明.md)。两版历史预发布的 GitHub Release 与 Tag 均已删除。
- 旧候选正式客户端实跑：Windows 2.3.0+12230019 导入/名单恢复 PASS、舞台 Null check FAIL（状态联动、动作、表情 NOT RUN）；Android 正式客户端 NOT RUN；Android x86_64 单页验收器 PASS（仅测试环境）。详见下方[正式端证据](#正式端证据与结论)。

## Xiaole 品牌重封装候选（2026-12-25）

本轮品牌迁移保留所有旧品牌预发布包的原字节：`dist/xiaojingtong-live2d-1.1.0-rc.1.zip`、`dist/xiaojingtong-live2d-1.2.0-rc.1.zip` 及对应 `packages/xiaojingtong-live2d-*` 不覆盖（保留旧包名以便追溯）。同时把历史候选 v1.2.0-rc.1 重新封装为 Xiaole 品牌候选：

- [xiaole-live2d-1.2.0-rc.1.zip](dist/xiaole-live2d-1.2.0-rc.1.zip)：**722,608 字节**，SHA-256 `5fa1f3b51501b9e73af8c8c7ffd61ed05f889171bc11fa9055321438c651111c`；解包见 [packages/xiaole-live2d-1.2.0-rc.1/](packages/xiaole-live2d-1.2.0-rc.1/character/character.json)。
- 与旧 v1.2.0-rc.1 包相比，**只改 `character.json` 的 `name`（小鲸童 Deepy Boy → 小乐 Xiaole）和 `source`（旧仓库 URL → `https://github.com/OrekiDawson/xiaole`）**；其余 17 个文件逐字节相同，内部模型文件名 `deepy-boy.model3.json`、`deepy-boy.moc3`、`deepy-boy.cdi3.json`、`deepy-boy.4096/` 按宿主兼容性研究保留旧内部路径，不盲目替换。
- 离线结构校验：`python tests/live2d/pack_check.py 动画/Live2D/dist/xiaole-live2d-1.2.0-rc.1.zip` → **PASS**（18 文件、6 表情/7 动作、MOC3 v6、4096×1024 贴图；输出 `name='小乐 Xiaole'`）。**未**在 Windows/Android 正式客户端或 AVD 重新导入/运行验收；下方正式端验收属于旧包字节的历史结果，不冒充新包运行态。新包仅本地品牌重封装候选，未上传 Release、未改旧 tag，不发布正式稳定版。

## 版本、校验与保留关系

| 版本 | 状态 | 包内文件 | 大小 | SHA-256 | 说明 |
| --- | --- | --- | ---: | --- | --- |
| **`v1.2.0-rc.1`** | **历史预发布（2026-12-25）** | 18 | 722,337 B | `973a4247223a6b6abd9fe97da08e2615de6f0bc6aed6f6392c839f9f0417c8c8` | 新增 3 原生表情 + 4 原生动作；旧 MOC3/贴图/绑定未改 |
| `v1.1.0-rc.1` | 历史预发布（仓库归档） | 11 | 716,360 B | `ca317cea0da0881fee0721a4e404d7301c52326e69365bb68f4e57a4fd34c8cc` | 首份 Live2D 候选 |
| 像素桌宠 `v1.0.0` | 正式发行（保留，不在本目录） | — | — | 见 [像素桌宠-v1.0.0-发行说明.md](../../docs/历史归档/发行记录/像素桌宠-v1.0.0-发行说明.md) | 独立发布，附属像素版本；未被本次覆盖 |

两版的 ZIP、解包资源和 Mochi 源工程均留在仓库。正式稳定版尚未发布。

## 当前内容

```text
动画/Live2D/
├─ README.md（本说明：版本、资源与状态索引）
├─ packages/
│  ├─ xiaojingtong-live2d-1.1.0-rc.1/character/  旧预发布解包资源（保留）
│  ├─ xiaojingtong-live2d-1.2.0-rc.1/character/  历史预发布解包资源
│  └─ xiaole-live2d-1.2.0-rc.1/character/  品牌重封装候选
└─ dist/
   ├─ xiaojingtong-live2d-1.1.0-rc.1.zip  旧预发布附件（保留）
   ├─ xiaojingtong-live2d-1.2.0-rc.1.zip  历史预发布附件
   └─ xiaole-live2d-1.2.0-rc.1.zip  品牌重封装候选
```

可编辑源工程统一在仓库 `source/live2d/`：`character-art/` 保存原画、分层、PSD 与导出脚本；`mochi-project/` 保存 v1.1.0 的 Mochi Maker 源工程；`mochi-project-1.2/` 保存扩充候选源工程；`rig/` 保存绑定命令、`motion-pack-01-commands.json` 与记录。离线检查在 `tests/live2d/`，单页验收器源码在 `tests/live2d/avd-harness/`。

### v1.2.0-rc.1 包内容

- 18 个 `character/` 文件：`character.json`、`deepy-boy.model3.json`、`deepy-boy.moc3`（MOC3 v6）、`deepy-boy.cdi3.json`、`deepy-boy.4096/texture_00.png`（4096×1024）、6 个 `expressions/*.exp3.json`、7 个 `motions/*.motion3.json`。**没有 `runtime/`、PSD、工程或脚本。**
- 模型规模：50 个 ArtMesh、20 个参数（18 个伙伴小屋标准参数，加作者参数 `ParamWaveArm` 与 `ParamWorkTablet`）。
- 原 v1.1.0 的 MOC3、贴图、cdi3、`character.json`、3 个旧表情与 3 条旧动作逐字节保留；只修改 `deepy-boy.model3.json` 引用并新增 3 个 `.exp3.json` 与 4 个 `.motion3.json`。
- 源由 `motion-pack-01-commands.json` 在 v1.1.0 基线工程的 Mochi Maker 0.1.1 上生成；源码、源工程与依赖说明均在 `source/live2d/`，工具本体不入库。

## 可用模型、动作与状态映射

### 模型自带表情（6）

- 旧：`cheerful`（开心）、`bashful`（害羞）、`puzzled`（困惑）。
- 新：`soft_smile`（柔和收敛的微笑）、`drowsy`（困倦半闭眼）、`singing_joy`（开心张口，无声）。

### 模型自带动作（7）

- 旧：`wave_hello`、`work_focus`、`stretch`。
- 新：`cozy_idle`（7.2 秒循环自然待机，含呼吸、轻摇、两次主动眨眼）、`curious_glance`（4.2 秒好奇左右张望）、`sleepy_nod`（5.6 秒困倦点头）、`hum_soft`（6.4 秒循环无声哼唱口型与轻摇）。

### 宿主映射与触发边界

- `character.json` 的宿主情绪映射只含旧三项：`happy → cheerful`、`shy → bashful`、`confused → puzzled`；宿主动作只配置 `wave`（`ParamWaveArm` 曲线）。
- **新增 3 个表情与 4 个动作是模型自带资源，不会随宿主情绪或工作状态自动播放**。它们在支持该界面的客户端「动作和表情 → 试一下」逐条试播，或由明确配置的 AI 标记触发；单页验收器通过 native 按钮触发，不能当作宿主自动联动。Windows 正式客户端因舞台 FAIL，正式端试播 NOT RUN。
- 伙伴小屋的 `idle / listening / thinking / speaking / sleeping` 等 mood 由舞台标准参数和 `stage.js` 驱动，不是本包新增资源。单页验收器向舞台发过这些 mood 命令并有日志/截图回应；正式客户端的自动状态联动未实测。
- `work_focus` 只是可试播动作，不代表宿主工作状态会自动触发；`wave` 是作者配置的动作曲线，不是宿主状态。
- 无音频文件、真实歌声/口型对轨、道具或摇摇车绑定、新分层；新版绘本水粉外观与完整动画不在本候选内。

## 正式端证据与结论

| 环境 | 结果 | 证据 |
| --- | --- | --- |
| 离线结构 `tests/live2d/pack_check.py` | **PASS**：18 文件、6 表情/7 动作、MOC3 v6、4096×1024 贴图、无 runtime | `tests/live2d/pack_check.py`；Release 说明 |
| Cubism Core 6.0.1 离线 `tests/live2d/motion_pack_check.cjs` | **PASS**：50 drawables/20 参数；新旧 7 动作/6 表情非零位移，采样不越界、循环闭合 | [source/live2d/验收记录/live2d-motion-pack-2026-12-25](../../source/live2d/验收记录/live2d-motion-pack-2026-12-25/README.md) |
| Android x86_64 单页验收器（非正式客户端） | **PASS（仅单页）**：1.0.1 与 1.0.2 均实跑；清数据冷启动导入 18 文件/864,394 B，ready 6 表情/7 动作、50 drawables/20 参数；实看新 3 表情、4 动作与 mood 命令响应；后期 `quality` 降至 0.5，`cozy_idle` 未捕全闭 | [motion-pack 证据](../../source/live2d/验收记录/live2d-motion-pack-2026-12-25/README.md)、[AVD 历史复跑](../../source/live2d/验收记录/live2d-avd-recheck-2026-12-25/README.md)、[取景/触摸预验](../../source/live2d/验收记录/live2d-mobile-layout-2026-12-25/README.md) |
| Windows 正式 DSH Go `2.3.0+12230019` | 导入与伙伴名单恢复 **PASS**（活动伙伴变为本候选，v1.1.0 与 v1.2.0 均在列表，切回鲸鱼娘恢复选中）；舞台显示 **FAIL**（`Null check operator used on a null value`，重试同错）；状态联动/动作/表情 **NOT RUN** | [Windows v1.2.0 复验](../../source/live2d/验收记录/live2d-windows-2026-12-25/recheck-v1.2.0/README.md)；首次 v1.1.0 实跑见[上级记录](../../source/live2d/验收记录/live2d-windows-2026-12-25/README.md) |
| Android 正式客户端 / 实体手机 | **NOT RUN**。官方 v2.3.3 APK 仅 `arm64-v8a`，当前 x86_64 AVD 安装返回 `INSTALL_FAILED_NO_MATCHING_ABIS`；当时手机测试成员无点按/截图 DSH Go 自身界面的权限；若恢复专项，需授权 GUI 真机验收 | [LIVE2D-STATUS](../../docs/历史归档/验收记录/Live2D站立伙伴与历史验收记录.md)、[LIVE2D-ACCEPTANCE](../../docs/历史归档/验收记录/Live2D验收口径与操作清单.md) |

Windows 的 Null check 在导入前内置鲸鱼娘就存在，不是本候选引起的；当时查阅的上游 `v2.3.3` 与 2026-12-25 的 `main` 的 Windows 插件注册仍无 WebView 平台实现，舞台仍直接构造 `WebViewController`。在官方提供含 Windows WebView（或后备舞台）的构建之前，换模型包不会消除它。本候选留作历史记录。

## 导入方式

使用 DSH Go **伙伴小屋 → 更多 → 伙伴 → 添加伙伴 → 导入素材包**，选择 `dist/xiaojingtong-live2d-1.2.0-rc.1.zip`。不是「设置 → 宠物」——那里只用于附属像素桌宠。若只想离线验收，可先在「更多 → 适配这个模型」关闭「导入新模型时自动适配」，不要点 AI 适配。

历史测试中的 Windows 正式客户端可导入并切换伙伴，但舞台报错，见上；完整手工验收清单与口径见 [Live2D验收口径与操作清单.md](../../docs/历史归档/验收记录/Live2D验收口径与操作清单.md)。

## 回滚与保留

- 需要恢复原伙伴：在「她 → 伙伴」选择内置鲸鱼娘并点「请她进小屋」；Windows v1.2.0 复验后已实测恢复选中为鲸鱼娘，旧候选与原始伙伴均保留。
- 需要退回旧候选：使用保留的 `v1.1.0-rc.1` 附件重新导入，或在伙伴列表中选择旧条目（本次仅实测切回内置鲸鱼娘，未单独复跑把旧 Deepy 条目设为活动）。
- 不要手工删除 DSH Go 数据目录或覆盖用户现有素材；列表中的「从手机上移除」入口本次未实跑。若需在客户端卸载后再试，请先确认已保留 ZIP 与源工程。
- 仓库保留旧预发布包、源工程、分层与历史截图。

## 边界与校验

- ZIP 只含 `character/` 运行资源；目标客户端的官方内置 Cubism Web Framework 5-r.5 + Core 6.0.1 由 App 提供，自带 `runtime/` 哈希不一致会被拒收，因此不随包提供运行库。
- 不复制或修改内置鲸娘模型；不使用第三方样例或静态图片冒充小鲸童。`work_focus` 与新增 native 动作不会被宿主状态自动触发（见上）。
- 校验命令：`python tests/live2d/pack_check.py 动画/Live2D/dist/xiaojingtong-live2d-1.2.0-rc.1.zip`（静态结构/引用/贴图/moc3 头版本；不等于 Core 或客户端验收）。
- 许可：包内 `character.json` 标注项目授权内私有测试，不授权公开再分发；美术与源工程为项目原创成果。Mochi Maker 及其他上游工具有各自许可证，未复制进包内。

## 历史未完成事项（暂停期间不安排补做）

- Windows 正式 DSH Go 2.3.0+12230019：导入与名单恢复 PASS；舞台显示 FAIL（内置鲸鱼娘同样报错），状态联动、动作、表情、触摸分区、取景试播 NOT RUN。若未来恢复专项，应先确认上游 Windows 舞台修复情况再决定复验。
- Android 正式客户端/实体手机（Android 16 / arm64）导入、舞台显示、触摸、联动与恢复原伙伴 NOT RUN；Android x86_64 单页结果不代替正式客户端。逐动作视觉定量、长时间待机与性能未测。
- 新版水粉绘本角色外观、新分层、真实声音/口型对轨、摇摇车/道具绑定未进入本候选；详见 [Live2D-v1.2.0-rc.1-发行说明.md](../../docs/历史归档/发行记录/Live2D-v1.2.0-rc.1-发行说明.md)。
