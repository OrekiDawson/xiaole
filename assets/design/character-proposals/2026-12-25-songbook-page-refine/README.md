# 小鲸童 · 歌本页面音乐标记局部精修

小鲸童站在浅色纸面前，双手捧着打开的歌本，张口唱歌。这一版只动了书页上的音乐标记：在保留脸、发型、蓝白运动服、鲸鱼章、双手、书本外形、书页纸色和浅色纸面背景的前提下，把原先很淡的歌谱痕迹补成清晰而克制的五线谱、音符和简单小节线。

## 本轮做了什么

- 以已通过头部和姿势候选审阅的 [歌本静态候选](../2026-12-25-seedream55-songbook-candidate-01.png) 为底图，裁出歌本与双手附近的 640×440 区域。
- 用现有 KimiArena `gpt-image-2` 对这个裁片做了一次局部编辑，`quality=high`、`size=auto`，回图 1512×1040。
- 回图只把书页内的音乐标记对齐、合成回原全幅；按“页区多边形 + 避开原手部肤色 + 与原图像素确有差异”的遮罩取回书页变化，角色、双手、袖口、胸章、书本边缘、背景和其余像素保持原样。
- 合成后全幅变化只落在书页区域，改动框为 (278, 976)–(784, 1150)；合成审计记录见 `composition-audit.json`。

## 文件

- `xiaojingtong-songbook-page-refine-01-full.png`：精修后的高清全幅（1664×2496）。
- `xiaojingtong-songbook-page-refine-01.png`：KimiArena 原始局部回图（1512×1040）。
- `xiaojingtong-songbook-page-refine-01-prompt.txt`：发图前提示词，按“改动 / 保留”分列；图 1 是局部裁片，图 2 是正式身份基准，图 3 是完整歌本候选。
- `inputs/xiaojingtong-songbook-book-crop.png`：局部裁片。
- `xiaojingtong-songbook-page-refine-01.json`：实际生成记录；另有 `composition-audit.json` 记录合成遮罩与哈希。
- `xiaojingtong-songbook-page-refine-01-aligned-crop.png`、`songbook-page-edit-mask.png`、`compose-songbook-page-refine.py`：对齐裁片、合成遮罩与可复算脚本。
- `review/`：全身、脸部、90dp 等效 1×（60×90）、歌本特写、精修前后对比和遮罩预览。

## 看图与边界

- 全幅歌本音符清晰，书页不再空白；对照 HEAD-ARK55-01，身份、蓝白运动服和鲸鱼章保持，双手托书与自然张口唱歌的姿势没有重画，也没有新增文字、水印或舞台化元素。
- 90dp 缩略时整张图只有 60×90，歌本仍然很小，单枚音符无法逐一辨认；缩略图能读出“小鲸童捧着歌本”，但若要 90dp 下也看清五线谱，需要让歌本占画面更大或另做局部特写，这不是这轮局部小修能解决的。
- 这是一张歌本页面的局部候选，不是用户最终审美确认；未做动画、分层、打包或发布。

## 清晰记录

- 底图 SHA-256：`21442f84c533bbc3d4ae492f07c5a1c4c4a1516198986b23a4ddf81746b7a0b7`
- 局部回图 SHA-256：`46617ccf2e0450ccc34c8a69f9f7431ce0c6d5a6618f0029b9252e207a5b2113`
- 生成记录 SHA-256：`ef68b38caf19ceac60cbf0c3e9762d6445ce10c36fc1021abbe10a4d785d88d4`
- 合成全幅 SHA-256：`594b8841eb1c45cb36d5b4ac7397377a7e5bab260f56a0fb5814cac329ec17bb`
