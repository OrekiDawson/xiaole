# 鲸鱼摇摇车 R3-10 装配校样

用户于 2026-12-25 选定 ±10°。本目录复用[水粉分层画源](../../experiments/2026-12-25-kiddie-ride-gouache-upgrade/README.md)、[固定底座及投影](../prep/README.md)和 [R3 几何解算](../../experiments/2026-12-25-ride-swing-r3/ride-swing-r3.py)。

- [装配 GIF](kiddie-ride-r3-10-assembly.gif)用 R3 偏心轮相位更新车身、连杆和内裙，头颈有小幅滞后。手、脚仍随车体保留原画接触。可对照[启动](kiddie-ride-r3-10-start.png)、[低位](kiddie-ride-r3-10-low.png)和[高位](kiddie-ride-r3-10-high.png)。播放实测 73 帧、8.60 秒。
- [车身与乘员取形层](kiddie-ride-carriage-and-rider-guide.png)采用透明裁片，放置坐标见[裁片表](kiddie-ride-carriage-and-rider-guide.json)。保留方向盘内露出的纸面孔洞。
- [复算脚本](assemble-kiddie-ride-r3-10.py)依赖 Pillow 和 NumPy。固定罩、底座和前轴保持原位。R3-10 偏心半径 0.7617、连杆长 1.1435、车身抬高 0.4712、曲柄井底面 0.1733、底座底面 0.1133，单位为画面结构示意比例。

实看启动和两组极位。后罩、内裙和支座仍为结构颜色校样，低位内裙遮挡偏大，局部接缝待补绘。车身与乘员取形层还是组合裁片，接下来须拆分乘员、座面、方向盘和活动件，复核手、远脚及前后遮挡。投币、按键、乘员独立动作与正式循环待制作。
