# 八音敲琴 · 八片音板透明层（plates）

> 状态：**旧横式 01 历史层（非现行）**。用户已按竖式实拍附件改款，现行参考对齐候选为竖式 02b（main `6e666d2`）；本目录不用于竖式新分层、触点或最终交互，仅保留作旧稿对照。

本目录由 `../../彩虹八音琴-旧横式01.png` 切出，原图未改动。八片音板分别是独立 RGBA PNG，每片保留原来的漆面、厚度侧边和颗铜钉（钉头已在蒙版内）；不含纸底、落影或琴体。裁切四周留 20px 透明边。

## 顺序与颜色

| 编号 | 文件 | 颜色 | 未来音符建议 |
| --- | --- | --- | --- |
| 01 | `eight-note-glockenspiel-plate-01-red.png` | 红 | C4 |
| 02 | `eight-note-glockenspiel-plate-02-orange.png` | 橙 | D4 |
| 03 | `eight-note-glockenspiel-plate-03-yellow.png` | 黄 | E4 |
| 04 | `eight-note-glockenspiel-plate-04-green.png` | 绿 | F4 |
| 05 | `eight-note-glockenspiel-plate-05-teal.png` | 青 | G4 |
| 06 | `eight-note-glockenspiel-plate-06-blue.png` | 蓝 | A4 |
| 07 | `eight-note-glockenspiel-plate-07-indigo.png` | 靛蓝 | B4 |
| 08 | `eight-note-glockenspiel-plate-08-purple.png` | 紫 | C5 |

演奏者面向琴体时，从左到右为 01→08（低→高）。C4–C5 仅为未来音频映射的记录建议；本层不含音频、调音或自动演奏能力。音板长度由 01 到 08 递减。

## 坐标与合层

- `anchors.json` 记录原图 2496×1664 坐标系下的裁切框（左/上含、右/下不含）、裁切后本地点阵坐标、片中心、长度顺序、颜色和来源 SHA-256。
- 本目录的 PNG 是独立裁切层，**不是与原图等画布**；合层时按 `source_crop_ltrb_px` 放回原图坐标，或按 `center_source_px` 对齐锚点。
- 与原图、琴体层和琴槌层合层时应保持 z 序：底（木架/支撑）→ 音板 01–08 → 琴槌/手（如需）。音板层已含每片的两颗铜钉；琴体底稿不要重复画音板或钉。
- 来源核对：`../../彩虹八音琴-旧横式01.png` SHA-256 `2b921cd2be7c837db7b062a56be5022af3b368c82e4c7e7e573d4254745d238f`（与 `琴槌/anchors.json` 的源图一致）。琴体与槌击回弹预演见相邻目录；双槌透明层见 `../琴槌/`。
- 本层由图像处理切出而非重新生成，边缘保留原水粉像素；缩放到像素桌宠时以颜色顺序/长短关系可读为先，不因缩小打乱 01–08 顺序。

## 板面触点

`anchors.json` 中每片音板的 `strike_point_source_px` / `strike_point_local_px` 是无声槌击预演使用的板面触点：原图坐标下把琴槌的 `head_lower_contour`（朝下外缘）对齐到该点，不旋转琴槌。该点目前取音板蒙版中心；源图朝向之外或旋转琴槌时，须按旋转后的球头外缘重新求触点。八片映射与顺序见上表；回弹预演文件见 `../预演/`。

## 历史复用边界

八片音板、20px透明边、原图坐标及C4–C5建议映射仅用于旧横式工程追溯。颜色和长度顺序不是实测音高，不能直接套用于竖式02b。现行静态绘本不要求复叠、调音或补做动画。
