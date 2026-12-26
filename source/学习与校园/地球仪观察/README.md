# 地球仪的两面 · S10

下课后，小乐留在科学教室试了一盏小灯。他指着球面从亮转暗的地方，另一只手护住支架。画面沿用[显微镜观察](../显微镜观察/README.md)的圆边实验桌、器材柜和窗边布局，穿同款春秋校服，采用普通学习场景。点亮球体一侧可作为自转与昼夜的课外观察起点。正式课堂的太阳系模型仍按分册另核教学年级。

- [水粉原画候选 01](../../../学习与校园/地球仪的两面-01.png) · [全幅校样](../../../学习与校园/地球仪的两面-01.webp)
- [指示姿势与接触校样](../../../学习与校园/地球仪指示姿势-01.webp)。同一画幅原像素裁切，可见食指接触、另一手扶底座及球轴。
- [独立透明地球仪](../../../学习与校园/桌面地球仪-01.png)。青灰半圆支架、双轴接点、圆底座、蓝海与黄绿陆地。轮廓按自然海陆数据投影，球面保留淡经纬线。
- [原始回图](study-globe-01.png) · [生成记录](study-globe-01.json) · [独立道具脚本](paint_globe.py) · [球面合成脚本](composite_globe.py)。合成只替换球面纹理，保留指尖遮挡、画面落光和原有生成标识。两份脚本在同目录读取名为 land.geojson 的 [Natural Earth 1:110m 陆地数据 v5.1.2](https://github.com/nvkelso/natural-earth-vector/blob/v5.1.2/geojson/ne_110m_land.geojson)。数据为[公有领域](https://github.com/nvkelso/natural-earth-vector/blob/v5.1.2/README.md)，仅使用自然海岸线。需 Python、Pillow 与 NumPy。

地球自转与一昼夜的对应关系参见 [NASA 地球资料](https://science.nasa.gov/earth/facts/)。

制作初审已实看原画全幅、指示与承托局部及透明道具，待独立复看。
