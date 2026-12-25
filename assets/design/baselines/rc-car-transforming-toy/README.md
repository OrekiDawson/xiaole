# 遥控车与变形玩具结构参考

2026-12-25 为“小鲸童玩遥控车与变形玩具”场景制作的 DeepSeek 结构/比例示意，**不是定稿美术**。正式原画、关键姿势、分层与动画由 GPT 成员按 [遥控车与变形玩具制作规范](../../../../docs/RC-CAR-TRANSFORMING-TOY.md) 制作，资产英文名分别为 `rc-car`、`transforming-toy`。

- [rc-car-transforming-toy-reference.png](rc-car-transforming-toy-reference.png)：左侧遥控车与遥控器；右侧小汽车、小火车、鲸鱼机器人三形态示意。
- [params.json](params.json)：尺寸、遥控器、动作循环与变形部件/顺序约束。
- [make_reference.py](make_reference.py)：生成脚本（Pillow）。

要点：遥控车车约 32×18×16、轮 Ø9、遥控器 14×9×4，车轮转角=位移/半径、前轮转向与弧线一致，孩子视线随车；变形玩具由同一批部件和转轴/折叠/卡扣在三形态间转换，不用整体渐变、部件不凭空出现/消失；具体结构以正式结构参考与关键姿势为准。
