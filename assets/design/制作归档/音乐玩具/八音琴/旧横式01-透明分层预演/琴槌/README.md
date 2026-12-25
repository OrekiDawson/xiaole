# 彩虹八音手敲琴 · 双槌透明层

从 [Seedream 静态原画](../../旧横式01/eight-note-glockenspiel-01.png) 提取暖红橙、青蓝两根完整琴槌。保留原画的水粉笔触、木纹和柄尾端面，沿实物轮廓手工描出透明边缘，去除纸底及落影。两张 RGBA PNG 裁切自同一原图，维持原图透视。Seedream 原始图片及[生成记录](../../旧横式01/eight-note-glockenspiel-01.json)保存在原位。

- [红橙琴槌](eight-note-glockenspiel-mallet-01-red.png)
- [青蓝琴槌](eight-note-glockenspiel-mallet-02-teal.png)
- [裁切与锚点](anchors.json)同时记录原图坐标和各裁切内坐标，含原图与导出文件的 SHA-256。原位置可按裁切框左上角复合。

以 `grip_pivot` 为初始握持及转动参考，按表演手势贴合掌心。`head_center` 标记圆头中心，`head_lower_contour` 标记源图朝下的外缘，取该列 alpha 至少为 128 的最下方像素。敲击时按当帧姿态选择圆头朝向板面的外缘，令其在触板帧与对应音板相切，再随手腕回弹。两根琴槌在原图中的投影大小略有差异，切换视角时随镜头调整整体显示比例。
