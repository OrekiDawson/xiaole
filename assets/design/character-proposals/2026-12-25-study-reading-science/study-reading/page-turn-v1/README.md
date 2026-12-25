# 小乐阅读 · 抬页校样

小乐一手压住绘本，一手捏着画有蓝雀的纸页。沿用[阅读高清候选](../study-reading-01-clean-wall.png)，从原画姿势试做抬页和缓回。翻动时捏页手与纸页共用接触点，纸页越靠近书脊，位移越小。

![阅读原画与抬页极位的对照](exports/contact-sheet.webp)

[播放 3.5 秒无声校样](exports/page-lift.webp)。停读约 2.75 秒，抬页并回到原位约 0.75 秒。左格青线标出书脊，橙点标出压书手、捏页位置和页角。捏页位置在最高点附近向右约 7 像素、向上约 15 像素。

## 图层和锚点

五个 RGBA 图层均为 960 × 395 像素。合到 1664 × 2496 原画时，左上角放在 `(385, 1020)`，从底到顶依次叠放。

1. [场景可见层](exports/scene-visible.png)
2. [书本和未翻的跨页](exports/book-visible.png)
3. [弯起的纸页](exports/page-visible.png)
4. [捏页手](exports/pinching-hand.png)
5. [压书手](exports/supporting-hand.png)

[描边与锚点](trace.json)使用原接触校样坐标 `(385, 1050)`。导出裁切向上留出 30 像素供抬手，图层坐标相应加 30。书脊两端、捏页位置、页角、压住纸面的手指和袖口接点均可编辑。[露出区域补片](exports/page-lift-underfill.png)来自邻近原画像素，适合本次小幅预演。

使用 Pillow、NumPy 和 OpenCV 运行 `python3 build.py` 可重建派生素材。[核验结果](exports/verification.json)记录静态全幅逐像素还原、压书手保持原位、捏页接触点同步位移，以及 WebP 实际解码的循环时长。

这是阅读场景的局部候选。完整翻页需要补绘纸页背面、页下跨页和右手后方的袖口，再制作越过书脊、松手和贴页的姿势。独立美术审阅与 Live2D 绑定待接续。
