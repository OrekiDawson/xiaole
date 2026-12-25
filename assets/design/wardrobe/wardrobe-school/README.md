# 小乐的少先队员校园衣柜

![夏季、春秋、冬季和校园活动装，以及红领巾的平铺、胸前和背面示意](school-uniform-reference-v2.png)

四套校服共用红领巾结构，靠领口、袖长、面料厚薄和裤装区分用途。夏装用白色翻领短袖和深色短裤，春秋装用浅蓝拼白运动夹克，冬装以灰蓝绗缝外套保暖，校园活动装采用素白衬衫和藏蓝长裤。衣身采用留白的通用设计。

第二版参考图采用大号红领巾的平铺比例，底边 120 cm，两腰各 72 cm，底边所对的钝角约为 113°。肩背图表现贴合肩胛、钝角对准脊柱的宽浅背片。画人物时，先核对胸前的小布结与双尖尾、背片朝向，以及翻领与三角布的遮挡关系。肩侧布幅随服装和动作自然变化。[可编辑参考图](school-uniform-reference-v2.svg) · [佩戴技术参考与依据](../../baselines/school-uniform/README.md)

人物试穿沿用[角色设定](../../../../docs/CHARACTER.md)与[美术规范](../../../../docs/ART-STYLE.md#少先队员校园服装系列)，校园和居家使用情境见[学习与校园生活规范](../../../../docs/LEARNING-LIFE.md#35-校园生活)。

## 夏季校服试穿候选

- **正视**呈现白色短袖、藏蓝短裤、浅色运动鞋，以及胸前布结和双尖尾。独立审阅确认角色辨识度及红领巾前视结构。回图仍带手表和背景色块，画面左侧的手有遮挡，平结略大，巾尾偏宽短。[全身原图](xiaole-school-summer-try-on-01.png) · [提示词](school-summer-try-on-prompt.txt) · [生成记录](xiaole-school-summer-try-on-01.json) · [当时使用的款式参考](school-uniform-reference.png)
- **侧背**呈现白色翻领边缘与红色背片的叠压，宽浅三角的钝角落在背部中线附近。侧脸、双手轮廓、运动鞋和白袜均可辨，背景为暖米白纸面。独立放大审阅确认翻领的遮挡关系、鞋袜衔接及站姿自然。背片下缘比示意稍长，右下保留有原回图的淡水印。这一角度主要用于核对背片与衣领，胸前布结与双尖尾可对照正视稿。[侧背合成候选](xiaole-school-summer-back-try-on-03.png)

春秋、冬季和校园活动装目前为款式参考。

### 侧背合成来源

首张回图呈现了肩背结构，但漏画鞋袜。补绘回图有完整鞋袜，同时带回了蓝橙色块。合成候选仅取补绘回图的鞋袜和相邻接地阴影，其余画面采用首张侧背回图。用 Pillow 将补绘回图、首张回图转为 RGB，按此顺序与 L 模式蒙版传给 Image.composite，即可复算合成像素。[首张回图](xiaole-school-summer-back-try-on-01.png) · [提示词](school-summer-back-try-on-prompt.txt) · [生成记录](xiaole-school-summer-back-try-on-01.json) · [补绘回图](xiaole-school-summer-back-try-on-02.png) · [补绘提示词](school-summer-back-footwear-edit-prompt.txt) · [补绘记录](xiaole-school-summer-back-try-on-02.json) · [合成蒙版](school-summer-back-footwear-mask.png)
