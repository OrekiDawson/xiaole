# 八音敲琴 · 木质琴体层（body）

> 状态：**旧横式 01 历史层（非现行）**。用户已按竖式实拍附件改款，现行参考对齐候选为竖式 02b（main `6e666d2`）；本目录不用于竖式新分层、触点或最终交互，仅保留作旧稿对照。

- `eight-note-glockenspiel-body.png`：2496×1664 全画布 RGBA 透明层，放到源图 (0,0) 与音板/琴槌同坐标系。含木质琴体/端板、前侧共鸣口、四只软脚、顶面支撑木梁、8条深色毡垫和原端板螺钉；不含八片金属音板、板钉、双槌、纸面与落地投影。
- `anchors.json`：来源图、空琴体来源、坐标、透明边界、包含/排除项、层 SHA 与观察到的 8 个毡垫。
- `preview-paper.jpg` / `preview-dark.jpg`：浅底/深底裁切预览；`preview-*-crop.jpg` 为琴体局部。
- `registration-with-eight-plates.jpg`：把现有8片音板按原裁切框叠回空琴体后的复叠核对图（背景保留空琴体源图的纸面/阴影，不是透明琴体层本身）。

琴体透明层来自 Codex 的 GPT Image 干净空琴体候选（`extract clean empty-body`，main `9ba8c5a`；来源与 SHA 见 anchors.json）；原先的临时本地木纹补绘不要用于正式合层。纸面、柔和阴影与完整空白琴体仍在 `../../empty-body-edit/eight-note-glockenspiel-empty-body-01.png`，可按需作为背景/投影参考。音板层在 `../plates/`，双槌层在 `../mallets/`，无声预演在 `../previs/`。

合层顺序：纸面/阴影（可选）→ 琴体 body → 音板 01–08 → 琴槌/手。音板层各自带钉，琴体已带毡垫；不要把琴体毡垫叠成第二组，也不要把源图或临时琴体当正式层。
