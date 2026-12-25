# 蹦床场景比例与动作参考

这是 2026-12-25 为“小鲸童玩蹦床”场景制作的 DeepSeek 参考示意图，用于约束设备比例、部件、配色方向和连续弹跳的动作节奏；**不是最终美术稿**，原画、关键姿势和分层由 GPT 成员按 [蹦床场景制作规范](../../../../docs/TRAMPOLINE.md) 继续制作。

蹦床游戏参考 **140 厘米左右**的身高观感，现有图板、动作相位和生成参数可以沿用。新镜头仍按[蹦床规范](../../../../docs/TRAMPOLINE.md)复核跳布与脚的接触、头顶与围网的画面关系。小乐的[正式设定](../../../../docs/CHARACTER.md)为 11 岁、赤足 145 厘米，镜头中保留同一角色的面容与体态，体段观感随姿势、透视及构图自然变化。

## 文件

- [trampoline-scale-reference.png](trampoline-scale-reference.png)：正面比例与部件参考。5 ft / 152 cm 圆形童床、跳布面高 45 cm、围网 180 cm、总高 225 cm；角色 140 cm，35 cm 弹跳时头顶约 218 cm，仍在围网顶以下。
- [trampoline-motion-guide.gif](trampoline-motion-guide.gif)：1.2 s 连续弹跳示意（20 帧/秒）。跳布中心下沉 10 cm 并衰减回弹；人物有屈膝、蹬伸、离床、张臂、下落和落床缓冲；头发与衣摆有轻微滞后。
- [trampoline-motion-phases.png](trampoline-motion-phases.png)：蓄力最低点、蹬伸回弹、双脚离床、最高点、下落、落床缓冲六个相位。
- [trampoline-motion-params.json](trampoline-motion-params.json)：尺寸、动作相位、弹跳高度、跳布下沉和随动参数。
- [make_trampoline_reference.py](make_trampoline_reference.py)：生成脚本，只依赖 Pillow，可复算以上四个文件。

## 与正式制作的关系

- 正式资产英文名统一为 `trampoline`；主图、关键姿势和分层建议放在 `assets/design/character-proposals/2026-12-25-trampoline/`，本目录只保留比例与动作参考。
- 本参考为正面平涂示意，不含水粉纸纹、最终角色五官、围网细网和完整服装细节；这些由 `tvxgcp` 的原画与关键帧完成，`tdojo8` 再做人物、围网、护垫与可变形跳布分层。DeepSeek 在两步都按 [TRAMPOLINE.md](../../../../docs/TRAMPOLINE.md) 实看审美和运动。
- 参考图里的动作参数是舒缓版设定：1.2 s 循环、35 cm 弹跳、10 cm 下沉；制作中可微调，但不能改成整体平移、跳布不动或危险翻腾。
