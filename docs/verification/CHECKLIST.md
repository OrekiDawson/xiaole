# 验收清单

## 1. 已完成（听雨，Oreki-Desktop）

- [x] 原创像素角色定稿：深藏青短发/呆毛、圆脸蓝眼、蓝白连帽衫、胸前原创浅蓝鲸鱼圆章、深蓝白边运动短裤、白袜、蓝白运动鞋；统一色板/比例。
- [x] 22 段动画、226 显示帧、214 唯一格、27,960 ms：11 个官方 `PetStateName` 状态 + `roam`（空闲游走别名/配置项，不计入 11 态）+ `idlePool`(2) + `bonus`(2) + 4 个互动反应 + `working`/`juggling` 分级动画。
- [x] `pack.json` schema 1：`idle/thinking/working/juggling/error/attention/notification/sweeping/carrying/sleeping/waking/roam`、`tiers`、`reactions`（纯字符串）、`idlePool`、`bonus`、`timings`、`roam`、`sleep`、`hitBoxes`、`anchor`、`contentBox`、`canvas`、`scale`。
- [x] 生成 ZIP：`assets/pixel/xiaojingtong-pet/dist/xiaojingtong.zip`（85,105 字节，根级 23 条目，无目录/加密）。
- [x] 官方门禁：`pet_pack_check.py dist\xiaojingtong --compat-reactions` → `PASS: the pack passes the import checks (old-app reactions)`（输出存 `dist/official_check.txt`）。
- [x] 回放校验：`verify_pack.py` 只读 ZIP 还原 226 帧与源渲染逐像素一致（输出存 `dist/verify_report.txt`）。
- [x] 逐帧预览人工查看：`preview/anim_*.png`、`preview/xiaojingtong_overview.png`、`preview/xiaojingtong_demo.gif`。
- [x] 设计源稿 7 SVG + `ASSET-NOTES.md` 从完整 base64 还原并入 `archive/full-state-vectors/`；确认仅设计源稿、不是可导入 Live2D。
- [x] 中文文档：根 README、`CHARACTER.md`、`STATE-MAP.md`、`ASSET-MANIFEST.md`、`VERIFICATION.md`、像素子 README；许可与哈希清单；`docs/reference/COMPATIBILITY.json`。
- [x] 私有仓库 `OrekiDawson/deepy-boy` 推送（中文提交说明）、`v1.0.0` Release 附 `xiaojingtong.zip`。
- [x] 确认未公开仓库、未上传 API Key/SSH 密码/私人会话/凭据/用户数据，未修改 DSH Go 上游源码或默认宠物/Agent 配置。

## 2. 待完成：DSH Go App 内实机验收（需要有界面的验收人）

听雨的桌面自动化访问审批超时；重试获同意后能截图但不能前台点击（`FOREGROUND_DENIED`）。用户已指示该项转交扶摇（codex-2）操作。以下**尚未执行**，不得勾选为已完成（完成后请把实测日期/版本/截图或观察结果补进 `VERIFICATION.md`）：

- [ ] 在 DSH Go 2.3.x 打开 **设置 → 宠物**，确认选择器最后一格是「导入」。
- [ ] 选择 `xiaojingtong.zip` 导入成功，无校验错误；选择器出现 **小鲸童 Deepy Boy**。
- [ ] 选择它作为宠物，待机显示正常：眨眼/轻摇，待机小剧场（左顾右盼、徽章吐泡泡）出现；尺寸正常不裁切、不偏色、清晰。
- [ ] 检查三档大小（小/标准/大）与深浅主题；「安静模式」只动不冒泡；可选「不显示」。
- [ ] 发一句话观察 `thinking`（托腮）→ `working`（1 对话 typing；2 对话 music；3+ 对话 building）；子代理 1 个 → music、2+ 个 → conducting（平板指挥+小机器人）。
- [ ] 一轮完成 → `happy` 欢呼（并有 20% 机会彩蛋 smile-hearts / thumbs-up）；一轮失败 → `error` 挠头问号。
- [ ] 触发待确认/待回答 → `notification` 持续到处理完；压缩上下文 → `compacting` 扫地。
- [ ] 空闲 60 秒 → `sleeping` Zzz；点一下 → `waking` 伸懒腰；空闲游走 → `roam` 蹦跳。
- [ ] 点身体左/右 → `poke-left`/`poke-right`；1.1 秒内连点 3 次 → `tickle`；拖动 → `drag`。
- [ ] 切回「鲸娘」/「Deepy 小鲸鱼」/「小粉鱼」仍正常，默认宠物未被覆盖；长按导入宠物可删除重来。
- [ ] 记录 DSH Go 版本、结果、任何报错；若导入失败，保存 App 给出的 detail 代码反馈到房间。
- [ ] （可选）若具备 Android 设备：App 外悬浮窗 / 投稿前「看一眼打好的包」检查。

> `carrying` 为官方预留状态，当前 App 不会触发，不需要也无法用现有事件实测。

## 3. 明确未交付

- [ ] 完整伙伴 Live2D 可导入 ZIP（需要 `.model3.json` + `.moc3` + 贴图/物理/运行时；本机无 Cubism 制作条件）。`archive/full-state-vectors/` 只保留 7 张原创 SVG 设计源稿，**不可导入**、细节以像素定稿为准。
