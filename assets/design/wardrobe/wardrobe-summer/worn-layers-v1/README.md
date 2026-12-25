# 柑橘夏装 · 试穿分层

沿用[已归档的夏装试穿候选](../xiaole-wardrobe-summer-01.png)。服装可见部分按原画边缘拆成四组，记录实际穿着时的轮廓和接点，可与[平铺透明部件](../flat-lay-parts/parts.json)对照。双鞋保留原画中的各自朝向。

![原画、穿着接点与四组可见服装叠放校样](exports/fit-sheet.webp)

- [柑橘短袖](exports/shirt.png) · [深青短裤](exports/shorts.png) · [灰袜](exports/socks.png) · [包头凉鞋](exports/sandals.png)
- [试穿剩余画面](exports/figure-and-paper-visible.png)保留角色可见皮肤、头发、纸面与落地影。五张 PNG 共用 1090 × 1732 画布，放回高清原图时左上角为 (55, 18)。在剩余画面上叠回四组服装，可逐像素复原全幅。
- [原画校验和接点](exports/verification.json)记录脚底、袜口、袖缘、领口和裤腰的位置。[可编辑描边](trace.json)使用半尺寸校样坐标。使用 Pillow 运行 `python3 build.py` 可重建导出。

下一阶段先补短袖和裤腰后方会露出的遮挡底图，再用同一正姿合成校对遮挡。当前只有正姿可见层，袖口和鞋袜遮挡深处需补绘。侧背视图与宿主内换装待后续验证。
