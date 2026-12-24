  File "<stdin>", line 4
    assert all(ord(c)>=32 or c in ('
                                   ^
SyntaxError: unterminated string literal (detected at line 4)
# D2 摇摇车车底透视校样

本组图用于局部精修和逐项复核。采用 [R2 结构基准](../../kiddie-ride-d2-structure-r2.png) 的 A/O/P/Q 点位、传动解和护罩开口，以及 [rev2 补绘对照](../2026-12-25-d2-r2-seedream/kiddie-ride-d2-mechanism-correction-guide-rev2.png) 的前后极位口径。坐标沿用 R2 源码，X 从车头指向车尾，Y 向横向，Z 向上。A、O、P、Q 的销轴均沿 Y，连杆中心运动位于 X–Z 平面。

- [透视参考图](kiddie-ride-d2-perspective-reference.png)使用近似候选 02 的斜前侧机位。水平偏角 19°、俯角 12° 是示意相机参数，原画像素位置需在局部编辑时另行对齐。
- [六视图审阅校样](kiddie-ride-d2-perspective-review.png)的斜视代表姿态及两个极位使用同一相机、相同尺度。另附车头正视、纵向剖示和隐去上平台的俯视开口。透明面表示观察窗或便于核对的罩体剖示，插画仍按原车风格表达。
- [整周期计算记录](kiddie-ride-d2-perspective-checks.json)来自曲柄转一圈的 3,600 个采样姿态。检查了 P–Q 杆长、O–P 偏心距、A–Q 回转半径、R2 净开口和搭接范围，以及画入壁厚后的相关包络间隙。记录采用示意比例单位，覆盖的是简化几何的指定检查项。

偏心盘、P 销和连杆主体位于罩内。Q 销由活动双叉耳承托，随车身经过固定罩的净开口范围。内裙随车架俯仰，外罩和底座保持固定。R2 的横向电机与减速箱伸至固定罩远侧，本图在远侧壁示意驱动侧舱接口，给原有固定驱动箱留出空间。侧舱外壳细节未建模。绿色上平台只定位原画车身的下方连接面，外形仍以候选 02 为准。

局部编辑目标采用候选 02 高清原图，角色身份继续参考 HEAD-ARK55-01。透视参考用于车底空间关系，原图用于鲸鱼车壳轮廓、配色、角色、服装和玩具。保留编辑区域外的像素时，需将精修得到的局部与原图合成并核对接缝。

同目录两份 Python 源文件配合使用。装有 Pillow 时，运行 python kiddie-ride-d2-perspective.py --font <支持简体中文的字体路径>；字体合集可用 --font-index 指定简体中文字形。两张 PNG 及计算记录会在脚本所在目录生成。
