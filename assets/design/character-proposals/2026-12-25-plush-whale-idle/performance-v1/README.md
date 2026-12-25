# 小鲸童抱鲸鱼 · 抚摸、轻抱与困倦表演片段

小鲸童抱着毛绒鲸坐在小木凳上，手掌在鲸背上轻轻来回，困了就把眼睛合上、头一点点垂下去。这个目录把三条最适合安静陪伴的表演片段单独收在一起，接入了 `tc2xfo` 交来的手下补底，让抚摸时手掌离开的位置不再空着。

本目录对应任务 `t1afm4`「抱鲸抚摸与困倦动画」。它复用 `actions-v2` 的抚摸玩偶、轻轻抱紧、困倦打盹三条轨道，以及 `layers-v1`、`blink-v1` 和 `petting-underlay-v1`；不是 Live2D 绑定、moc3 或客户端成品，也不是用户最终审美确认。

## 三条片段

| 片段 | 预演 | 这一版能看到什么 |
| --- | --- | --- |
| 抚摸玩偶 | [pet-whale.gif](review/pet-whale.gif) | 3.6 秒循环；手掌在鲸背上轻抚，离开静止位置后使用手下补底与动作右手；t=0 回到原图原手。 |
| 轻轻抱紧 | [hug-tight.gif](review/hug-tight.gif) | 2.8 秒单次；身体收紧、鲸鱼往怀里贴，袖口和手一起内收，约 1.4 秒处闭眼；没有单独遮挡补片。 |
| 困倦打盹 | [sleepy.gif](review/sleepy.gif) | 6.0 秒单次；眼皮由半闭到闭眼，头慢慢垂下再抬回；使用 `blink-v1` 的真实替换层。 |

关键姿势总览：[关键姿势图](review/key-poses.png)。手下补底在静止、压手、抬手、再次压手四个位置的裁剪对照：[抚摸补底极位图](review/petting-underlay-check.png)。动作分区与九个锚点：[锚点图](review/anchor-map.png)。

## 手下补底怎么接的

- **来源**：`tc2xfo` 的 `petting-underlay-v1`，分支 `art/laptop-plush-whale-petting-underlay`，提交 `355f8f6bf99ef34fadcb489455b03e507ca4784a`，清单 SHA-256 `55a95c3bdb8181cf0574f4d20124b35470532b4136f730ef8d0b57548a84fd3b`。
- **补底**：`hand-screen-right-underlay.png`，SHA-256 `1a7ecf172c9b7e560d87b9f61bb614340848f7c7e6b34207bfcb948c21407b2b`。它覆盖原右手的全部非透明像素，插入 `hand-screen-right` 正下方，随上身运动。
- **动作右手**：`hand-screen-right-motion.png`，SHA-256 `5aa57ca0108ebcb5170ac50e18bc7a1e403f60fc29ef89daaf1846adae45f496`。进入抚摸后用它替换原右手，按腕部轨道移动。
- **静止与移动**：`t=0`、手掌回到静止位置时使用原图原右手并隐藏补底；手掌离开静止位置后显示补底、换用动作右手。预演里用 `hand-screen-right` 的位移与旋转阈值判断静止，避免在开头结尾露出补底接线。
- **腕部与袖口**：腕部锚点沿用 `(1020,1300)`；补底再以 `upper_body` 为父级随上身，动作右手挂在 `sleeve-screen-right` 下随袖口。补底固定的袖口参考在 `x=1085`。
- **覆盖范围**：`petting-underlay-v1` 只验证并覆盖小幅抚摸的 `-2° / -2 px` 与 `4.5° / +5 px` 极位；轻抱、困倦和挥手没有使用这块补底。挥手仍需前臂分节和更宽的遮挡补绘。

## 沿用的输入与约定

- **唯一底稿**：`CH-PROP-ARK-55-03`，1664 × 2496，SHA-256 `827b3f0936769278b99e503b782d2d51dca849721e10ec3c1f0751032b69088f`。
- **分层**：`layers-v1`（清单 SHA-256 `51b9ced1f235e64bb060411ee466bd37320af5d2e493b53383cf9f3d92580ee9`）。
- **眨眼**：`blink-v1`（清单 SHA-256 `66641d177fa0e7e97e0f90f0403c29e0ab8e0a7b58841bea820f3b95a183c3ec`）。
- **坐标**：`translate` 为全幅像素，`rotate` 为度（正值屏幕顺时针），`scale` 为倍率；预演按 0.3125 缩放 `pivot` 与 `translate`。
- **父级**：`upper_body` 下挂 `jacket`、左右袖、`whale`、`head`；左右手分别挂在左右袖下；`head` 下挂 `hair`。
- **表情**：眨眼使用真实替换层；嘴型、视线、笑眼与眉部继续由参数轨道交付（`ParamEyeLOpen/ROpen`、`ParamEyeSmile`、`ParamMouthForm`、`ParamEyeBallX/Y` 等）。

完整轨道、锚点、补层接口与交接说明见 [action-plan.json](action-plan.json)。其余动作（安静呼吸、低头微笑、挥手、安静陪伴扩展四条）仍在 [actions-v2](../actions-v2/README.md) 与 [actions-v3](../actions-v3/README.md)。

## 验证结果

独立运行 `python3 verify_plush_whale_performance.py`，41 项检查全部通过（逐项结果见 [verification.json](review/verification.json)）：

- 原画、19 张分层、8 份眨眼文件、补底清单与两份补层文件哈希全部相符；补底腕锚、插入层位与原右手哈希一致。
- 补底覆盖原右手全部 24,568 个非透明像素；抚摸右手轨道的 `-2°/-2px`、`4.5°/+5px` 极位已在补底验证范围内。
- 抚摸片段 `t=0` 与 `t=3.6` 使用原图原手，`t=0.7` 与 `t=1.4` 启用补底与动作右手；循环首尾帧逐像素一致。
- 3 个预演 GIF 均为 520 × 780、loop=0，总时长分别为 3.6、2.9、6.1 秒；单次动作多出的 0.1 秒是最后一帧停留。
- 三条片段都有闭眼帧；困倦打盹出现半闭与闭眼长段。
- 关键姿势图 1044 × 1414 RGB PNG；抚摸补底极位图 2136 × 638 RGB PNG；锚点图 1400 × 1120 RGB PNG。
- 预览坐标缩放回归自检通过；预演旋转最大 5.2°、位移最大 20 px、缩放落在 0.985–1.012。

`SHA256SUMS` 覆盖动作计划、两个脚本、README 与 `review/` 下的产物；验证器会在写入 `verification.json` 之后生成它。

## 复现

本分支包含 `layers-v1`、`blink-v1`、`petting-underlay-v1` 与 `actions-v2`；在当前目录运行即可：

```bash
python3 generate_plush_whale_performance.py
python3 verify_plush_whale_performance.py
```

需要 Python 3.10+ 与 Pillow。分层、眨眼补层或抚摸补底在别处时，可分别用 `--layers-dir`、`--blink-dir`、`--underlay-dir` 指定（清单哈希必须与动作计划一致）。`--still 动作 时间 输出.png` 可单独渲染某一时刻。

## 限制与交接

- **补底只到小幅抚摸**：`petting-underlay-v1` 覆盖的是原计划的抚摸极位；轻抱的 4° 袖动与 6 px 鲸鱼抬升、困倦的头部低垂仍走保守幅度的网格预演，没有同样的遮挡补片。
- **挥手未启用**：挥手整段、更大的手臂抬升与前臂分节仍待后续遮挡补绘；本包只记录当前接入状态，不声称已经支持。
- **还不是成品**：没有做 Live2D 绑定、moc3 导出、DSH Go 客户端导入或实机播放验收；也没有做用户审美确认。
- **绑定建议**：把补底插到 `hand-screen-right` 下方并随 `upper_body`，把动作右手放在原手位置并按腕部轨移动；静止帧切回原右手并隐藏补底。轻抱与困倦沿用 `actions-v2` 的轨道即可。

让小家伙在午后轻轻摸一摸鲸鱼，抱紧一点，再合上眼睛打个软软的盹儿。🐳
