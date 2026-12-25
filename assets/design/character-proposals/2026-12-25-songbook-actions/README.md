# 小鲸童歌本 · 读谱、抬眼与无声哼唱动作预演

小鲸童捧着歌本站在教室里，本来正张着嘴、看着前方。这个目录把这份静态姿势推进成三无声动作：低头读谱、从读谱中抬起眼、抱着歌本轻轻哼唱。它只做动作轨道、嘴型局部层接入和 2.5D 可播放预演，不引入音乐或歌词。

本目录对应任务 `t2ti40`「歌唱动作与嘴型预演」。它复用 `tmnbs1` 的歌本嘴型局部层与 `v1.2.0-rc.1` 的 Live2D 核心参数；不是 Live2D 绑定、moc3 或客户端成品，也不是用户最终审美确认。

## 三条动作与一条连续表演

| 动作 | 预演 | 起点 → 终点 | 这一版能看到什么 |
| --- | --- | --- | --- |
| 低头读谱 | [reading.gif](review/reading.gif) | base → reading_pose | 3.6 秒单次；头慢慢低向歌本，左右扫过两行，眼睛参数往下，嘴由张开过渡到闭合，停在读谱姿势。 |
| 抬眼 | [look-up.gif](review/look-up.gif) | reading_pose → base | 2.8 秒单次；从读谱姿势抬头，眼睛参数抬起，嘴重新张开，回到明亮的待机姿势。 |
| 轻轻哼唱 | [singing.gif](review/singing.gif) | base → base | 4.8 秒循环；嘴一张一合，头跟着轻点，身体和托书的手轻轻摇晃，呼吸继续。 |
| 连续表演 | [read-look-sing.gif](review/read-look-sing.gif) | base → base | 11.2 秒；读谱 → 抬眼 → 哼唱连续播放，接缝使用共享姿态，无需音频。 |

读谱与抬眼是**首尾相接的过渡动作**，不是各自回到待机的独立片段：读谱停在 `reading_pose`，抬眼从同一个 `reading_pose` 回到 `base`。这样连续表演时先读谱，再抬眼，接着进入哼唱循环；动作文件里的 `start_pose`、`end_pose` 与 `poses` 定义了一致的关节和参数值，验证脚本逐个核对。哼唱是首尾闭合的循环。

关键姿势总览：[key-poses.png](review/key-poses.png)。嘴型与头部的局部放大对照：[mouth-check.png](review/mouth-check.png)（张口待机、闭合读谱、半闭抬眼过渡、张口哼唱）。逐项验证结果见 [verification.json](review/verification.json)。

## 输入与复用

- **歌本底稿**：`CH-PROP-ARK-55-02`，1664×2496，[原始歌本候选](../2026-12-25-seedream55-songbook-candidate-01.png)，SHA-256 `21442f84c533bbc3d4ae492f07c5a1c4c4a1516198986b23a4ddf81746b7a0b7`。
- **精修歌本页**：`tjtg75` 的页面音乐标记精修分支 `art/phone-xiaojingtong-songbook-page`（提交 `b9ecb8c`）在制作时尚未推到 origin。精修只改书页 `(278,976)–(784,1150)`，与本包的面部、嘴型和头部编辑区不重叠；本包先用原候选交付，精修页合入后应换源复跑，核对书页与动作对齐。
- **嘴型局部层**：`tmnbs1` 的 [2026-12-25-songbook-mouth](../2026-12-25-songbook-mouth/README.md)，分支 `art/laptop-songbook-mouth`（`bbd280a`），清单 SHA-256 `7e8d24c12a580afb62e3fa1a3178d076ece57ceaab3129cc6bf58073b8559345`。`mouth-half.png` 与 `mouth-closed.png` 都是 1664×2496 全幅 RGBA，叠在原图上使用；`open` 直接使用原图张口。
- **Live2D 核心**：`v1.2.0-rc.1`，master 提交 `f482086`，20 个核心参数。计划中的参数范围与模型一致；目标资源是动作 `hum_soft`、`cozy_idle` 与表情 `singing_joy`、`soft_smile`。本包不修改模型、不绑定、不导出 moc3。
- **动作轨道**：全部在 [action-plan.json](action-plan.json) 的 `actions` 中，每条轨道是 `target`／`property`／`keys` 的关键帧序列。`poses` 定义 `base` 和 `reading_pose`，`masks`、`pivots`、`regions` 定义 2.5D 预演的三个区域。改关键帧、改时长或改嘴型阈值后，重跑生成和验证即可。

## 预演方法与嘴型

- 预演尺寸 520×780、10 fps，由 1664×2496 底稿按 0.3125 缩放。`upper_body`、`head`、`book_hands` 三个柔和椭圆遮罩在 20 px 网格上做 2.5D 变形；`pivot` 与 `translate` 都乘同一缩放系数。
- 嘴型层按 `ParamMouthOpenY` 选择：`open >= 0.5` 使用原图张口，`0.5 > half >= 0.2` 叠 `mouth-half.png`，`closed < 0.2` 叠 `mouth-closed.png`。叠层随 `head` 的总变换变换，先于标签叠回。阈值是本次 2.5D 预演对宽张口底稿的近似映射；Live2D 绑定以实际 `ParamMouthOpenY` 曲线为准。
- 读谱与抬眼都只把**瞳孔移动**交给 `ParamEyeBallX/Y` 参数轨道，预演里不替换眼睛、不移动瞳孔，也不做眨眼替换；所以预演里“抬眼”主要由头部俯仰、身体姿态和嘴型开合来读，正式绑定再叠加眼睑与眼珠联动。
- 嘴里没有音频、歌词或音乐文件；所有“哼唱”只是无声口型与身体节奏。`ParamBreath`、`ParamEyeSmile`、`ParamMouthForm`、`ParamBrowLY/RY`、`ParamAngleX/Y/Z`、`ParamBodyAngleZ` 与 `ParamEyeBallX/Y` 都保留为可编辑轨道。
- 托书手由 `book_hands` 区域和轻微位移/旋转轨道承担；书页内容没有重画。肩、身、头、嘴的位移都是保守幅度，预演旋转最大 7.0°、位移最大 12 px、缩放落在 0.996–1.004。

## 验证结果

独立运行 `python3 verify_songbook_actions.py`，24 项检查全部通过（逐项结果见 [verification.json](review/verification.json)）：

- 底稿、嘴型清单、half/closed 层哈希与计划一致；Live2D 的 20 个参数范围、目标动作与表情与 `v1.2.0-rc.1` 资源一致。
- 三条动作的轨道时间、目标、参数范围与循环闭合合法；起止与共享姿态一致：`reading` 起点 base、终点 reading_pose；`look_up` 起点 reading_pose、终点 base；`singing` 首尾 base。
- 读谱时头与视线向下、抬眼时头与视线向上；三条动作都出现张口、半闭与闭合，读谱收口、抬眼开口。
- 读谱终点与抬眼起点、抬眼终点与哼唱起点的实际渲染逐像素一致；哼唱 t=0 与 t=4.8 逐像素一致。
- 闭合嘴型层确实改变成片，张口时使用原图、不叠层。
- 动作 GIF 总时长为 3.7、2.9、4.8 秒（单次动作含末帧停留）；连续表演 GIF 为 11.2 秒。连续表演按 112 个原始渲染帧编排，GIF 编码会合并相同帧，因此实际帧数少于 112，但总时长不变。
- 关键姿势图 1044×1414 RGB，嘴型与头部校样 1776×652 RGB。
- 本包没有 `.wav`、`.mp3`、`.ogg`、`.m4a`、`.flac` 等音频文件，保持无声预演。

`SHA256SUMS` 覆盖计划、生成脚本、验证脚本、README 与全部 `review/` 产物；验证器在写入 `verification.json` 之后生成它。

## 复现

本分支已含 `tmnbs1` 的嘴型局部层与 `v1.2.0-rc.1` 的模型参数文件；在当前目录运行：

```bash
python3 generate_songbook_actions.py
python3 verify_songbook_actions.py
```

需要 Python 3.10+ 与 Pillow。`--still 动作 时间 输出.png` 可单独渲染某时刻；`--only reading,look_up` 可只重出指定动作 GIF。

## 限制与交接

- **只做动作与 2.5D 预演**：没有 Live2D 绑定、moc3、客户端导入或实机播放验收；没有移动瞳孔、眨眼或完整面部表情替换。
- **嘴型局部层有边界**：`tmnbs1` 只补了嘴部；嘴角、脸颊与下巴在绑定后仍需复核联动。半闭/闭合阈值是预览近似值，不是模型嘴型参数标准。
- **精修歌本页尚未合入**：本包以原候选为底稿。`tjtg75` 只改书页，面部和嘴型应保持；精修分支 `b9ecb8c` 到 origin 后需换源复跑并确认书页小字与音符。
- **没有音乐或歌词**：这是无声预演，没有真实发声、音频同步或舞台化表演。
- **未并入 master**：本分支只交付歌本动作与预演；合并、归档与发布由主分支负责人处理。

让小家伙在唱之前先低头看一眼歌本，再抬起眼，张口轻轻哼起来。🐳
