# 小乐观察叶脉

小乐右手握住放大镜，左手压住叶柄和观察本。沿用[局部精修后的原画](../study-science-magnifier-01-optics.png)做成 3 秒无声校样。握柄与镜圈一起绕手心轻转，镜内叶脉随角度轻移，实体叶片留在书页上。

![握柄、镜片与叶脉观察四格校样](exports/contact-sheet.webp)

[播放无声循环](exports/optics-loop.webp)。左上标出握柄、叶柄和左手压书的位置（橙色），以及镜片中心与叶片取样点（青色）。其余三格展示镜片的两端极位与中位。角度按画面中的二维倾转取 ±2.2°，叶脉水平取样随之移动 ±8 像素。

## 局部分层

以下 RGBA 图都是 620 × 450 像素，画布左上角应放在原画的 `(305, 790)`。按从底到顶的顺序叠放。

| 图层 | 用途 |
| --- | --- |
| [场景可见部分](exports/scene-visible.png) | 为上方图层保留透明区 |
| [实体叶片](exports/leaf.png) | 保留叶缘，叶柄在左手下方 |
| [镜圈与露出的握柄](exports/magnifier-frame.png) | 两者共用握心轴 |
| [镜内绘制的影像](exports/magnifier-glass.png) | 镜圈内单独取样，镜缘高光随镜圈转动 |
| [握镜的右手](exports/gripping-hand.png) | 遮住掌内握柄 |
| [压书和叶柄的左手](exports/resting-hand.png) | 保持原画的手指与纸面位置 |

[薄边补片](exports/swept-edge-underfill.png)覆盖倾转露出的狭窄区域。纸面与叶缘尽量取自[精修前的原始候选](../study-science-magnifier-01.png)，袖口边沿沿用相邻笔触做临时补底。该补片供此幅度试播，放大动作前需补画镜身原来盖住的部分。

[描边与锚点](trace.json)保存裁切坐标、手心转轴、镜片中心、叶脉取样点与手部接触。用 Pillow、NumPy 和 OpenCV 运行 `python3 build.py` 可重建全部导出。保存的[核验结果](exports/verification.json)检查中位全幅无像素差、握镜手不漂移、校样区以外不变，以及循环编码的帧数和总时长。

当前是局部制作候选。镜内叶脉沿用画中影像做小幅取样，后续仍需根据镜片与叶面的真实距离精修折射；全身动作、Live2D 绑定和独立审阅另行接续。
