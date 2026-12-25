# D2 前铰与后驱动舱精修校样

本轮以第一次 GPT Image 编辑的 [1952×2080 合成全幅](../2026-12-25-d2-gpt-image/composite-review/d2-full.png)为底图，将原位置的 1432×580 车底裁片交给现有 KimiArena `gpt-image-2`。一次正式请求，`quality=high`、`size=auto`、单张 PNG。原始回图为 1971×798，2,580,125 字节，SHA-256 为 `a4f824d7295aa45725cae633e139a6a933f458f6260edbb263ca60946c25b5fb`。

- [原始回图](kiddie-ride-d2-chassis-refine-01.png)、[实际请求记录](kiddie-ride-d2-chassis-refine-01.json)和[编辑提示词](kiddie-ride-d2-chassis-refine-prompt.txt)。三参考依次为[车底裁片](inputs/kiddie-ride-d2-chassis-refine-target.png)、[角色原画 HEAD-ARK55-01](../../../../../baselines/HEAD-ARK55-01/seedream55-xiaojingtong-proof.png)、[透视与放大剖示](../2026-12-25-d2-local-edit/d2-edit-geometry-reference.png)。
- [发图前全幅遮罩预览](inputs/kiddie-ride-d2-chassis-refine-full-mask-preview.png)显示前铰与后驱动舱两块区域。回图中的近侧支承跨过编辑区之间的窄缝，合成时仅在旧允许区域内补齐这一窄条。下采样的[套框裁片](kiddie-ride-d2-chassis-refine-01-aligned.png)用 Lanczos 从 1971×798 缩放至 1432×580，并由[合成脚本](compose-chassis-refine.py)按左上坐标 (448, 1096) 放回。角色和车身与这轮底图的保护区逐通道一致。
- 四类校样为[全身](review/kiddie-ride-d2-chassis-refine-full.png)、[脸部](review/kiddie-ride-d2-chassis-refine-face.png)、[90dp 等效 1×](review/kiddie-ride-d2-chassis-refine-90dp-1x.png)和[车底特写](review/kiddie-ride-d2-chassis-refine-chassis.png)。

| 检查项 | 结论 |
| --- | --- |
| 前铰 A | 两座由近乎水平改为右下到左上的斜向布置，单轴连接两座和两只绿色活动套筒，两个吊架可辨。可保留这次前铰画法，仍需和横向 O/P/Q 共用的透视方向一起核对。 |
| O/P、Q | Q 双耳与销可辨。杆端销与盘面圆点分开，但哪一处为 O 仍不能由轴和盘同时证实。橙杆仍跨固定窗框左缘。 |
| 远侧舱及罩裙 | 电机箱仍完整显露于近侧观察窗区域，远侧壁收口与座圈关系未证；顶部紫内裙仍与窗框叠压，净开口和活动间隙待解决。 |
| 合成与保留 | 近侧座罩间截断经本地遮罩修补消失。保护区与底图逐通道一致。车壳下缘和底座局部仍可辨原图与补绘的笔触差异。 |

本轮为候选对照，静态机械验收未通过。优先保留前铰改进；后续应依据已验证的结构关系重画后罩边界、远侧舱与杆的遮挡。
