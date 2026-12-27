# 小乐抱鲸鱼 · 分层动作预演二版

这一版接续[首版动作计划](../actions-v1/README.md)和[抱鲸鱼分层](../layers-v1/README.md)，把已经交付的[右手遮挡补底](../petting-underlay-v1/README.md)和[半闭、闭眼补层](../blink-v1/README.md)真正接入分层合成。它仍然是动作预演，不是 Live2D 绑定，也不是客户端成品。

## 先看预演

| 动作 | 预演 | 节奏与范围 |
| --- | --- | --- |
| 抚摸玩偶 | [pet-whale-v2.gif](review/pet-whale-v2.gif) | 3.6 秒循环。右手在毛绒鲸背上轻轻抚两下，头稍稍偏向玩偶；2.3 秒处闭眼一帧。 |
| 困倦打盹 | [sleepy-v2.gif](review/sleepy-v2.gif) | 6.1 秒单次播放，含回到原姿势后的末帧。眼皮慢慢合上、头往下点、身体和毛绒鲸跟着沉一沉，再睁眼回到原姿势。 |

- [关键姿势总览](review/key-poses-v2.png)：两行动作、每行四个时刻，标出睁眼/半闭/闭眼与原手/补底手。
- [右手遮挡补底与腕部弯曲局部图](review/hand-detail-v2.png)：原手静止、压低、抬起、回落并眨眼四个时刻的局部放大。
- [真实眼睑开合局部图](review/eye-detail-v2.png)：睁眼、半闭、闭眼、回睁的局部放大。

## 本版接入的层次

1. 使用 `layers-v1` 的 19 张真实 RGBA 图层逐层合成。上体各层先在静止坐标中合成为一组，再整体应用 `upper_body` 变换，避免相邻硬边图层被分别重采样后露出纸面底色。静止画面与归档原画逐像素一致。
2. 画面右手在抚摸时使用 `petting-underlay-v1` 的补底与动作右手，并以腕部为轴做 67 像素渐变：靠近袖口固定，越靠近指尖位移越明显。右手动作幅度为抬高 −2.0°、向上 2 像素，压低 +4.5°、向下 5 像素。静止极位使用首版原手并隐藏补底。
3. 眼睑按 `ParamEyeLOpen` 与 `ParamEyeROpen` 的真实值切换睁眼、半闭、闭眼三种图层。阈值写在 `action-plan.json` 的 `layer_preview.eye_state_thresholds` 中。
4. 修正了首版渲染器没有读取 `upper_body` 枢轴的问题，二版明确绕座位枢轴 `(950, 1580)` 做前倾与缩放。
5. 困倦动作保留首版 6.0 秒节奏和眼睑时序，但把头部、头发、上体与毛绒鲸的位移和旋转收敛到首版的约 70%～75%。这样能减少初切分层在轮廓外露出的、尚未补绘的背景；若未来恢复动画专项，可在完成头部与身体遮挡补层后重新评估幅度。

## 资产与复算

- 输入：唯一原画 [xiaojingtong-plush-whale-idle-01.png](../../../../玩具/毛绒玩具/xiaojingtong-plush-whale-idle-01.png)、[layers-v1 清单](../layers-v1/manifest.json)、[blink-v1 清单](../blink-v1/manifest.json)与 [petting-underlay-v1 清单](../petting-underlay-v1/manifest.json)。三份清单的哈希都写在动作计划中，生成器先核对再出图。
- 本目录：[动作计划](action-plan.json)、[生成器](generate_plush_whale_actions_v2.py)、[独立验证器](verify_plush_whale_actions_v2.py)、[验证报告](review/verification.json)与[生成报告](review/render-report.json)。复跑时可用 `--skip-checksums` 跳过临时校验清单。
- 在 `actions-v2` 目录运行以下命令，需要 Python 3.10+ 与 Pillow：

```sh
python3 generate_plush_whale_actions_v2.py
python3 verify_plush_whale_actions_v2.py
```

生成器会重建两张 GIF、三张校对图和生成报告。验证器独立核对来源哈希、轨道首尾、眼睑与右手计数、GIF 元数据、19 张分层静止重建和校对图尺寸。Linux 使用 Noto CJK 或 Droid 中文字体，Windows 使用系统微软雅黑，校样文字会随字体有所差异。

## 验证结果

- 验证器共 23 项检查全部通过；详细逐项结果见 [review/verification.json](review/verification.json)。
- 19 张分层静止顺序合成与原画逐像素一致，合成过程无透明洞；动作预演每一帧也都检查了不透明度，没有透明洞。
- `pet_whale` 生成 36 帧并保存为 36 帧，总时长 3600 毫秒，首尾相接为循环；右手在原手与补底手之间切换后能回到静止极位，眼部在 2.3 秒闭眼一帧。
- `sleepy` 生成 61 帧，保存为 51 帧（连续相同帧被合并并保留时长），总时长 6100 毫秒；睁眼、半闭、闭眼共约 24、10、27 帧；首尾帧完全一致，确认回到原姿势。
- 两眼在 `pet_whale` 中各闭眼 1 帧；右手在 `pet_whale` 中 2 帧使用原手、34 帧使用补底手。`sleepy` 全程使用原手。
- 本版本的 Live2D 绑定、客户端加载、真机显示与用户审美定稿均未做，不能把这些预演当作正式发行验收。

## 已知边界

- 只呈现了已经交付补底的画面右手；画面右袖和左手保持固定。左臂分节、左手遮挡补底与挥手动作未纳入本版，不列为当前待办。
- 眼睑是真实补层，但张口哈欠、嘴型变化、视线与笑眼仍只有参数轨道，没有嘴型分层，未在预演中出现。
- `layers-v1` 是二值 alpha 的可见像素初切。为了不露出白纸，生成器在角色轮廓内部使用原画像素作临时遮挡底，轮廓外缘用纸面推补；这只是动作预演的过渡办法，不是正式补绘。头部外缘下移时仍可能看到推补纸面的浅色边，`sleepy` 正是为此收敛了点头幅度。
- 本版没有修改 `layers-v1`、`blink-v1` 或 `petting-underlay-v1` 的源文件，也没有新增 Live2D 参数绑定、客户端入口或发布包。

## 现行使用边界

本目录为历史动作与分层研究素材，保留原画引用、参数、校样、验证结论及复现方法。现行项目优先静态绘本，Live2D 暂停；不要求补做未完成的动画、分层、绑定或客户端验收，也不以预演通过代替正式美术双审。正式画页与有效候选分别登记，现行规则见[制作规范](../../../../docs/制作规范.md)。
