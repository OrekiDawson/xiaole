# D2 车尾局部编辑校样

从 [Seedream 候选 02 高清原图](../2026-12-25-d2-r2-seedream/kiddie-ride-d2-r2-candidate-02.png)截取 1024×720 裁片。全幅原点在左上，裁片左上角为 (904, 1024)，右下边界为 (1928, 1744)。裁片范围比允许修改区大，便于对齐车壳曲线和底座边缘。

- [编辑裁片](review/kiddie-ride-d2-rear-target.png)、[局部合成遮罩](review/kiddie-ride-d2-rear-mask.png)与[遮罩预览](review/kiddie-ride-d2-rear-mask-preview.png)由 [prepare-rear.py](prepare-rear.py)生成。遮罩沿用[全幅允许区](../2026-12-25-d2-local-edit/README.md)，将左侧分界放在旧前支承和后叉耳之间。粉色标出允许区域，前铰、角色、车壳外观及底座操作件保留。前铰仍按原候选状态单独审阅。
- 三参考继续使用编辑裁片、正式角色原画和[复合结构图](../2026-12-25-d2-local-edit/d2-edit-geometry-reference.png)。[局部提示词](kiddie-ride-d2-rear-prompt.txt)集中在 Q 双耳、P 端、罩顶开口和远侧舱穿壁。离线预检通过。
- 此处保存裁片套准和遮罩，尚无第二次 KimiArena 回图。[第一次正式回图与试合成](../2026-12-25-d2-gpt-image/README.md)保留为对照。后续应先核对回图里的车壳与底座锚点，再将套准裁片合到原坐标并复验区外像素。
