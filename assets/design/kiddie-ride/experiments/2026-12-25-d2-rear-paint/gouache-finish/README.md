# D2 后罩水粉贴色校样

沿用封闭驱动舱稿的 R2 结构，以正式绘本水粉参考集中的《玩木制小火车》校准纸纹。取原画背景的灰度纹理，在既有后罩裁片局部补画柔和的亮面、底座接触影和紫裙反光。橙杆、O/P/Q、固定座圈及罩沿仍沿用同一姿态和投影。处理的是已有插画中的后罩，使用本地贴色与合成。

- [调整前车底](../closed-bay/review/kiddie-ride-d2-rear-paint-chassis.png)和[调整后车底](kiddie-ride-d2-gouache-chassis.png)
- [全身](kiddie-ride-d2-gouache-full.png)、[脸部](kiddie-ride-d2-gouache-face.png)、[90dp](kiddie-ride-d2-gouache-90dp-1x.png)
- [R2 两极位](../closed-bay/review/kiddie-ride-d2-rear-paint-limits.png)和[封闭驱动舱说明](../closed-bay/README.md)

全幅 1952×2080。与封闭驱动舱稿比较，改动 197,049 个像素，全画幅 3,775,339 个保护像素 RGBA 一致，脸部裁片字节一致。[合成脚本](finish-kiddie-ride-gouache.py)使用 Pillow 与 NumPy，可从同仓固定参考提交复跑。四张导出连续两次复跑一致。放大仍可辨后罩较规整的几何边缘，需结合全幅和极位完成静态验收。
