# assets/live2d —— Live2D 主交付目录

**动作/表情扩充候选 `v1.2.0-rc.1`（2026-12-25）**：在原 `v1.1.0-rc.1` 模型与 50 层绑定不变的基础上，新增 3 个原生表情（`soft_smile` 柔和微笑、`drowsy` 困倦、`singing_joy` 开心哼唱）与 4 个原生动作（`cozy_idle` 自然待机、`curious_glance` 好奇张望、`sleepy_nod` 困倦点头、`hum_soft` 无声哼唱）。新 ZIP 722,337 B、SHA-256 `973a4247223a6b6abd9fe97da08e2615de6f0bc6aed6f6392c839f9f0417c8c8`，在 `dist/xiaojingtong-live2d-1.2.0-rc.1.zip`；解包资源在 `packages/xiaojingtong-live2d-1.2.0-rc.1/`，Mochi 源在 `source/live2d/mochi-project-1.2/`，命令在 `source/live2d/rig/motion-pack-01-commands.json`。离线结构、Cubism Core、复用官方舞台代码的 Android x86_64 单页验收器实测新增动作/表情可见；**正式 DSH Go 客户端（Windows/Android）对 v1.2.0-rc.1 NOT RUN，Windows 对 v1.1.0-rc.1 的舞台 Null check 问题仍须另卡复验**。证据：[evidence/live2d-motion-pack-2026-12-25/README.md](../../evidence/live2d-motion-pack-2026-12-25/README.md)。旧 `v1.1.0-rc.1` 预发布包、ZIP 与源工程保留不动。

当前已有原创小鲸童 Live2D 候选包，并已通过离线静态检查、Cubism Core 6.0.1 参数/顶点验证及 Android x86_64 单页面验收器实测。**Windows 正式 DSH Go 2.3.0+12230019 已于 2026-12-25 实跑：ZIP 导入、名单手动往返切换与恢复鲸鱼娘通过；但导入前鲸鱼娘与导入后小鲸童均报 Null check 加载错误，舞台显示 FAIL，表情/动作 NOT RUN。** 因此当前仍为预发布候选 `v1.1.0-rc.1`，不是正式稳定版。附属像素桌宠在 `assets/pixel/`，与这里分开。

## 当前内容

```text
assets/live2d/
├─ README.md（本说明）
├─ packages/
│  ├─ xiaojingtong-live2d-1.1.0-rc.1/character/  既有候选解包资源
│  └─ xiaojingtong-live2d-1.2.0-rc.1/character/  新增动作/表情候选解包资源
└─ dist/
   ├─ xiaojingtong-live2d-1.1.0-rc.1.zip  既有可导入伙伴候选包（保留）
   └─ xiaojingtong-live2d-1.2.0-rc.1.zip  动作/表情扩充候选包（最新）
```

本目录只放 Live2D 的美术成品、运行资源与发布包。可编辑源工程统一在仓库的 `source/live2d/`：`character-art/` 保存原画、分层、PSD 与导出脚本，`mochi-project/` 保存 v1.1.0 的 Mochi Maker 源工程，`mochi-project-1.2/` 保存动作/表情扩充候选的源工程，`rig/` 保存绑定命令、动作包命令与记录。离线结构检查在 `tests/live2d/pack_check.py`，动作/表情的 Core 与参数采样脚本在 `tests/live2d/motion_pack_check.cjs`，Android 单页验收器在 `tests/live2d/avd-harness/`。

- 候选包（与工作目录 `deepy-boy-live2d-candidate.zip` 字节相同）：716,360 字节，SHA-256 `ca317cea0da0881fee0721a4e404d7301c52326e69365bb68f4e57a4fd34c8cc`。
- 包内共 11 个文件：`character.json`、`deepy-boy.model3.json`、`deepy-boy.moc3`（MOC3 v6）、`deepy-boy.cdi3.json`、`deepy-boy.4096/texture_00.png`（4096×1024）、3 个 `expressions/*.exp3.json`、3 个 `motions/*.motion3.json`。**没有 `runtime/`、PSD、工程或脚本。**
- 模型规模：50 个 ArtMesh、20 个参数（18 个伙伴小屋标准参数，加 `ParamWaveArm` 与 `ParamWorkTablet`）、3 个表情（`cheerful`、`bashful`、`puzzled`）、3 个独立动作（`wave_hello`、`work_focus`、`stretch`）。
- 源工程使用 Mochi Maker 0.1.1（上游提交 `3974fe221d6fcbd8036bf67a31a929ef62e05431`），以 `rig-01-commands.json` 至 `rig-04-commands.json` 依次构建；原始美术未改。工具本体不放入本目录，仅记录来源与使用提交。
- **v1.2.0-rc.1 动作/表情扩充候选**：18 个 `character/` 文件（722,337 B），含共 6 个表情（新增 `soft_smile`、`drowsy`、`singing_joy`）与 7 条动作（新增 `cozy_idle`、`curious_glance`、`sleepy_nod`、`hum_soft`）；模型规模仍是 50 ArtMesh/20 参数。由 `motion-pack-01-commands.json` 在 v1.1.0 基线工程上生成，已在 AVD 单页验收器实测，正式 DSH Go 客户端未验；详见上方证据链接。

## 导入方式

使用 DSH Go **伙伴小屋 → 更多 → 伙伴 → 添加伙伴 → 导入素材包**，选择 `dist/xiaojingtong-live2d-1.1.0-rc.1.zip`。不是「设置 → 宠物」——那里只用于附属像素桌宠。

正式客户端已有一轮 Windows 实跑：导入与名单往返切换 PASS、舞台显示 FAIL（鲸鱼娘同样报错），表情/动作 NOT RUN；详见 [Windows 验收记录](../../evidence/live2d-windows-2026-12-25/README.md)。Android 单页面验收只证明模型在该测试环境中可以加载和响应，不能代替正式 DSH Go 客户端验收。验收记录见 `docs/verification/AVD-ACCEPTANCE-2026-12-25.md`、`evidence/live2d-avd-2026-12-25/` 和 [`RELEASE-LIVE2D-v1.1.0-rc.1.md`](../../docs/releases/RELEASE-LIVE2D-v1.1.0-rc.1.md)；其余状态与口径见 [Live2D 状态说明](../../docs/verification/LIVE2D-STATUS.md)。

## 边界与校验

- ZIP 只含 `character/` 运行资源；DSH Go 固定内置 Cubism Web Framework 5-r.5 + Core 6.0.1，自带 `runtime/` 哈希不一致会被拒收，因此不随包提供运行库。
- 不复制或修改内置鲸娘模型；不使用第三方样例或静态图片冒充小鲸童。`work_focus` 是独立模型动作，不代表宿主工作状态会自动触发；`ParamWaveArm`/`ParamWorkTablet` 是作者参数。
- 发布前运行：`python tests/live2d/pack_check.py assets/live2d/dist/xiaojingtong-live2d-1.1.0-rc.1.zip`（离线结构/引用/贴图/moc3 头版本检查；不等于 Core 或客户端验收）。
- 许可：包内 `character.json` 标注项目授权内私有测试，不授权公开再分发；美术与源工程为项目原创成果。Mochi Maker 及其他上游工具有各自许可证，未复制进包内。

## 尚未完成

- Windows 正式 DSH Go 2.3.0+12230019：ZIP 导入、名单切换与恢复鲸鱼娘 PASS；舞台显示 FAIL（导入前鲸鱼娘与导入后小鲸童均报 Null check 错误），表情、动作、触摸分区、动作表情试播、取景 NOT RUN。
- Android 正式客户端、实体手机（Android 16 / arm64）验收、SAF 文件选择器交互、逐动作视觉定量：未测；详见预发布说明。
