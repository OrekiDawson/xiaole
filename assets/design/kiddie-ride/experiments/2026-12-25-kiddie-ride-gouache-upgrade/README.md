# 绘本水粉版摇摇车 · 乘坐场景 01

新版乘坐场景以 HEAD-ARK55-01 为唯一人物依据，抱毛绒鲸鱼原画只作笔触参考，旧 D2 提供构图与车壳线索，R2 保留为机构基准。新稿以暖纸色表现背景，车体保留青绿鲸鱼轮廓、波纹、尾鳍、投币器、圆按钮、扬声器和灯。孩子双手握同一方向盘，两只运动鞋落在同一脚踏区，远侧鞋部分被车壳和近脚遮挡。

- [全幅候选](review/kiddie-ride-gouache-ride-01-full.png)、[脸部](review/kiddie-ride-gouache-ride-01-face.png)、[90dp](review/kiddie-ride-gouache-ride-01-90dp-1x.png)、[车底](review/kiddie-ride-gouache-ride-01-chassis.png)
- [Seedream 原始回图](kiddie-ride-gouache-ride-01.png)、[提示词](kiddie-ride-gouache-ride-prompt.txt)及[实际记录](kiddie-ride-gouache-ride-01.json)
- [GPT Image 2 车尾裁片](kiddie-ride-gouache-rear-finish-01.png)、[编辑目标](kiddie-ride-gouache-rear-target.png)、[提示词](kiddie-ride-gouache-rear-prompt.txt)及[实际记录](kiddie-ride-gouache-rear-finish-01.json)
- [素材版本关系](kiddie-ride-version-map.md)、[局部合成脚本](compose-kiddie-ride-gouache.py)、[合成允许区](review/kiddie-ride-gouache-ride-01-rear-envelope.png)

Seedream 5.5 先以四张参考返回一张 1664×2496 PNG。前铰、人物和车壳保留。车尾多出一层不必要的高围壁，所以再用 GPT Image 2 高质量参数只修车尾，得到 1385×1136 的原始回图。回图按构图套准到 640×525 的编辑裁片，合成回 Seedream 全幅。允许区外 3,882,614 个像素 RGBA 一致，脸部裁片逐像素相同。两次实际请求的 PNG 和记录分别保存，原图右下角的生成标识保留。

车底目前可辨前铰的双支座、贯穿轴和双套筒。后部可读单一开顶罩、驱动座圈、独立的盘心与偏心销、连杆和绿色双耳。活动内裙由横梁接至车架。全周间隙仍沿用 R2 的示意几何与极位复核。本版为新版静态候选，待独立结构与美术复核后接续关键帧、分层、同步动作和像素素材。

## 新版画幅的接触点

[接触标定图](kiddie-ride-gouache-contacts.png)与[逐帧坐标](kiddie-ride-gouache-contacts.json)按新版 1664×2496 画幅重标，不借用旧 D2 的像素位置。投币口、启动键和前轴固定，双手、脚踏和座点沿 R2 数据投影。用前轴、盘心、偏心销和叉耳处读点拟合，四点读图残差最高约 4.35 像素。远侧鞋受遮挡，座点为读图估计。连续 73 帧的首尾与稳定摇摆段均闭合，供绑定时再按分层遮挡修正。可用[标定脚本](calibrate-kiddie-ride-gouache.py)复跑。

## 车尾运动极位

[车底极位对照](review/kiddie-ride-gouache-drive-extremes.png)把 R2 的最低、原画参考和最高三个相位投到同一张车底图。[轴销坐标](kiddie-ride-gouache-drive.json)提供固定盘心 O，以及偏心销 P 和叉耳销 Q 的 73 帧位置，供同一画源分层后同步。三处底图均为原画参考相位，线条表示轴销的投影位置。罩、裙、销与连杆的遮挡及间隙需在实际分层后看完整循环。
