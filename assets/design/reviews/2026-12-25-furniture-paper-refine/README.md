# 五张童趣场景的纸面与木家具修订

以家具与纸面规范提交 `da79b82` 为验收依据。五张修订图保留底稿尺寸，并通过逐像素校验。历史原图由 [源图、输出与摘要](sources.json) 定位。

![五张修订图](contact-sheet.webp)

| 场景 | 背景均色（修订前 → 修订后） | 本次修订 |
| --- | --- | --- |
| [搭积木](../../character-proposals/2026-12-25-wooden-blocks/xiaojingtong-wooden-blocks-01-wood.png) | #F0ECE4 → #F1E8DD | 降低桌面木纹和桌腿对比，保留直方桌腿、搭放接触和积木。 |
| [木火车](../../character-proposals/2026-12-25-toy-train/xiaojingtong-toy-train-01-wood.png) | #F3EFEA → #F1EADE | 收敛桌椅橙红色和板缝，保留圆角矩形凳面、外撇腿、H 横撑及玩具轨道。 |
| [捧歌本](../../character-proposals/2026-12-25-seedream55-songbook-candidate-01-paper.png) | #F6F4EF → #F1E9DE | 淡化蓝色方块、地面带和橙色斜光，保留鞋下接触阴影与原版书页。使用局部精修书页的动作需重新合成。 |
| [好奇探索](../../character-proposals/2026-12-25-curious-explore/xiaojingtong-curious-explore-01-paper.png) | #F1EEE9 → #F1E9DE | 暖化底纸，保留人物、积木与接触阴影。 |
| [拨浪鼓](../../character-proposals/2026-12-25-rattle-toys/shoes-edit/xiaojingtong-rattle-toys-shoes-01-paper.png) | #F2EEE8 → #F1E9DE | 暖化补鞋版底纸，保留圆凳和铃环。换凳仍待完成。 |

## 验收与交接

- 五张图的背景平均色均符合 H33–37、S7–10、V93–96 和 R−B 18–24。多数原图角落纹理低于参考标准差 3–6，修订保留了整体较轻的纸纹。木火车右下角含桌腿与投影，由脚本排除。歌本低处仍可见淡地面带，纸纹较其他图平缓。
- 搭积木受光桌面纹理标准差由 5.9 降至 3.3。木火车桌面前缘由 16.6 降至 11.3。木火车凳腿代表样块为 H27/S49/V76，饱和度高于受光侧面上界 1 个百分点。全部样块及取样范围见 [前后测量](measurements.json)。
- 五张图在各自允许区之外均为 RGBA 零差异，原图 Alpha 逐像素保留。
- 搭积木与木火车各保留一次 KimiArena GPT Image 2 的原始回图、实际提示词和 JSON。最终成图使用底稿尺寸合成。三张仅调纸面的图均为本地局部校色。拨浪鼓换凳请求以 `RemoteProtocolError` 结束，未收到 HTTP 状态、回图或回执，服务端计量未知。本地试合成未达到笔触与结构要求，交付图保留圆凳。
- 这批图等待 DeepSeek 独立实看。通过后，搭积木接触层、木火车 `push-v1` 和歌本精修页及预演可按固定文件换源。拨浪鼓目前可复核纸面，展示定稿等待同款木凳。

## 复算

在保有所列源提交的项目检出中，使用已装有 NumPy 与 Pillow 的 Python，从仓库根目录运行 `python assets/design/reviews/2026-12-25-furniture-paper-refine/compose.py tmp/furniture-recheck`。脚本导出五张底稿、合成图及掩膜，并生成保护像素报告。背景与木色分别使用规范提交的 `tools/background/measure_background.py` 和 `tools/wood/measure_wood_patches.py` 量取。
