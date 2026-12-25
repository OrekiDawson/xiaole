# 绘本水粉版摇摇车 · 乘坐场景 01

新版乘坐场景以 HEAD-ARK55-01 为唯一人物依据，抱毛绒鲸鱼原画只作笔触参考，旧 D2 提供构图与车壳线索，R2 保留为机构基准。新稿以暖纸色表现背景，车体保留青绿鲸鱼轮廓、波纹、尾鳍、投币器、圆按钮、扬声器和灯。孩子双手握同一方向盘，两只运动鞋落在同一脚踏区，远侧鞋部分被车壳和近脚遮挡。

- [全幅候选](review/kiddie-ride-gouache-ride-01-full.png)、[脸部](review/kiddie-ride-gouache-ride-01-face.png)、[90dp](review/kiddie-ride-gouache-ride-01-90dp-1x.png)、[车底](review/kiddie-ride-gouache-ride-01-chassis.png)
- [Seedream 原始回图](kiddie-ride-gouache-ride-01.png)、[提示词](kiddie-ride-gouache-ride-prompt.txt)及[实际记录](kiddie-ride-gouache-ride-01.json)
- [GPT Image 2 车尾裁片](kiddie-ride-gouache-rear-finish-01.png)、[编辑目标](kiddie-ride-gouache-rear-target.png)、[提示词](kiddie-ride-gouache-rear-prompt.txt)及[实际记录](kiddie-ride-gouache-rear-finish-01.json)
- [素材版本关系](kiddie-ride-version-map.md)、[局部合成脚本](compose-kiddie-ride-gouache.py)、[合成允许区](review/kiddie-ride-gouache-ride-01-rear-envelope.png)

Seedream 5.5 先以四张参考返回一张 1664×2496 PNG。前铰、人物和车壳保留。车尾多出一层不必要的高围壁，所以再用 GPT Image 2 高质量参数只修车尾，得到 1385×1136 的原始回图。回图按构图套准到 640×525 的编辑裁片，合成回 Seedream 全幅。允许区外 3,882,614 个像素 RGBA 一致，脸部裁片逐像素相同。两次实际请求的 PNG 和记录分别保存，原图右下角的生成标识保留。

车底目前可辨前铰的双支座、贯穿轴和双套筒。后部可读单一开顶罩、驱动座圈、独立的盘心与偏心销、连杆和绿色双耳。活动内裙由横梁接至车架。疏影实看全幅、脸部、车底与 90dp，核对正式角色原画、握轮和脚踏后确认本稿可作新版分层画源。90dp 可辨骑乘情境，脸部细节以高清裁片为准。

分层时把固定罩前缘置于橙色连杆和活动内裙之前，纠正原画罩口的局部遮挡。补齐双手背后的轮缘、远侧腿和鞋、透明罩背板以及车架下方的遮挡。正式动作使用后续确认的摆幅和几何，新版分层画源与正式定稿分别登记。

[固定罩口透明层](layer-prep/kiddie-ride-fixed-guard-rim.png)从原画提取实绘边框。按[裁片坐标及叠放顺序](layer-prep/kiddie-ride-fixed-guard-rim.json)放回原位，可覆盖连杆和活动内裙，且保持参考相位逐像素还原。这张层用于验证遮挡，罩体和各活动件还需按新摆幅的几何进行适配。

[画面左手](layer-prep/kiddie-ride-grip-screen-left.png)与[画面右手](layer-prep/kiddie-ride-grip-screen-right.png)各自保留原画可见手指和原有握点。对应 JSON 提供全幅坐标与叠放顺序。两张是握持遮挡层，松手和转向用的手部补绘及手后轮缘仍待制作。

## 新版画幅的接触点

[接触标定图](kiddie-ride-gouache-contacts.png)与[逐帧坐标](kiddie-ride-gouache-contacts.json)按新版 1664×2496 画幅重标，不借用旧 D2 的像素位置。投币口、启动键和前轴固定，双手、脚踏和座点沿 R2 数据投影。用前轴、盘心、偏心销和叉耳处读点拟合，四点读图残差最高约 4.35 像素。远侧鞋受遮挡，座点为读图估计。连续 73 帧的首尾与稳定摇摆段均闭合，供绑定时再按分层遮挡修正。可用[标定脚本](calibrate-kiddie-ride-gouache.py)复跑。

## 车尾运动极位

[车底极位对照](review/kiddie-ride-gouache-drive-extremes.png)把 R2 的最低、原画参考和最高三个相位投到同一张车底图。[轴销坐标](kiddie-ride-gouache-drive.json)提供固定盘心 O，以及偏心销 P 和叉耳销 Q 的 73 帧位置。三处底图均为原画参考相位，线条表示轴销的投影位置。R2 的 ±3° 数据保留作历史校对，后续按 ±8°、±10°、±12° 完整循环比较重新计算传动、间隙与乘坐接触轨迹，再确定正式摆幅。
