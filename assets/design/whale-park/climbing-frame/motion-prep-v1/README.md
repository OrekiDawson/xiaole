# 小乐攀爬网 · 动作准备

沿用通过 DeepSeek 实看的 [1584×2816 局部修复原画](../static-local-01/repair/final/whale-park-climbing-refined-1584x2816.png)。[原始图、局部编辑和审阅记录](../static-local-01/README.md)随档保留。

![攀爬网换手换脚接触校样](exports/climbing-contact-keys.webp)

第一格标出原画的两处握绳和两处踩绳。后八格用黄色表示左侧手脚，青色表示右侧手脚。实心圆表示接触已建立，空心圆表示该手或脚正在换点。2.98 秒内依次换左手、左脚、右手、右脚，每次只释放一个接触点，其他三点保持。首尾处于不同高度，这段可用于完整上攀的中段。

- [接触和架体锚点](anchors.json)使用 594×1056 描画坐标，乘 8/3 对应 1584×2816 原画。原画锚点、上一行目标点和待绘动作节点分别可编辑。进入、从地垫起步和逐脚回垫可参考[四姿势比例源](../reference/README.md)。
- [完整人物透明层](exports/xiaole-visible.png)以及[头部](exports/head.png)、[上衣与手臂](exports/jacket-and-arms.png)、[短裤](exports/shorts.png)、[左腿鞋袜](exports/left-leg-and-shoe.png)、[右腿鞋袜](exports/right-leg-and-shoe.png)均保留原图坐标。[场景可见层](exports/scene-visible.png)留出人物遮挡区，[独立设施稿](../reference/whale-park-climbing-frame-prop.png)提供承重网、支架和软垫几何。
- [可编辑描边](trace.json)和 [重建脚本](build.py)使用 Pillow。运行 `python build.py` 可重建派生文件。脚本验证五个人物切层与场景静止合成逐像素还原，以及每次换点保留三个接触点。

当前交付为可见分层和动作取点。接续动画时先补人物遮挡下的绳网、软垫和身体重叠部位，再拆前臂、手掌及衣袖，在穿过绳网的握点分前后遮挡。动态绘制需按上攀关键姿势复核肢体长度、重心、鞋底压绳及绳索回弹。当前场景层保留纸面供对照，移动端合成需另外导出无纸面底图；像素版可优先保留三点支撑剪影与鞋底/绳索明暗差。当前尚无动态成片、Live2D 绑定或像素发布包。
