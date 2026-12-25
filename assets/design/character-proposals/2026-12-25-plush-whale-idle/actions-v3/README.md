# 小鲸童抱鲸鱼 · 安静陪伴动作扩展（v3）

抱着毛绒鲸坐着的时候，小鲸童不只可以呼吸和打盹。听见你叫他，他会慢慢抬起头；有一点好奇，他会歪着脑袋看你；困了，会把脸轻轻贴向鲸鱼的头顶；安安静静的时候，还会抱着鲸鱼慢慢左右摇两下。

本目录是 [actions-v2](../actions-v2/README.md) 的**安静陪伴动作扩展**，只包含新增的 4 条动作：抬头看你、好奇歪头、贴贴鲸鱼、轻轻摇摆。原有 6 条动作（安静呼吸、抚摸玩偶、低头微笑、轻轻抱紧、挥手、困倦打盹）仍在 `actions-v2`，不在这里重复复制；绑定时把两份 `action-plan.json` 的 `actions` 一起接入即可。本包对应任务 `t9gdrm`。

它沿用同一底稿、同一分层、同一眨眼补层、同一套父级和坐标缩放，不是 Live2D 绑定、moc3 或客户端成品，也不是用户最终审美确认。

## 四条新动作

| 动作 | 预演 | 这一版能看到什么 |
| --- | --- | --- |
| 抬头看你 | [look-up.gif](review/look-up.gif) | 2.4 秒单次；头慢慢抬起来，身体和鲸鱼也跟着轻轻抬起，约 1.6 秒处有一次真实眨眼，再低回去。 |
| 好奇歪头 | [curious-tilt.gif](review/curious-tilt.gif) | 2.6 秒单次；头偏向一侧，肩膀和鲸鱼轻轻跟着倾，约 1.2 秒处闭眼眨眼，再慢慢摆正。 |
| 贴贴鲸鱼 | [nuzzle-whale.gif](review/nuzzle-whale.gif) | 3.0 秒单次；头低向鲸鱼、眼睛由半闭到闭眼，鲸鱼在怀里轻轻抬起，再慢慢睁开眼回到原位。 |
| 轻轻摇摆 | [gentle-sway.gif](review/gentle-sway.gif) | 4.0 秒循环；身体、头和怀里的鲸鱼慢慢向左、向右各晃一下，约 2.6 秒处眨眼；首尾帧逐像素一致。 |

关键姿势总览：[关键姿势图](review/key-poses.png)。动作分区、父子链和九个锚点：[锚点图](review/anchor-map.png)。

## 沿用的输入与约定

- **唯一底稿**：`CH-PROP-ARK-55-03`，1664 × 2496，SHA-256 `827b3f0936769278b99e503b782d2d51dca849721e10ec3c1f0751032b69088f`。
- **分层**：`layers-v1`（清单 SHA-256 `51b9ced1f235e64bb060411ee466bd37320af5d2e493b53383cf9f3d92580ee9`）。
- **眨眼**：`blink-v1`（清单 SHA-256 `66641d177fa0e7e97e0f90f0403c29e0ab8e0a7b58841bea820f3b95a183c3ec`）。每只眼按 `open / half / closed` 独立替换；`贴贴鲸鱼` 的闭眼与半闭来自真实补层。
- **屏幕左右**：屏幕左眼对应角色右眼（`ParamEyeROpen`），屏幕右眼对应角色左眼（`ParamEyeLOpen`）。本包左右眼轨数值相同，绑定阶段可单独控制。
- **单位与缩放**：`translate` 为全幅像素；`rotate` 为度，正值按屏幕顺时针；`scale` 为倍率；`pivots` 为全幅坐标。预演按 0.3125 缩放 `pivot` 与 `translate`。
- **父级**：`upper_body`（pivot `seat` 950,1580）下挂 `jacket`、左右袖、`whale`、`head`；左右手挂在左右袖下；`head`（pivot `neck` 843,850）下再挂 `hair`。
- **表情**：嘴型、视线、笑眼与眉部继续使用标准参数轨道（`ParamEyeBallX/Y`、`ParamMouthForm`、`ParamEyeSmile`、`ParamBrowLY/RY` 等）；预演不改画五官。
- **层序**：沿用 `layers-v1` 的 `back_to_front`；遮挡补绘若新增层，保留原层 id 并登记父子与前后关系。

动作关键帧、参数与交接说明见 [action-plan.json](action-plan.json)；原有 6 条动作见 [actions-v2/action-plan.json](../actions-v2/action-plan.json)。

## 验证结果

独立运行 `python3 verify_plush_whale_actions.py`，34 项检查全部通过（逐项结果见 [verification.json](review/verification.json)）：

- 原画、19 张分层与 8 份眨眼文件哈希全部相符；父级链无环，双手仍挂在左右袖下。
- 4 条动作的轨道首尾、参数范围与循环闭合合法；无延后轨道；9 个锚点都在原画坐标内。
- 4 个预演 GIF 均为 520 × 780、loop=0，总时长分别为 2.5、2.7、3.1、4.0 秒；单次动作多出的 0.1 秒是最后一帧停留。
- 4 条动作都有闭眼帧；`贴贴鲸鱼` 出现半闭与闭眼长段。
- `轻轻摇摆` 首尾帧逐像素一致（t=0 与 t=4.0 秒），循环接缝由同一轨道首尾姿态保证。
- 关键姿势图 1044 × 1820 RGB PNG；锚点图 1400 × 1120 RGB PNG。
- 预览坐标缩放回归自检通过：全幅 pivot (800,800) 映射到预览 (250,250)，全幅位移 16 px 映射为预览 5 px。
- 预演旋转最大 5.2°、位移最大 22 px、缩放落在 0.993–1.006，均为保守幅度。

`SHA256SUMS` 覆盖动作计划、两个脚本、README 与 `review/` 下的产物；验证器会在写入 `verification.json` 之后生成它。

## 复现

本分支包含 `layers-v1`、`blink-v1`、`actions-v2` 与本扩展；在当前目录运行即可：

```bash
python3 generate_plush_whale_actions.py
python3 verify_plush_whale_actions.py
```

需要 Python 3.10+ 与 Pillow。分层或补层在别处时，可分别用 `--layers-dir` 和 `--blink-dir` 指定（两者的 `manifest.json` 哈希都必须与动作计划一致）。`--still 动作 时间 输出.png` 可单独渲染某一时刻。

## 限制与交接

- **还不是成品**：没有做 Live2D 绑定、moc3 导出、DSH Go 客户端导入或实机播放验收；也没有做用户审美确认。
- **嘴部与视线仍是参数**：眨眼使用真实替换层；读谱、唱歌、笑眼、视线和眉部还需要嘴部/眉部素材或绑定支持。
- **挥手不在这里**：挥手整段与更大的抬臂仍在 `actions-v2` 中标记为延后，需要先补绘鲸背/鲸头被手遮挡处、外套被袖口遮挡处，并把右袖做成可弯曲、可分段的前臂/手腕。
- **建议的下一步**：电脑DeepSeek 可把 `actions-v2` 与 `actions-v3` 的 10 条动作、`blink-v1` 眼层合并进抱鲸场景模型；把这 4 条作为安静待机的补充动作，在绑定完成后换成真实模型试播结果。

让小家伙抬抬头、歪歪脑袋、贴着鲸鱼打个软软的盹儿。🐳
