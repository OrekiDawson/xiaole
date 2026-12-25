# 鲸鱼摇摇车 R3 分层准备

沿用已通过静态复核的 [1664×2496 水粉乘坐稿](../../experiments/2026-12-25-kiddie-ride-gouache-upgrade/review/kiddie-ride-gouache-ride-01-full.png)，同批的[固定罩口和双手握轮层](../../experiments/2026-12-25-kiddie-ride-gouache-upgrade/README.md)可直接配合。此次做了两档公用的底座可见层，以及分别投到水粉稿上的 ±8° 和 ±10° 候选轨迹。

- [固定底座 RGBA](kiddie-ride-fixed-plinth-visible.png)保留投币器、按钮、扬声器、灯和三个可见支脚原有笔触。[裁片坐标](kiddie-ride-fixed-plinth-visible.json)按全幅记录，左上角为 (124, 1719)。底座在铰座和后罩遮住的位置留出透明区，留待与固定罩和轴承座合成。地面阴影另作背景层。
- [R3 两档投影校样](kiddie-ride-r3-projection-preview.gif)用灰显原画定位，彩线表示固定前轴 A、偏心盘轴 O、偏心销 P 及活动叉耳销 Q 的关系。播放包含 0～2.4 秒启动、2.4～4.8 秒匀速及 4.8～7.2 秒减速，首尾各停留 0.75 秒，GIF 实际 73 帧、8.60 秒。车身和乘员在灰底中保持原画姿态，便于区别轨迹与后续补绘效果。
- [逐帧坐标](kiddie-ride-r3-projected-candidates.json)保存两档的相位、摆角、轴销、双手、双脚及座点。复用 [R3 机构解算](../../experiments/2026-12-25-ride-swing-r3/ride-swing-r3.py)，先从原画读点还原车身局部坐标，再按每档抬升与俯仰投影。相位和锚点来自可修改的源脚本，远脚为遮挡区读点，座点为估计。正式动作仍需逐帧实看手脚与图层，尤其是远脚和车底遮挡。

安装 Pillow 后，可在当前目录运行 `python prepare-kiddie-ride-r3.py`。复跑校验源图 SHA-256、尺寸、底座裁片 RGB，核对两档各 1440 相位的结构数据和各 73 帧的杆长、支点与稳定段首尾坐标。实际看图检查了固定底座和轴销投影。更多候选见 [R3 三档对照](../../experiments/2026-12-25-ride-swing-r3/review/ride-swing-r3-compare.gif)。

正式档位由用户确认后，按选定幅度补齐车身与机构分层、远脚与轮缘遮挡、活动内裙及曲柄井，再接投币、启动、摇摆循环、停稳和乘员随动。当前 GIF 可用于定位机械活动范围，正式绘本动作和 Live2D、像素均待交付。
