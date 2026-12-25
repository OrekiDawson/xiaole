# D2 车底 GPT Image 2 正式编辑回执

2026 年 12 月 25 日，Oreki-Desktop。通过现有 KimiArena 的 `/images/edits` 发起一次三参考局部编辑，收到一张 1215×1295 PNG。原始 PNG 为 2,130,253 B，SHA-256 为 `3341a88030f3c29f0b4a37ba9423748f3fb9280b473de1cb767d29a9d737d8b7`。请求使用 `gpt-image-2`、`quality=high`、`size=auto`、`n=1`、`output_format=png`，参考顺序、哈希及完整提示词与离线预检一致。

- [原始回图](kiddie-ride-d2-gpt-image-local-01.png)保留原字节，[实际生成记录](kiddie-ride-d2-gpt-image-local-01.json)按 UTF-8 和 LF 归档。输入为 [Seedream 候选 02](../2026-12-25-d2-r2-seedream/kiddie-ride-d2-r2-candidate-02.png)、[正式角色原画 HEAD-ARK55-01](../../../../../baselines/HEAD-ARK55-01/seedream55-xiaojingtong-proof.png)、[复合结构参考](../2026-12-25-d2-local-edit/d2-edit-geometry-reference.png)。另见[提示词](../2026-12-25-d2-local-edit/prompt.txt)及[离线预检记录](../2026-12-25-d2-local-edit/offline-preflight.json)。
- [全身](composite-review/d2-full.png)、[脸部](composite-review/d2-face.png)、[90dp 等效 1×](composite-review/d2-90dp-1x.png)及[车底特写](composite-review/d2-chassis.png)为试合成校样。按相同画框比例用 Lanczos 缩放至候选 02 的 1952×2080，再用[既有遮罩和脚本](../2026-12-25-d2-local-edit/README.md)合成。允许范围外四通道逐像素一致；原始回图像素数少于候选 02，插值用于套框和检查。
- 放大对照采用 [R2 几何审阅门槛](../../kiddie-ride-d2-geometry-review-gates.md)、[六视图与极位](../2026-12-25-d2-geometry/kiddie-ride-d2-perspective-review.png)和[关节与远侧舱剖示](../2026-12-25-d2-geometry/kiddie-ride-d2-joint-detail.png)。

| 检查项 | 结果 | 实际所见 |
| --- | --- | --- |
| 正式编辑请求 | PASS | 收到并保留一张 PNG 及实际请求记录。 |
| A 前铰原始回图 | 局部改善 | 可辨一根轴贯穿两个底座支承和中间的绿色活动套筒；两支承沿车身前后排布，投影和 R2 的车身横向轴不一致。 |
| O/P 与驱动舱 | FAIL | 盘心和杆端销的关系仍不清晰。金色盘面另有一个独立小点，无法证明杆端只接偏心 P；在近侧观察窗内看到完整电机与减速箱，固定轴座及封闭远侧舱接口无法确认。 |
| Q 与罩体 | FAIL | 两块绿色耳板、横销与杆端比旧样张清楚。连杆仍跨过固定观察窗左缘，窗框和罩顶净开口的空间关系有误。紫色内裙边可见，运动间隙无法确认。 |
| 本地套框与范围外像素 | PASS／FAIL | 区外四通道逐像素相同。左前支承与底座的局部轮廓在遮罩边界被截断，底座仍有接缝。 |
| 高清静态定稿 | FAIL | 原图分辨率低于此前 1952×2080 候选，静态机械和合成接缝均未通过。 |

本轮推荐保留回图作为 A 轴、Q 双耳画法及笔触对照。D2 定稿须待车底几何与边界套准的有效候选，并经实图审阅。
