# D2 摇摇车车底补绘校样

2026 年 12 月 25 日，Oreki-Desktop。以 Seedream 5.5 候选 02 的 1952×2080 原始 PNG 为底图，按 R2 和同一套三维透视手工绘制车底定位校样。校样显示 A 的双支承与套筒、O 固定输出轴、偏心 P、由绿色双叉耳夹持的 Q，以及固定罩和活动内裙。补绘用于核对部件位置与遮挡。底座接缝、上缘残留和绘本笔触仍需处理，远侧舱罩壁接口与内外罩间隙也有待在精修回图中确认。

- 四类校样分别为 [全身](paintover-review/d2-full.png)、[脸部](paintover-review/d2-face.png)、[90dp 等效 1×](paintover-review/d2-90dp-1x.png) 和 [车底特写](paintover-review/d2-chassis.png)。90dp 为静态缩放校样。
- [遮罩预览](masks/d2-mask-preview.png) 用粉色标出允许修改的范围。[修改范围](masks/d2-edit-envelope.png) 为二值图，[合成掩模](masks/d2-compositing-mask.png) 为本地合成权重。白色取编辑图，黑色取候选 02，过渡只发生在允许范围内。脚本校验底图 SHA-256，逐通道验证范围外像素与候选 02 一致。
- [手工补绘源图](d2-positioning-paintover.svg) 的画板为 1380×493，在全幅中的左上角为 (470, 1175)。按原尺寸渲染后，将画板贴到该位置，得到与全幅坐标一致的图，再交给 [合成脚本](compose.py)。已生成的校样采用 Edge 本地渲染和 Pillow 合成。精修回图若存在缩放或构图偏移，须先在遮罩边缘完成套准，并实看接缝。
- [候选 02 底图](../2026-12-25-d2-r2-seedream/kiddie-ride-d2-r2-candidate-02.png)、[正式身份原画](../../../../../baselines/HEAD-ARK55-01/seedream55-xiaojingtong-proof.png) 和 [车底编辑参考](d2-edit-geometry-reference.png) 共三张。结构参考按原尺寸排成上下两部分，上方为代表姿态透视，下方为 Q 双叉耳正视与远侧驱动舱剖视。[六视图与极位](../2026-12-25-d2-geometry/kiddie-ride-d2-perspective-review.png) 用于看图复核。
- [编辑提示词](prompt.txt) 和 [离线预检记录](offline-preflight.json) 给出参考图的用途、顺序、SHA-256 及待用参数。目标为现有 KimiArena 的 `gpt-image-2` 编辑接口，`quality=high`、`size=auto`、单张 PNG。下一次真实请求须单独保存原始回图、实际尺寸和参数。遮罩现用于本地合成，线上遮罩支持及实际回图尺寸尚未验证。

| 项目 | 状态 | 依据 |
| --- | --- | --- |
| 三参考离线预检 | PASS | 已装配候选 02、HEAD-ARK55-01 与含 Q、驱动舱剖视的结构参考。 |
| 本地合成 | PASS | 全幅仍为 1952×2080。二值允许区外所有 RGBA 通道逐像素一致。 |
| 正式 KimiArena 精修 | NOT RUN | 本轮完成离线制作与预检，尚无新回图。 |
| 精修图静态机械验收 | NOT RUN | 按[几何审阅门槛](../../kiddie-ride-d2-geometry-review-gates.md)检查真实回图，并与车尾两张极位对照。 |

精修图放大后，Q 处应依次读出近侧耳板、夹在两耳之间的杆端与销身，以及远侧耳板，远耳外侧应露出短销端。两耳同接活动车架，叉座与净开口及侧窗框之间留有清楚边界。远侧驱动舱须看得出固定支座贴合底座，O 轴穿过固定轴承座通往盘心，座圈遮住罩壁收口线，减速箱位于罩壁和座圈之后。被遮住且无法判断的部位记为待确认。
