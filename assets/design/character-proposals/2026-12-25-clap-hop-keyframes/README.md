# 小鲸童拍手踏步与蹦跳定帧

从现有的拍手准备姿势和蹦跳腾空姿势补出相邻阶段。每组只用一次 Seedream 5.5 图生图，第一参考固定为 [HEAD-ARK55-01](../../baselines/HEAD-ARK55-01/README.md)，第二参考使用各自已归档的静态候选。保留两张原始回图、提示词和真实生成参数。

| 动作 | 原始高清与生成记录 | 可交接关键帧 |
| --- | --- | --- |
| 拍手踏步 | [2496 × 1664 双格原图](clap-contact-recovery.png) · [提示词](clap-contact-recovery-prompt.txt) · [生成记录](clap-contact-recovery.json) | [合掌](frames/clap-contact.png) · [分掌回收](frames/clap-recovery.png) · [接触点校样](review/clap_step-anchors.webp) |
| 开心蹦跳 | [2816 × 1584 双格原图](hop-takeoff-landing.png) · [提示词](hop-takeoff-landing-prompt.txt) · [生成记录](hop-takeoff-landing.json) | [推地起跳](frames/hop-takeoff.png) · [落地屈膝](frames/hop-landing.png) · [接触点校样](review/happy_hop-anchors.webp) |

[姿势顺序与接触点](keyframe-plan.json)记录原有准备帧 05474b9、腾空帧 9e18b6e、四张拆开的关键帧和各帧像素坐标。青色点标手掌及手腕，珊瑚红点标鞋底、踝部或膝部。姿势图可独立使用，点位供动作绑定时微调。

- 拍手画面左脚保持承重，画面右脚鞋尖点地。分掌回收图的右鞋跟仍抬起，连续动作制作时需补右跟下落和回待机。
- 小跳落地两脚有接触影，双膝较起跳阶段弯得更多。起跳图的画面右鞋跟受视角影响，抬跟幅度需在动作里校正。重新对齐鞋底地面与头部尺寸后再插值，避免双格版式和原腾空帧的比例差造成跳变。
- 两组图均保留黑发、小呆毛、胸章和完整鞋袜。动作帧和锚点已实看，连续动画、Live2D 绑定与客户端试播留给后续动作制作。
