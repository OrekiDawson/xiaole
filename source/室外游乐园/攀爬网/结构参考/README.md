# 小乐儿童乐园 · 攀爬网取景与接触参考

选用低位倾斜攀爬网。软包立柱、后支架、织带网与缓冲垫分别可辨。设备示意高 184 厘米、宽约 140 厘米，网格间距 28 厘米，以 140 厘米角色比例制作。现行取景与场景分类见[室外游乐园](../../../../docs/室外游乐园.md#攀爬网)。本组参考原由提交 `d49a552` 制作，旧提示词保留当时的室内取景。

- [独立透明设施图](whale-park-climbing-frame-prop.png)可作为图生图的 prop 参考。[攀爬中的单帧构图](whale-park-climbing-frame-pose.png)可作 pose 参考。两张均为结构示意。
- [四姿势校样](whale-park-climbing-frame-contact.png)依次为准备、踏上首格、交替上攀和下到软垫。较高一帧仍保持脚在低位网格，头部与手均在框内。接触点和厘米坐标见 [锚点 JSON](whale-park-climbing-frame-anchors.json)。
- [主图提示词](whale-park-climbing-frame-prompt.txt)供 Seedream 5.5 使用。第一张身份输入由脚本固定为 HEAD-ARK55-01，结构图与接触姿势图只控制道具和构图。只保留一位孩子，避免猫进入攀爬及落地范围。

运行 `python3 rebuild_climbing_reference.py --out /tmp/whale-park-climbing-check` 可复算图件和坐标。脚本核对抓握点位于网格、踏点在网格或软垫以及四肢长度。原画、关键姿势成图、连续动作、绑定及客户端显示均需在同一机位素材到位后核对。
