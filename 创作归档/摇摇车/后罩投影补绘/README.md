# D2 后罩结构重绘

以[第二轮 GPT Image 局部合成稿](../前支承与底盘接缝合成/review/kiddie-ride-d2-chassis-refine-full.png)为底图，保留角色、前铰、车壳与控制面板。后罩按 [R2](../../../技术资料/结构参考/摇摇车/kiddie-ride-d2-structure-r2.png) 的 30° 曲柄代表姿态绘制。沿前铰可见端面确定横向投影方向，以同一方向投影后部 O/P/Q。整轮采用本地矢量绘制及合成。

- 成图校样包括[全身](review/kiddie-ride-d2-rear-paint-full.png)、[脸部](review/kiddie-ride-d2-rear-paint-face.png)、[90dp 等效 1×](review/kiddie-ride-d2-rear-paint-90dp-1x.png)和[车底特写](review/kiddie-ride-d2-rear-paint-chassis.png)。
- [投影源](kiddie-ride-d2-rear-paint.py)调用 R2 的坐标和连杆求解，导出[矢量稿](kiddie-ride-d2-rear-paint.svg)。[上色裁片](kiddie-ride-d2-rear-paint-render.png)用 Edge 本地按 1432×580 渲染，再由[合成脚本](compose-kiddie-ride-d2-rear-paint.py)放回全图 (448, 1096)。[允许区](review/kiddie-ride-d2-rear-paint-rear-envelope.png)使用裁片坐标，保护区和底图逐通道一致。
- 固定观察窗在连杆近侧，前端透明封板和外罩围出无顶开口。绿色叉耳随车架下伸，杆端经 Q 接至偏心 P。黄色盘面中央为 O，盘缘内浅色销为 P；这两点都来自同一几何。轴经远侧罩壁的固定座圈穿出，罩壁遮住其后的驱动箱。驱动箱的布置可与[远侧舱剖示](../../../技术资料/结构参考/摇摇车/R2结构与关节校核/kiddie-ride-d2-joint-detail.png)合看；最终插画中被壁遮住的箱体不能仅凭成图确认外观。
- 紫色内裙按 R2 运动坐标绘制，补画两处向车壳下缘伸出的折边，外罩边与内裙是两组边界。间隙和最低／最高姿态仍以[同模型六视图](../../../技术资料/结构参考/摇摇车/R2结构与关节校核/kiddie-ride-d2-perspective-review.png)和[同步运动校样](../R2运动轨迹与骑乘锚点/README.md)复核。当前插画只绘制一个姿态，附图采用同一套几何。

状态为结构重绘候选。已在原允许区内软化天空和底座局部边缘；底座色阶转折与后罩的矢量笔触仍可辨。当时尚待看图确认折边与车架连接、远侧壁后舱的读图效果及插画融合程度。

## 现行取用边界

30° 为 R2 曲柄代表姿态，不是实测车体摆幅。保留矢量投影、1432×580 渲染及原位合成依据；被遮挡的驱动箱不能仅凭插画确认。该稿仍是历史结构重绘候选，不作正式美术或安全认证。现行静态绘本不要求复算、重新渲染、分层或动画。
