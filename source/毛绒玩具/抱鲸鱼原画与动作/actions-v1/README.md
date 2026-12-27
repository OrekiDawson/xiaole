# 小乐抱鲸鱼 · 童趣动作首版

小乐坐在小木凳上，怀里抱着那只蓝绿色的毛绒鲸，头微微低着，安安静静地陪着你。这个目录把这份安静拆成第一组可以绑定的动作：呼吸、抚摸、低头微笑、轻轻抱紧、挥手和困倦打盹。

动作只做关键帧与绑定接口，画面仍只用已归档的 [CH-PROP-ARK-55-03](../../../../玩具/毛绒玩具/xiaojingtong-plush-whale-idle-01.png) 做 2.5D 网格预演；不重绘角色，不复制或改写生产分层，也不是 Live2D 绑定或客户端成品。

本目录记录早期抱鲸鱼童趣动作数据与轻量预演实验。

## 先看看它在动

| 动作 | 预演 | 节奏 |
| --- | --- | --- |
| 安静呼吸 | [idle-breath.gif](review/idle-breath.gif) | 4.8 秒循环；胸口起伏、头微点、鲸鱼跟着呼吸轻轻浮动。 |
| 抚摸玩偶 | [pet-whale.gif](review/pet-whale.gif) | 3.6 秒循环；头偏向怀里的鲸鱼，鲸鱼在手掌下轻轻回弹。 |
| 低头微笑 | [head-smile.gif](review/head-smile.gif) | 2.8 秒单次；低头看鲸鱼，停一会儿，再慢慢抬起来。 |
| 轻轻抱紧 | [hug-tight.gif](review/hug-tight.gif) | 2.8 秒单次；身体收了收，鲸鱼往怀里贴，停一下再放松。 |
| 困倦打盹 | [sleepy.gif](review/sleepy.gif) | 6.0 秒单次；眼皮慢慢合上、头一点一点往下垂，再慢慢睁开。 |
| 挥手打招呼 | 本版不生成 GIF | 2.6 秒单次；只交付绑定参数轨道，等遮挡补绘和手臂分节后再预演。 |

身体节奏与关键姿势可以一页看完：[关键姿势图](review/key-poses.png)。肤色、衣料、毛绒鲸与矮凳的分区和锚点画在 [锚点图](review/anchor-map.png) 里，可供未来明确恢复绑定专项时参考父级关系。

## 动作计划的几个约定

- **唯一底稿**：`CH-PROP-ARK-55-03`，1664 × 2496，SHA-256 `827b3f0936769278b99e503b782d2d51dca849721e10ec3c1f0751032b69088f`。
- **唯一分层输入**：`layers-v1`（分支 `art/laptop-plush-whale-layers-v1`，提交 `5f9a0c4711bf71e6cb98d3bcf13d07620c4d07ca`，清单 SHA-256 `51b9ced1f235e64bb060411ee466bd37320af5d2e493b53383cf9f3d92580ee9`）。层名、bbox 与 alpha 区域只读沿用，未改层文件。
- **位移单位**：`translate` 是全幅像素；`rotate` 是度，正值按屏幕顺时针；`scale` 是倍率。各部位 pivot 也写在全幅坐标里。
- **父级**：`upper_body`（虚拟父级，pivot 在座位 950,1580）下挂 `jacket`、左右袖、左右手、`whale`、`head`；`head`（pivot 在颈部 843,850）下再挂 `hair`。`head` 区域包含头颈与双眼层。
- **表情**：眨眼、嘴型、视线与笑眼以标准 Live2D 参数轨道交付（`ParamEyeLOpen/ROpen`、`ParamEyeSmile`、`ParamMouthForm`、`ParamMouthOpenY`、`ParamAngleX/Y/Z`、`ParamBodyAngleZ`、`ParamBreath`、`ParamEyeBallY` 等）。预演 GIF 保持原画睁眼，不重绘五官。
- **层序**：沿用 `layers-v1` 的 `back_to_front`；遮挡补绘若新增层，请保留原层 id，并在清单里登记父子与前后关系。

完整动作、关键帧与参数都在 [action-plan.json](action-plan.json)。`regions` 写部位和层，`pivots` 写锚点，`actions` 写每个动作的 `tracks`、循环/首尾和预演说明，`rig_handoff` 写交接注意事项。

## 预演为什么有几处“没动手”

`layers-v1` 是可见像素初切：鲸背和鲸头被手挡住的地方、外套被袖口和鲸鱼挡住的地方、手臂下方与颈部，目前还是透明空洞。手、袖子或手臂一发生大的相对位移，空洞就会露出，单层袖子也会被拉长。

所以这一版把预演分成两层：

1. **可以直接看的**：安静呼吸、低头微笑、困倦打盹；以及抚摸玩偶、轻轻抱紧中的头部、身体和鲸鱼动作。5 个 GIF 都只展示这些部分。
2. **先交轨道、等遮挡补绘的**：抚摸玩偶的画面右袖、右手与左手，轻轻抱紧的左右袖与左右手，以及整段挥手动作。它们在 `tracks` 中保留完整关键帧，并标记 `"preview": false`；手/袖的相对位移、大角度抬臂和闭眼眼睑需要后续补绘与更细的手臂分节后再预演。

这并不是把动作省掉：绑定同学拿到的是完整参数轨道；预演只是先验证节奏、幅度和身体重心。预演方法是用分层 alpha 做软遮罩，对单张原画做加权逆向网格变形，所以它适合看方向，不适合替代正式分层动画。

## 验证结果

独立运行 `python3 verify_plush_whale_actions.py`，摘要如下（完整逐项结果见 [verification.json](review/verification.json)）：

- 原画存在、尺寸 1664 × 2496、SHA-256 与计划一致；分层清单 SHA-256 与计划一致；清单内 19 张 RGBA 层的文件哈希全部相符。
- 6 个动作 id 唯一；所有轨道的首尾时间、首尾值、参数范围与循环闭合检查通过；区域父级链无环，9 个锚点均在原画坐标内。
- 5 个预演 GIF 均为 520 × 780、loop=0，总时长分别为 4.8、3.6、2.9、2.9、6.1 秒；单次动作多出的 0.1 秒是最后一帧停留。
- 关键姿势图 1044 × 2226 RGB PNG；锚点图 1400 × 1120 RGB PNG。
- 挥手动作确认 `preview=false` 且 `preview_file=null`，没有被写成已经预演。
- 预演动作的旋转最大 5.2°、位移最大 20 px、缩放落在 0.985–1.012，均为保守幅度。

复跑时用 `--skip-checksums` 只生成[验证报告](review/verification.json)。需要内部核对文件完整性时，可由验证器在本地生成临时校验清单。

## 复现

需要 Python 3.10+ 与 Pillow；不依赖 numpy、ffmpeg 或网络。动作分支本身不携带生产分层，运行时请把 `--layers-dir` 指向 `t1oui6` 的 `layers-v1`（分层的 `manifest.json` SHA-256 必须与动作计划一致）：

```bash
# 在当前目录，使用同级的 layers-v1
python3 generate_plush_whale_actions.py
python3 verify_plush_whale_actions.py

# 分层工作树在别处时
python3 generate_plush_whale_actions.py --layers-dir /path/to/layers-v1
python3 verify_plush_whale_actions.py --layers-dir /path/to/layers-v1
```

生成脚本会先核对原画和分层清单的哈希，再按 `action-plan.json` 渲染，最后写出 5 个 GIF、关键姿势图和锚点图。`--still 动作 时间 输出.png` 可以只渲染某一时刻，便于绑定前对姿势。

## 历史绑定方案与未完成事项

- 原方案拟补：鲸背/鲸头被双手遮住的毛绒面、外套被袖口与鲸鱼遮住的衣料、手臂下方及颈部；再补闭眼眼睑和嘴型素材。
- 把画面右袖（`sleeve-screen-right`）与右手（`hand-screen-right`）做可弯曲的前臂/手腕分节，让挥手的整段动作能落地。
- 绑定后把 `tracks` 转成模型动作；`ParamWaveArm` 可对应现有的挥手手臂参数，`ParamBreath` 与头部/身体角度参数可直接沿用现有命名。
- 本版没有在 DSH Go 客户端、伙伴小屋或实体扬声器环境里验证；它首先是给 Live2D 绑定和动画设计的可读入口。

后续已完成的局部补层与预演见[第二版](../actions-v2/README.md)。

## 现行使用边界

本目录为历史动作与分层研究素材，保留原画引用、参数、校样、验证结论及复现方法。现行项目优先静态绘本，Live2D 暂停；不要求补做未完成的动画、分层、绑定或客户端验收，也不以预演通过代替正式美术双审。正式画页与有效候选分别登记，现行规则见[制作规范](../../../../docs/制作规范.md)。
