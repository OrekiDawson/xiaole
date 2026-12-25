# 背景与家具参考图

这是 2026-12-25 选定的道具、家具与场景背景基准图，供 ART-STYLE 引用和后续场景制作对照。完整规则见 [道具与家具美术基准](../../../../docs/FURNITURE-STYLE.md) 与 [美术规范](../../../../docs/ART-STYLE.md) 的“场景背景与道具材质”一节；首轮检查见 [背景与道具一致性检查](../../../../docs/verification/BACKGROUND-PROP-CONSISTENCY-2026-12-25.md)。

## 背景参考

[background-reference.webp](background-reference.webp)：

- 合格样本：抱鲸鱼（`art/phone-plush-whale-static` 合入的主分支原画）、拍手踏步、开心蹦跳、摇摇车新版，四张场景背景都是暖米白纸面，实测均值约 `#F1E9DE`、`#F0E6D9`、`#F0E7DA`、`#F3EADF`。抱鲸鱼的纸面近看作为纹理样本。
- 目标：背景均值约 `#F1E8DC`（H 33–37°、S 7–10%、V 93–96%，R−B 18–24）。
- 允许：米白纸面、轻微暖灰或淡赭色水彩晕染、柔和冷灰蓝地面投影。
- 不允许：纯白或灰暗底、冷蓝或偏绿色调、横向彩色渐变、大面积饱和背景色块。
- 偏差示例：歌本原图的背景偏白，并带蓝色方块、蓝色地面带和橙色斜光块；该原图保留为历史参考，当前场景背景需另行统一。

## 家具参考

[furniture-reference.webp](furniture-reference.webp)：

- 凳子同款：抱鲸鱼原画中的木凳，圆角矩形座面、外撇腿、H 形横撑，木色与柔和水粉笔触作为三处凳子的共同样本。
- 桌子同款：搭积木原画中的整板圆角桌面、直方腿和围板。
- 椅子变体：搭积木原画中的椅子可见靠背；与凳子共用座板、腿、横撑和收边。
- 木材色板：`#E8C496` 亮面、`#D4A677` 座面与受光侧面、`#B48561` 背光面、`#967056` 桌下阴影、`#A8B5C0` 冷灰投影。

> 参考图是审阅拼版，源文件以对应分支和提交为准：抱鲸鱼原画（主分支）、搭积木 `d9f020e`、木火车 `83e0b7f`、拨浪鼓 `art/phone-rattle-shoes-refine`、好奇 `art/phone-xiaojingtong-curious`、歌本原画（主分支）、拍手踏步 `art/phone-clap-step-static`、开心蹦跳 `art/phone-happy-hop-static`、摇摇车 `art/desktop-kiddie-ride-gouache-upgrade`。
