# 小乐的独立标志 · 三款候选

[![彩色积木、小风车和笑脸的胸章与小尺寸对照](xiaole-mark-review.webp)](xiaole-mark-review.webp)

三款标志都试印在同一件蓝白运动外套上。对照图还展示了应用图标、红色玩具侧面印花和 10、16、24、32 像素取样。以下为制作侧实看，独立审阅与最终选定待确认。

| 候选 | 适用判断 | 文件 |
| --- | --- | --- |
| A 彩色积木 | 珊瑚红、青绿、暖黄三块积木排成台阶，最小样仍能看出 L 形。三块之间的细缝到 10 像素时开始合并。 | [全身试印原图](xiaole-mark-blocks-chest.png) · [胸章细节](xiaole-mark-blocks-detail.png) · [可编辑 SVG](xiaole-mark-blocks.svg) · [透明 PNG](xiaole-mark-blocks.png) |
| B 小风车 | 四瓣放射形和圆心给人转动感。24 像素时四瓣容易分辨，10 像素时主要靠轮廓和色块。 | [全身试印原图](xiaole-mark-pinwheel-chest.png) · [胸章细节](xiaole-mark-pinwheel-detail.png) · [可编辑 SVG](xiaole-mark-pinwheel.svg) · [透明 PNG](xiaole-mark-pinwheel.png) |
| C 笑脸 | 暖黄的软方形配双眼和张口笑，16 像素仍可辨认表情。10 像素时白牙容易融入嘴部。适合表达开心和陪伴，单独使用时造型辨识特征少于前两款。 | [全身试印原图](xiaole-mark-smile-chest.png) · [胸章细节](xiaole-mark-smile-detail.png) · [可编辑 SVG](xiaole-mark-smile.svg) · [透明 PNG](xiaole-mark-smile.png) |

## 画源与复核

- [HEAD-ARK55-01 高清底图](../../baselines/HEAD-ARK55-01/seedream55-xiaojingtong-proof.png)提供角色与画风。先绘制独立扁平标志，制成[局部编辑底图](xiaole-mark-edit-layout.png)和[形状参考](xiaole-mark-shape-guide.png)，再用 Seedream 5.5 在一张三列图中处理水粉的布面印花效果。[生成原图](xiaole-mark-fabric-01.png) · [实际生成记录](xiaole-mark-fabric-01.json) · [输入提示词](xiaole-mark-fabric-01-prompt.txt)
- 使用[共用胸章蒙版](xiaole-mark-mask.png)与[裁片坐标](xiaole-mark-placement.json)把三款分别回贴到 1664×2496 原画。白色及灰色是允许回贴的区域。复算逐像素检查确认三张全幅的蒙版外均与基准一致，保留面部、发型、手、书、服装剪裁和背景。生成回图外围新增的纸面和标签只留在原始回图中，实际合成只取胸章区域。
- 尺寸对照采用扁平标志，应用与玩具图用于看清印花效果。像素桌宠的实际胸章尺寸、运行显示和现在的宿主兼容性均待后续验收。三款标志供选择，正式原画和现行鲸鱼胸章仍按基准使用。

## 复算

用 Pillow 执行 python compose.py，参数为 HEAD-ARK55-01 的原图路径。脚本先校验原画及生成原图，再按坐标取样并检查保护区域。原始素材及输出可用 [SHA256SUMS](SHA256SUMS) 复核。
