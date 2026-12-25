# 抱鲸鱼挥手：遮挡补层与右袖分节

小鲸童抱着毛绒鲸坐在木凳上。要抬手挥两下，画面右袖一抬起，原本被袖子盖住的外套侧、纸背景和鲸背就会露出来；只有已归档的 `petting-underlay-v1` 那小块抚摸补层不够用。这个目录补上这些隐藏面，并把画面右袖拆成上臂和前臂，让后续的挥手动作可以弯肘，而不是把整条袖子像一块硬纸板一样掀起来。

本目录对应任务 `t1f9na`「抱鲸挥手遮挡补绘与右袖分节」，承接 `layers-v1`（`t1oui6`）、`tc2xfo` 的抚摸遮挡补层与 `tzluht` 的 `actions-v4`。它交付的是**分层素材与遮挡补层**，不是新的挥手 GIF、Live2D 绑定或客户端成品。旧层文件全部保留，没有覆盖。

## 先看哪里

- [旧层 vs 新层极位对比](review/old-new-compare.png)：左图是旧层整袖抬起 `-42°`，洋红是露底；中图是新层同一姿势；右图是新层弯肘（上臂 `-10°`、前臂 `-50°`）。
- [右袖极位合成](review/extreme-whole-42.png) 与 [弯肘合成](review/extreme-bent.png)。
- [分层卡片](review/layer-cards.png)：原袖、上臂、前臂、袖下补层、鲸背补层与新层极位。
- [manifest.json](manifest.json)：图层哈希、锚点、插入顺序、父级建议、试验姿势与限制。

## 发现的缺口

- `layers-v1` 的 `sleeve-screen-right` 占 129,527 个像素，`hand-screen-right` 占 24,568 个像素。除它们自己外，没有任何一层在这些位置有像素；原图没有留下“袖子底下是什么”的画面。
- 旧 `wave` 动作让整条右袖绕肩旋转：`-38° / -42° / -20°`，画面右手另有约 `±10°` 的腕部摆动，`ParamWaveArm` 只交参数曲线。整袖抬到 `-42°` 时，外套侧与纸背景会出现大片空洞。
- 现有 `petting-underlay-v1` 只覆盖小幅抚摸的 `-2°/-2px` 与 `4.5°/+5px`，补的是手下的鲸身，不补整条袖子下面的外套与背景。
- 所以这一版做两件事：补 `sleeve-screen-right` 占位下的外套侧与纸背景；把手的位置补成连续的鲸背，并把右袖拆成上臂/前臂。

## 交付图层

全部是 1664×2496 RGBA、左上角 `(0,0)`、全幅透明层，不复制旧层到新文件里。

| 图层 | 位置 | 用途 |
| --- | --- | --- |
| `sleeve-screen-right-upper.png` | 画面右袖肩部到肘部 | 替换原整袖的上臂段；父级建议 `upper_body`，绕 `shoulder_screen_right` 旋转。 |
| `sleeve-screen-right-forearm.png` | 肘部到袖口 | 前臂/手腕段；父级建议上臂层，绕肘锚旋转；原 `hand-screen-right` 的父级改为前臂。 |
| `wave-sleeve-underlay.png` | 原整袖的整个轮廓 | 袖子抬起后露出的外套侧与纸背景。补的是被袖子遮住的面，不是给袖子加第二层。 |
| `wave-whale-underlay.png` | 手洞与手边一圈鲸背 | 画面右手离开鲸背后，补出连续的鲸身，盖住原来的手形空洞与手边皮肤阴影。 |

- 旧 `sleeve-screen-right`、`hand-screen-right`、`plush-whale` 等源层在 `layers-v1` 中保持不变。
- 袖下补层里只补了外套蓝与纸背景；短裤没有重画，现有 `shorts` 层继续在原位置显示。这样避免了在袖口下方硬造一条深色横带。
- 鲸背补层来自鲸层周边干净像素的扩散补全，补的是“手离开后”的状态；它只在手离开鲸背时显示，静止时隐藏。

## 拆分、锚点与静止还原

- 肩锚 `shoulder_screen_right=(1110,830)`，肘锚 `elbow_screen_right=(1215,1154)`，腕锚 `wrist_screen_right=(1020,1300)`。
- 拆分线为 `y = 1150 + 0.20 * (x - 1200)`，肘部上下各留 22 px 重叠。重叠区两层各取 `1 - sqrt(1 - a/255)`，使两层叠加后的 alpha 等于原袖 alpha：`1 - (1 - a1)(1 - a2) = a`。
- 在上臂之上叠前臂，静止时 `sleeve-screen-right-upper.png + sleeve-screen-right-forearm.png` 与旧 `sleeve-screen-right` 逐像素相同。
- 旧层（19 张）的 id 与文件不变；新的上臂、前臂层使用 `-upper` / `-forearm` 后缀。若后续动作工程想沿用 `sleeve-screen-right` 这个 id 指向上臂，必须在动作映射里显式改指，不能覆盖旧文件。
- 新层建议顺序：

```
background, stool, shorts, jacket, wave-sleeve-underlay,
sleeve-screen-right-upper, sleeve-screen-right-forearm, sleeve-screen-left,
sock/leg/shoe 各层, plush-whale, wave-whale-underlay, hand-screen-right, hand-screen-left, head, hair, eyes
```

- `wave-sleeve-underlay` 在静止时被拆分袖完整盖住，所以静止画面仍然逐像素还原原图。
- `wave-whale-underlay` **静止时必须隐藏**，否则会盖住原本可见的鲸背纹理；它的显示条件是“画面右手离开鲸背”。这一点与 `petting-underlay-v1` 的手动补层相同。

## 验证

在本目录运行：

```bash
python3 rebuild_wave_layers.py
python3 verify_wave_layers.py
```

验证器检查：源图/源层/抚摸补层/动作计划哈希；四个新层的尺寸、透明度、哈希与 bbox；上臂+前臂是否逐像素重建旧袖；静止合成是否逐像素还原原图；整袖 `-42°` 与弯肘 `-10°/-50°` 极位是否还有透明洞；袖下与鲸背补层是否覆盖各自空区；检查图尺寸与 README 说明。

独立运行验证器，12 项检查全部通过；逐项结果见 [review/verification.json](review/verification.json)。不要把它当成正式 Live2D 绑定：这仍是 2.5D 分层验证，没有客户端、moc3 或实体设备实播。

## 限制与下一步

- **这是补层和拆分，不是新的挥手动画**。旧 `wave` 仍只有参数轨道；下一步需要把 `sleeve-screen-right` 的旋转拆到上臂/前臂、把 `hand-screen-right` 挂到前臂，再跑动作轨道与极位合成。现有 `actions-v2/v4` 没有在这里改动。
- 袖下外套侧和纸背景是由可见区域颜色/纹理推补的，形状依据可见肩、腰与袖口位置推断；整袖大角度抬起时，补出的外套边缘和纸面仍可能有推补痕迹。鲸背补层是扩散补全，手洞和皮肤阴影已补，但笔触不是手绘精修。
- 静止时 `wave-whale-underlay` 隐藏、`wave-sleeve-underlay` 被袖盖住；集成时必须遵守这个显示条件，才能保持 `layers-v1` 的静止画面。
- 只处理画面右袖与画面右手；画面左袖、左手、头部、鲸鱼脸部等没有改动。
- 没有重新生成整张原画，没有改画风；未接入 Live2D，未做客户端验收，未并入 master。
