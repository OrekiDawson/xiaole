# 小鲸童抱鲸鱼 · 童趣动作二版（接入眨眼）

小鲸童还是那样坐在小木凳上，抱着蓝绿色的毛绒鲸。到了二版，他的眼皮会真的慢慢合上再睁开，肩膀和双手也跟着呼吸、抚摸和抱紧的节奏动起来。

这一版以首版 [actions-v1](../actions-v1/README.md) 为基础，接入了 `tn7n3m` 的眨眼补层，并修正了首版预演里的坐标缩放和手袖父级。它仍是动作关键帧与 2.5D 网格预演，**不是 Live2D 绑定或客户端成品**；也不是用户最终审美确认。首版文件和预览原样保留，作为历史版本。

本目录对应任务 `tqzn49` 的后续二版。

## 二版改了什么

1. **真实眨眼**：接入 `blink-v1` 的左右眼 `open / half / closed` 替换层。静止睁眼直接来自完整原画；进入半闭或闭眼时，按 `head` 父级的总变换把对应眼层贴回去，眼下底色由补层自带。`sleepy` 现在能看到半闭到闭眼、再慢慢睁开的连续过程。
2. **修正预演坐标**：`action-plan.json` 中的 `translate` 与锚点都是全幅 1664 × 2496 像素；首版预演在 520 × 780 画布上直接使用了它们，导致实际预览幅度被放大约 3.2 倍。二版统一按 `preview.scale_from_fullres = 0.3125` 缩放后才送入网格变形，动作幅度因此比首版更克制、更接近全幅设定。验证器加入了这条回归自检。
3. **手袖父级修正**：`hand-screen-left` 改挂到 `sleeve-screen-left` 下，`hand-screen-right` 改挂到 `sleeve-screen-right` 下；袖子转动时手会跟袖口一起走，不再从袖口脱开。
4. **抚摸与轻抱重新进入预演**：手袖相对位移既然接上了，`抚摸玩偶` 和 `轻轻抱紧` 的手指、手腕与袖口动作也回到 GIF 中。`挥手` 仍保留为只交参数轨道的大角度动作，等遮挡补绘和右袖分节后再预演。

## 动作一览

| 动作 | 预演 | 这一版能看到什么 |
| --- | --- | --- |
| 安静呼吸 | [idle-breath.gif](review/idle-breath.gif) | 4.8 秒循环；胸口起伏、头微点、鲸鱼轻浮，约 2.9 秒处有一次真实闭眼。 |
| 抚摸玩偶 | [pet-whale.gif](review/pet-whale.gif) | 3.6 秒循环；右手在鲸背上轻抚、左手跟着鲸头，鲸鱼回弹；约 2.3 秒处眨眼。 |
| 低头微笑 | [head-smile.gif](review/head-smile.gif) | 2.8 秒单次；低头看鲸鱼、停留、抬头；约 1.2 秒处闭眼微笑。 |
| 轻轻抱紧 | [hug-tight.gif](review/hug-tight.gif) | 2.8 秒单次；身体收紧、鲸鱼往怀里贴，袖口与手一起内收；约 1.4 秒处闭眼。 |
| 困倦打盹 | [sleepy.gif](review/sleepy.gif) | 6.0 秒单次；眼皮半闭到闭眼，头一点点下垂；嘴型、哈欠与视线仍由参数轨道交付。 |
| 挥手打招呼 | 本版不生成 GIF | 2.6 秒单次；只交付绑定参数轨道；袖旋转峰值 42°，待遮挡补绘和手臂分节后再预演。 |

关键姿势一次看：[关键姿势图](review/key-poses.png)。动作分区、父子链与九个锚点：[锚点图](review/anchor-map.png)。关键姿势图现在包含闭眼帧，困倦动作同时给了半闭、闭眼与睁眼回到原位的对照。

## 输入与约定

- **唯一底稿**：`CH-PROP-ARK-55-03`，1664 × 2496，SHA-256 `827b3f0936769278b99e503b782d2d51dca849721e10ec3c1f0751032b69088f`。
- **分层**：`layers-v1`（分支 `art/laptop-plush-whale-layers-v1`，提交 `5f9a0c4711bf71e6cb98d3bcf13d07620c4d07ca`，清单 SHA-256 `51b9ced1f235e64bb060411ee466bd37320af5d2e493b53383cf9f3d92580ee9`）。
- **眨眼补层**：`blink-v1`（分支 `art/laptop-plush-whale-blink`，提交 `dc9f4a34aa57e396c0772d5e6a57c51b09004481`，清单 SHA-256 `66641d177fa0e7e97e0f90f0403c29e0ab8e0a7b58841bea820f3b95a183c3ec`）。
- **单位**：`translate` 为全幅像素；`rotate` 为度，正值按屏幕顺时针；`scale` 为倍率；`pivots` 为全幅像素坐标。二版预演按 0.3125 缩放 `pivot` 与 `translate`。
- **父级**：`upper_body`（pivot `seat` 950,1580）下挂 `jacket`、左右袖、`whale`、`head`；左右手分别挂在左右袖下；`head`（pivot `neck` 843,850）下再挂 `hair`。
- **眼睛**：屏幕左眼是角色右眼，对应 `ParamEyeROpen`；屏幕右眼是角色左眼，对应 `ParamEyeLOpen`。五个预演动作的左右眼轨数值相同；绑定阶段可以单独控制。`open` 直接使用原画睁眼，`half`/`closed` 由 `blink-v1` 提供，每只眼每帧独立替换，保持全幅 `(0,0)` 坐标。
- **表情**：嘴型、视线、笑眼与眉部仍使用标准参数轨道（`ParamMouthForm`、`ParamMouthOpenY`、`ParamEyeBallY`、`ParamEyeSmile`、`ParamBrowLY/RY` 等）。预演不改画五官，只做眼层替换。
- **层序**：沿用 `layers-v1` 的 `back_to_front`；遮挡补绘若新增层，请保留原层 id 并在清单中登记父子与前后关系。

完整动作、关键帧和参数在 [action-plan.json](action-plan.json)。`revision` 记录二版变更，`regions` 写部位和层，`pivots` 写锚点，`actions` 写轨道，`rig_handoff` 写绑定交接。

## 验证结果

独立运行 `python3 verify_plush_whale_actions.py`，36 项检查全部通过（逐项结果见 [verification.json](review/verification.json)）：

- 原画 1664 × 2496，SHA-256 与计划一致；`layers-v1` 清单与 19 张 RGBA 层全部相符；`blink-v1` 清单与左右眼 `open/skin/half/closed` 八份文件全部相符。
- 6 个动作的轨道首尾、参数范围与循环闭合合法；9 个锚点在原画范围内；父级链无环；左右手已确认挂在左右袖下。
- 预览坐标缩放回归自检通过：全幅 pivot (800,800) 映射到预览 (250,250)，全幅位移 16 px 映射为预览 5 px。
- 5 个预演 GIF 均为 520 × 780、loop=0，总时长分别为 4.8、3.6、2.9、2.9、6.1 秒；单次动作多出的 0.1 秒是最后一帧停留。
- 安静呼吸与抚摸玩偶的首尾帧逐像素一致（t=0 与 t=动作时长），循环接缝由同一轨道首尾姿态保证。
- 5 个预演动作都有闭眼帧：安静呼吸、抚摸玩偶、低头微笑、轻轻抱紧各有 1 个双眼闭合帧；困倦打盹出现半闭与闭眼长段（按单眼帧计：半闭 18、闭眼 56），并回到睁眼。
- 关键姿势图 1044 × 2226 RGB PNG；锚点图 1400 × 1120 RGB PNG。
- 挥手动作确认 `preview=false`、无 GIF，袖旋转峰值 42°；未把静态姿态图当作动画成品。
- 预演动作的旋转最大 5.2°、位移最大 20 px、缩放落在 0.985–1.012，均为保守幅度。

`SHA256SUMS` 覆盖动作计划、两个脚本、README 与 `review/` 下的产物；验证器会在写入 `verification.json` 之后生成它。

## 复现

本分支已包含 `layers-v1`、`blink-v1` 与 `actions-v1`/`actions-v2`；在当前目录运行即可：

```bash
python3 generate_plush_whale_actions.py
python3 verify_plush_whale_actions.py
```

需要 Python 3.10+ 与 Pillow。分层或补层在别处时，可分别用 `--layers-dir` 和 `--blink-dir` 指定（两者的 `manifest.json` 哈希都必须与动作计划一致）。`--still 动作 时间 输出.png` 可单独渲染某一时刻。

## 限制与交接

- **还没接的**：挥手整段；更大的抬臂、挥手手臂和手袖大位移需要先补绘鲸背/鲸头被手遮挡处、外套被袖口遮挡处、手臂下方与颈部，并把右袖做成可弯曲、可分段的前臂/手腕。二版预演只覆盖当前保守幅度。
- **表情只做眼睛**：眨眼使用真实替换层；嘴型、笑意、视线与眉部仍是参数轨道，绑定阶段需要嘴部/眉部素材或变形支持。
- **不是成品**：没有做 Live2D 绑定、moc3 导出、DSH Go 客户端导入或实机播放验收；也没有做用户审美确认。
- **建议的下一步**：电脑DeepSeek 可直接把 `action-plan.json` 的 6 个动作和 `blink-v1` 的眼层接入新场景模型；`ParamWaveArm` 对应挥手，`ParamBreath` 与头/身体角度参数沿用现有命名。绑定后把实际播放结果回传，再决定是否把挥手与更大动作放进正式候选。

让他在午后抱稳鲸鱼，慢慢眨一下眼，再悄悄打个小盹儿。🐳
