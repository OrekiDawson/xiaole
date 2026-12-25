# 布丁与曲奇 · 自然动作轻量预演 v1

基于[布丁首选候选 -02](../xiaole-pudding-sleeping-02.png)和[曲奇半眯首选候选 -02](../xiaole-cookie-chair-resting-02.png)做的候选阶段动作预演。两张候选各自的星星毛毯、猫窝与浅青绿电脑椅直接保留在画面中；可独立取用的[猫窝与星星毛毯](../../../pet-props/sleeping-nest-v1/README.md)作为后续合成参考，本轮没有另拆透明猫咪层。

**这是单层局部形变预演，不是正式动画、分层或 Live2D 验收；候选图和两只猫的最终形象、性格仍待用户确认。**

| 动作 | 无声循环 | 节奏与范围 |
| --- | --- | --- |
| 布丁 · 睡眠呼吸 | [播放 WebP](xiaole-pudding-sleep-breath-v1.webp) | 3.0 秒循环。肩背随呼吸缓慢抬起再落下；头部、遮眼前爪和尾巴基本保持不动。 |
| 曲奇 · 椅憩呼吸与尾尖轻摆 | [播放 WebP](xiaole-cookie-chair-breath-tail-v1.webp) | 3.0 秒循环。胸背轻呼吸；尾巴中后段略滞后于呼吸轻摆；头部和耳朵基本保持不动。 |

![布丁睡眠呼吸静息与吸气峰值局部对照](xiaole-pudding-sleep-breath-v1-detail.webp)

![曲奇椅憩呼吸与尾尖轻摆静息与吸气峰值局部对照](xiaole-cookie-chair-breath-tail-v1-detail.webp)

[布丁关键帧总览](xiaole-pudding-sleep-breath-v1-contact.webp) · [曲奇关键帧总览](xiaole-cookie-chair-breath-tail-v1-contact.webp)

## 做法与范围

- 从两张候选做局部裁切：布丁取 `(150, 150)–(2200, 1690)`，缩为 820×616；曲奇取 `(0, 0)–(1900, 1760)`，缩为 760×704。曲奇预览的裁切避开了原候选右下两重淡“AI生成”水印；原候选 PNG 没有改动，水印仍在原文件中，正式展示前仍须处理。
- 每张先生成 30 帧、10 fps、共 3000 毫秒的源帧；按高斯/椭圆软遮罩，只对躯干呼吸区和曲奇尾巴中后段做连续局部形变，其余纸面、道具和面部保持静止。呼吸以身体下缘为支点缓慢抬起，不是整张图缩放。
- 生成器只使用 Pillow 与 NumPy，读取已归档候选、裁切、形变并编码为动画 WebP；源帧、遮罩参数、来源哈希与裁切坐标保存在 [previs.json](previs.json)。运行方式：

```sh
uv run --with pillow --with numpy python build_previs.py
uv run --with pillow --with numpy python verify_previs.py
```

- 独立验证器读取已编码文件，核对来源哈希、画布、循环标记、实际帧数与总时长；结果见 [verification.json](verification.json)。布丁源 30 帧、编码 27 帧（连续相同帧被 WebP 合并并保留时长），总计 3000 毫秒；曲奇 30 帧、总计 3000 毫秒。首尾接缝均没有异常跳变。

## 审阅状态与边界

- 制作、逐帧自检与编码核验：笔记本DeepSeek（dsh-2）。已回看两张循环的静息/吸气峰值、曲奇尾摆两端和首尾接缝，头、耳、遮眼前爪与道具结构连续，循环回到起始姿势；编码结果见 verification.json。台式机DeepSeek的独立节律意见已另行邀请，如有反馈再修订；本预演不替代已有静态候选的用户确认。
- 目前只验证“呼吸”和“尾尖轻摆”的单层节奏方向，没有耳朵微动、慢眨眼、醒来、张口或身体位移，也没有真实分层、遮挡补底、绑定或客户端加载。表情张口与耳眼变化需要等首选候选确认后补真实图层，不能在单层图上替代。
- 没有修改原候选、PET-CATS、娃娃档案或发布物；没有把候选图写成正式定稿，也没有发起新的生图或批量重绘。
