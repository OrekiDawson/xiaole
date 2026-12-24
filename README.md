# 小鲸童 · Deepy Boy

> **主交付目标（2026-12-25 更正）**：可在 DSH Go「伙伴小屋」加载、替换舞台上鲸鱼娘的原创 Live2D 小男孩伙伴。**已完成 Live2D 候选包，并通过 Android 单页验收；已发布预发布候选版 [v1.1.0-rc.1](https://github.com/OrekiDawson/deepy-boy/releases/tag/v1.1.0-rc.1)。尚未完成 DSH Go 伙伴小屋导入验收，因此该预发布版不是正式验收通过的稳定版。** 详见 [LIVE2D-STATUS.md](LIVE2D-STATUS.md)。
>
> 本仓库现可下载的 `xiaojingtong.zip` 是**附属像素桌宠**，只能从「设置 → 宠物」导入，不能进入伙伴小屋，不代表 Live2D 主目标完成。

DSH Go 原创像素桌宠（附属成果）。蓝白连帽衫、胸前一枚鲸鱼徽章，是蜂巢里的小小指挥员。

[**下载桌宠 ZIP**](https://github.com/OrekiDawson/deepy-boy/releases/download/v1.0.0/xiaojingtong.zip) · [查看发行版](https://github.com/OrekiDawson/deepy-boy/releases/tag/v1.0.0) · [22 段动画总览](assets/pixel/xiaojingtong-pet/preview/xiaojingtong_overview.png)

![小鲸童的待机、工作和互动动画预览](assets/pixel/xiaojingtong-pet/preview/xiaojingtong_demo.gif)

平时眨眨眼，忙起来就抱出笔记本；有 Agent 一起干活时，他会举起平板当指挥员。闲久了会打盹，戳一戳、挠挠痒或把他拖起来，他都有不同反应。

## 怎么安装

1. 下载 `xiaojingtong.zip`，不用解压。
2. 打开 DSH Go，进入 **设置 → 宠物 → 选择器最后一格「导入」**，选中 ZIP。
3. 在宠物选择器里选 **小鲸童 Deepy Boy**。它是新增选项，想换回鲸鱼娘时重新选择即可。

> **看到「包里没找到 Live2D 模型」？** 请退出伙伴小屋，回到宠物设置，再选同一个 ZIP。小鲸童是**像素桌宠**，不是伙伴小屋的 Live2D 伙伴包；伙伴小屋只收 `.model3.json` + `.moc3` 资源包，请从「宠物」这一边导入。

> **兼容与验收**：像素包按 DSH Go v2.3.3 的格式制作，通过本机 2.3.0 自带的官方校验器（与 v2.3.3 规则一致）；22 段动画共 226 帧通过离线回放比对。手机端已核对 ZIP 哈希与附件一致，误从伙伴小屋导入时被正确拒绝；**正确入口的客户端导入、显示与状态切换仍待实测**，详见[验收记录](VERIFICATION.md)。

## 素材与许可

- [像素桌宠素材](assets/pixel/xiaojingtong-pet/)：成品 ZIP、`pack.json`、PNG 图集、绘制脚本、预览与复现说明。
- [角色设定](CHARACTER.md) · [动画状态表](STATE-MAP.md) · [素材与校验值](ASSET-MANIFEST.md) · [验收记录](VERIFICATION.md) · [Live2D 验收口径](LIVE2D-ACCEPTANCE.md) · [Live2D 状态](LIVE2D-STATUS.md) · [AVD 单页验收报告](AVD-ACCEPTANCE-2026-12-25.md) · [Live2D 预发布说明](RELEASE-LIVE2D-v1.1.0-rc.1.md) · [v1.0.0 像素版发行说明](RELEASE-v1.0.0.md)
- [7 张 SVG 姿态源稿](assets/full/)仅供设计参考，**不能导入伙伴小屋**。本版不包含 Live2D 伙伴包。

像素桌宠素材与脚本采用 CC BY 4.0（署名：听雨）；SVG 设计源稿采用 CC0 1.0。详见[许可](LICENSE)。角色设计与姿态源稿：流萤；官方规范核对：疏影；独立视觉复核：扶摇；像素桌宠与发布：听雨。
