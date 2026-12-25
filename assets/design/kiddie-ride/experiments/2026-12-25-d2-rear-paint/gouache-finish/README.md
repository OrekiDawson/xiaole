# D2 后罩水粉贴色校样

沿用封闭驱动舱稿的 R2 结构，以正式绘本水粉参考集中的《玩木制小火车》校准纸纹。取原画背景的灰度纹理，在既有后罩裁片局部补画柔和的亮面、底座接触影和紫裙反光。橙杆、O/P/Q、固定座圈及罩沿仍沿用同一姿态和投影。处理的是已有插画中的后罩，使用本地贴色与合成。

- [调整前车底](../closed-bay/review/kiddie-ride-d2-rear-paint-chassis.png)和[调整后车底](kiddie-ride-d2-gouache-chassis.png)
- [全身](kiddie-ride-d2-gouache-full.png)、[脸部](kiddie-ride-d2-gouache-face.png)、[90dp](kiddie-ride-d2-gouache-90dp-1x.png)
- [R2 两极位](../closed-bay/review/kiddie-ride-d2-rear-paint-limits.png)和[封闭驱动舱说明](../closed-bay/README.md)

全幅 1952×2080。与封闭驱动舱稿比较，改动 197,049 个像素，全画幅 3,775,339 个保护像素 RGBA 一致，脸部裁片字节一致。[合成脚本](finish-kiddie-ride-gouache.py)使用 Pillow 与 NumPy，可从同仓固定参考提交复跑。四张导出连续两次复跑一致。放大仍可辨后罩较规整的几何边缘，需结合全幅和极位完成静态验收。

## 底座接缝修订

沿底座上表面的残余暗线补色，取暗线两侧的原图颜色与细纹做过渡。新增允许区 2,106 像素，全部位于底座内部的窄带。与上一候选比较，仅 3,188 个像素改变。新允许区外 3,773,233 个像素 RGBA 一致，脸部裁片仍逐字节一致。

- [全身](seam-v2/kiddie-ride-d2-gouache-full.png)、[脸部](seam-v2/kiddie-ride-d2-gouache-face.png)、[90dp](seam-v2/kiddie-ride-d2-gouache-90dp-1x.png)、[车底](seam-v2/kiddie-ride-d2-gouache-chassis.png)和[允许区](seam-v2/kiddie-ride-d2-gouache-envelope.png)
- 按 [R2 两极位](../closed-bay/review/kiddie-ride-d2-rear-paint-limits.png)和[远侧舱剖示](../../2026-12-25-d2-geometry/kiddie-ride-d2-joint-detail.png)核对，前铰双支承、双套筒、O/P 分离、P–Q 连杆、远壁座圈和内裙横梁均与上一候选一致。罩口及内裙间隙沿用 R2 示意几何。
- 全幅和 90dp 校样中，角色、服装、玩具、车壳和控制面板沿用原稿。放大车底时仍可看出后罩和前铰的笔触差异，后罩水粉稿作为静态候选交付，最终审美确认另行记录。
- 运行 `python finish-kiddie-ride-gouache.py --deck-seam --output seam-v2` 可重建。省略参数仍重建上版四张校样。
