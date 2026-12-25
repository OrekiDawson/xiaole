# 彩虹八音手敲琴 eight-note-glockenspiel

规范见 [MUSIC-TOYS.md](../../../../docs/MUSIC-TOYS.md)。资产统一使用 `eight-note-glockenspiel` 命名。

| 资产 | 文件 | 状态 |
| --- | --- | --- |
| 首轮独立静态原画 01 | [PNG](static-01/eight-note-glockenspiel-01.png) · [提示词](static-01/eight-note-glockenspiel-01-prompt.txt) · [记录](static-01/eight-note-glockenspiel-01.json) | 2496×1664 PNG，Seedream assets首轮；DeepSeek实际看图通过首轮候选：八片音板由长到短、低→高彩虹红橙黄绿青蓝靛紫，双钉/毡垫/悬空振动空间、木梯形共鸣箱与两原木彩头琴槌完整，暖米白水粉纸面与落影成立，无人物/猫/文字/品牌；待用户确认，非分层/动画/音频验收。 |
| 双槌透明分层 | [红橙与青蓝琴槌、裁切及锚点](static-01/layers-v1/mallets/README.md) | 两根全槌各为独立 RGBA 图层，标注圆头轮廓触点和握持锚点，供敲击预演和动作分层复用。 |
| 音板透明分层 | [八片音板与触点](static-01/layers-v1/plates/README.md) | 可按低音到高音依次复用八片音板。 |
| 空琴体候选 01 | [同画幅 PNG](static-01/empty-body-edit/eight-note-glockenspiel-empty-body-01.png) · [原始回图](static-01/empty-body-edit/eight-note-glockenspiel-empty-body-01-raw.png) · [所用提示词](static-01/empty-body-edit/empty-body-edit-prompt.txt) · [生成与合成记录](static-01/empty-body-edit/eight-note-glockenspiel-empty-body-01.json) | GPT Image 局部移除八片金属音板、固定钉和双槌，补出连续木梁与深色毡垫。1536×1024 回图按原比例放大，只合成琴顶与槌影两个区域，成图为 2496×1664，保留原图右下角 AI 标识。待 DeepSeek 实看并以原音板复叠核对。 |
| 无声槌击预演 | [接触帧与回弹预演](static-01/layers-v1/previs/README.md) | 已用临时琴体完成技术预演。正式琴体分层与替换后的回弹预演待空琴体审阅后推进。 |
