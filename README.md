# 小鲸童 🐳

<p align="center">
  <a href="source/live2d/character-art/deepy-boy.png">
    <img src="source/live2d/character-art/deepy-boy.png" alt="穿蓝白连帽衫、胸前带鲸鱼图案的小鲸童" width="520">
  </a>
</p>

> 你好呀，我是小鲸童。🐳
>
> 我喜欢蓝色的海、会发光的星星、会唱歌的小耳机，还有每一件刚刚开始的事。忙碌时，我会把平板抱在手里认真陪伴；空下来时，也会挥挥手、伸个懒腰，等下一段小小的冒险。

小鲸童是一位好奇、开朗的小男孩伙伴。蓝白连帽衫上的鲸鱼图案像一枚通往海边的徽章，深蓝短裤、白袜和运动鞋则让他随时准备出发。这里收录了以他为主角的 Live2D 伙伴候选包，以及一套可以独立使用的像素桌宠。

## 一起到伙伴小屋去 ✨

Live2D 是小鲸童的主要作品形态。眨眼、呼吸和口型会让他在画面里轻轻动起来；开心、害羞、困惑三种表情，为不同心情留出小小的变化。挥手、抱着平板专注工作、舒展身体三段动作，则像一组藏在玩具箱里的日常片段。

<p align="center">
  <a href="evidence/live2d-avd-2026-12-25/f01-final-idle.png"><img src="evidence/live2d-avd-2026-12-25/f01-final-idle.png" alt="小鲸童在单页舞台上待机" width="48%"></a>
  <a href="evidence/live2d-avd-2026-12-25/final-native-motion-wave_hello.png"><img src="evidence/live2d-avd-2026-12-25/final-native-motion-wave_hello.png" alt="小鲸童挥手动作" width="48%"></a>
</p>
<p align="center">
  <a href="evidence/live2d-avd-2026-12-25/final-native-motion-work_focus.png"><img src="evidence/live2d-avd-2026-12-25/final-native-motion-work_focus.png" alt="小鲸童抱着平板专注工作" width="48%"></a>
  <a href="evidence/live2d-avd-2026-12-25/final-native-motion-stretch.png"><img src="evidence/live2d-avd-2026-12-25/final-native-motion-stretch.png" alt="小鲸童伸展动作" width="48%"></a>
</p>

目前提供的是 `v1.1.0-rc.1` 预发布候选包。它已经完成离线结构检查，并在 Android x86_64 单页环境中确认能够显示、眨眼、呼吸、说话、切换表情和试播动作。

在 Windows 桌面正式 DSH Go 2.3.0+12230019 上，ZIP 导入与伙伴列表的往返切换已实测通过；但导入前后鲸鱼娘和小鲸童都报「角色加载失败（Null check operator used on a null value），试试重新导入素材包。」，舞台无法显示，表情和动作尚不能试用。因此，这个版本还不能称作已经正式替代默认伙伴的稳定版本；详见 [Live2D 状态说明](docs/verification/LIVE2D-STATUS.md)。

[前往下载 Live2D 候选包](https://github.com/OrekiDawson/deepy-boy/releases/tag/v1.1.0-rc.1)

## 把小鲸童请进来 🎒

下载 `xiaojingtong-live2d-1.1.0-rc.1.zip` 后，在 DSH Go 中依次打开：

`更多 → 伙伴 → 添加伙伴 → 导入素材包`

选择下载的 ZIP 文件即可。若伙伴小屋提示无法导入，请保留提示内容，并查看 [Live2D 状态说明](docs/verification/LIVE2D-STATUS.md) 中的已知限制和后续兼容性信息。

DSH Go 原有的宠物和鲸鱼娘会继续保留在各自的选择列表中。Windows 正式客户端上已实测：导入后小鲸童会自动选中，可手动切回鲸鱼娘、再切到小鲸童，最终恢复鲸鱼娘，候选仍留在列表；但同一版本的鲸鱼娘与小鲸童在舞台上都出现了上述加载报错，舞台显示尚未通过。

## 口袋里的像素小伙伴 🎵

像素桌宠是小鲸童的附属版本：小小的身影会在屏幕上眨眼、思考、打字、举手庆祝，偶尔还会被音乐和小小的鲸鱼泡泡吸引。轻点、连点三次和拖动，都有对应的小反应。

<p align="center">
  <a href="assets/pixel/xiaojingtong-pet/preview/xiaojingtong_overview.png">
    <img src="assets/pixel/xiaojingtong-pet/preview/xiaojingtong_overview.png" alt="小鲸童像素桌宠动作总览" width="520" style="image-rendering: pixelated;">
  </a>
</p>
<p align="center">
  <img src="assets/pixel/xiaojingtong-pet/preview/xiaojingtong_demo.gif" width="240" height="270" alt="小鲸童像素桌宠动态预览" style="image-rendering: pixelated;">
</p>

[下载像素桌宠 v1.0.0](https://github.com/OrekiDawson/deepy-boy/releases/download/v1.0.0/xiaojingtong.zip)

像素桌宠请从 DSH Go 的“设置 → 宠物”导入。打开宠物选择器后，选择“导入”，再选中 `xiaojingtong.zip`。

如果应用提示“包里没找到 Live2D 模型”，说明当前位置是伙伴小屋。请回到“设置 → 宠物”后再导入像素桌宠包。

## 画室里还夹着几张新草稿 🎨

画室的墙上多了几张还没定稿的新画：小鲸童穿着蓝白运动服，抱着一本带音符的歌本，在暖白的纸面上微微笑；旁边是一张摇摇车的结构小样，把前铰轴、偏心轮、连杆和活动车身的位置仔细标了出来。

这些都还是候选和参考，没有被偷偷当作定稿。翻开[美术资产登记](assets/design/README.md)能看到它们，[角色设定与设计任务书](docs/CHARACTER.md)里记着下一步想做的事。

## 出发前的小提醒 🌟

- Live2D 候选包当前面向试用。Windows 正式 DSH Go 2.3.0+12230019：导入与伙伴名单切换通过，舞台显示失败（内置鲸鱼娘也报同一错误），触摸交互、动作试播和表情尚未实测；Android 正式客户端仍待确认。
- 像素桌宠已经完成离线格式与动画回放检查；客户端内的导入和状态切换尚未单独确认。
- 不同版本的 DSH Go 可能会影响导入体验。遇到问题时，请保留应用提示并参考 [验收与兼容性记录](docs/verification/LIVE2D-STATUS.md)。

## 素材与许可 📚

角色设定在 `docs/`，美术资产与可安装成品在 `assets/`，可编辑源工程在 `source/`。许可范围以仓库根目录的 [LICENSE](LICENSE) 及各素材目录内的许可证文件为准。

仓库中如含第三方代码、字体、工具或其原始声明，应继续遵守各自的许可与署名要求；这些内容不因本仓库的素材许可而改变。

想了解更多技术记录，可查看[文档导览](docs/README.md)、[Live2D 状态说明](docs/verification/LIVE2D-STATUS.md)、[单页验收记录](docs/verification/AVD-ACCEPTANCE-2026-12-25.md) 和[像素桌宠说明](docs/verification/VERIFICATION.md)。
