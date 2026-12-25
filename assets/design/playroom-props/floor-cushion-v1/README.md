# 游戏角的豆绿色坐垫

![空垫和小熊坐在垫上的接触校样](exports/contact-preview.webp)

这只矮坐垫是棉麻织面、软填充和米色织物包边，设计尺度约 60 × 56 × 7 厘米。孩子可以坐在垫上抱毛绒玩具，也可以移到地板上拼积木，让垫子留在背后。斜前方的投影和垫面分开，换到地毯、木地板或拼接游戏垫时可以重新配影。

| 素材 | 用法 |
| --- | --- |
| [静置](exports/cushion-rest.png) · [承重](exports/cushion-pressed.png) | 透明原件。空垫略鼓，承重时中间下陷、前缘压低。 |
| [承重后层](exports/pressed-back.png) · [前缘](exports/pressed-front.png) | 先放后层，放主体和坐面接触影，再叠前缘，让衣摆或玩具按实际接触关系被遮挡。 |
| [地面影](exports/floor-shadow.png) | 叠在坐垫下，按所在场景微调浓淡和方向。 |

五张 PNG 使用同一 1120 × 720 画布，可按原坐标叠放。上图用已入库的[泰迪熊透明道具](../../plush-toys/plush-bear-01/cutout-v1/README.md)检查垫面和脚掌的接触。画小乐盘腿、前伸或侧坐时，按实际骨盆落点调整压陷和衣摆。换机位时保留包边和受力特征，重新对齐垫面透视。

DeepSeek 实看了包边、承重压陷与小熊的坐面接触。根据审阅把地面影的左右端羽化，五张 PNG 的画布四边均为透明。

[布局记录](exports/layout.json)保存承托区域、接地点、图层顺序和来源校验值。用装有 Pillow、NumPy 和 Noto Sans CJK 的 Python 环境运行 [build.py](build.py) 可重建素材。其他系统可用 `--font` 指定支持中文的字体。
