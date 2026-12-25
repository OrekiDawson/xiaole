# D2 摇摇车后罩与驱动舱

这版沿用 R2 的 30° 曲柄姿态和第二轮精修的前铰。后罩远侧改为不透明壁，顶部露出向外增厚的罩沿。轴从远壁的低位座圈伸入观察窗，连接偏心盘中心 O。橙色连杆接偏心销 P，另一端接车架叉耳 Q。紫色内裙以连续折边和铆点接到绿色活动横梁，横梁随车架俯仰。

- [全身](review/kiddie-ride-d2-rear-paint-full.png)、[脸部](review/kiddie-ride-d2-rear-paint-face.png)、[90dp](review/kiddie-ride-d2-rear-paint-90dp-1x.png)、[车底特写](review/kiddie-ride-d2-rear-paint-chassis.png)
- [两极位对照](review/kiddie-ride-d2-rear-paint-limits.png)、[几何核对数据](review/kiddie-ride-d2-rear-paint-limits.json)、[远侧舱剖示](../../2026-12-25-d2-geometry/kiddie-ride-d2-joint-detail.png)
- [局部矢量稿](kiddie-ride-d2-rear-paint.svg)、[渲染裁片](kiddie-ride-d2-rear-paint-render.png)、[合成允许区](review/kiddie-ride-d2-rear-paint-rear-envelope.png)

在 R2 的 3,600 个曲柄相位上，裙板外侧到固定罩内壁横向净距为 0.21，裙板底边最低处高出座圈顶缘约 0.184。数值使用 R2 的示意单位。极位图与成图共用机位和部件位置，驱动箱在壁后的位置以剖示为准。全幅为 1952×2080，与上一张后罩稿比较，允许区外 3,775,339 个像素的 RGBA 四通道一致，脸部裁片逐字节相同。

用[投影脚本](../kiddie-ride-d2-rear-paint.py)加 `--closed-bay` 导出 SVG，分别用 30°、270.4° 和 90.3° 渲染成图和两极位。成图裁片以 1432×580 渲染后交给[合成脚本](../compose-kiddie-ride-d2-rear-paint.py)。本轮使用本地绘制。后罩边线和手绘前铰仍有笔触差异，待结合全幅确认融合程度。
