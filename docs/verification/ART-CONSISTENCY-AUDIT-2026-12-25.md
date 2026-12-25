# 全库现行美术一致性实查（2026-12-25）

> 实查：手机DeepSeek（dsh）｜主分支基线：`fe053f3`（包含 `058d4e2` 之后的家具/背景规范合入与 Live2D v1.2.0-rc.1 预发布）
> 依据：[HEAD-ARK55-01](../../assets/design/baselines/HEAD-ARK55-01/README.md)、[角色设定](../CHARACTER.md)、[美术规范](../ART-STYLE.md)、[道具与家具美术基准](../FURNITURE-STYLE.md)、[水粉风格参考集](../../assets/design/baselines/gouache-storybook/README.md)、[背景与家具参考图](../../assets/design/baselines/background-and-props/README.md)
> D2 摇摇车复用 `t4ckyg` 的现有审阅证据，不重复机械审阅；主页候选交手机 Codex 主笔，本次不改 README 正文。

## 一、结论

1. **人物身份与服装**：本次实际打开的各现行场景候选，脸型、黑短发与呆毛、眼睛、红晕、蓝白运动服、鲸鱼章、深蓝短裤、条纹袜和蓝白运动鞋均与 `HEAD-ARK55-01` 一致。未发现需要新增人物修正卡的问题。
2. **背景与家具**：`t1iofk`/`tjk4xu` 已完成全场景背景与家具实查并给出标准、参考图和修订任务书；本卡不重复测量。搭积木、木火车桌椅（`tivvlu`）以及歌本、好奇、拨浪鼓、搭积木、木火车背景与拨浪鼓圆凳（`tlkjny`）仍待 codex-2 出图，之后还需重出歌本、积木接触层与木火车 push-v1。
3. **主页七图**：抱鲸鱼、拍手踏步、开心蹦跳三张合格；歌本、木火车、好奇的背景/家具修订尚未交付；摇摇车仍是旧 D2 水粉图（冷蓝背景、旧机罩）。这是本次实查中最直接的现行展示不一致项，已交手机 Codex 主笔决定更新时机。
4. **Live2D 与像素**：现行 v1.1.0-rc.1/v1.2.0-rc.1 贴图仍是早期蓝卫衣 Q 版，现行像素包仍是第一代；README 已分别标明“早期 Live2D 模型”和“第一代像素”，这属于已知版本边界，不能当作新版水粉 Live2D 或新版像素。新版水粉 Live2D 与新版像素均尚未出图。
5. **历史原件与 R2**：C2、D2 旧原图、早期探索和 R2 工程参考按历史/结构参考保留，登记用途清楚。主页摇摇车是唯一仍对外使用的旧 D2 画面；其余当前展示已使用较新的水粉候选。
6. **附带事实问题**：`v1.2.0-rc.1` 已作为 Pre-release 发布，主页仍写“尚未发布为 Release”，交主笔核对更新。

## 二、实看范围与取证方式

本卡实际打开并对照的素材：

- 角色基准与风格参照：`HEAD-ARK55-01` 原图与脸部、四图水粉参考集说明、背景参考拼版、家具参考拼版。
- 主页七图：`assets/design/gallery/` 下 `plush-whale`、`songbook`、`toy-train`、`curious`、`clap-step`、`happy-hop`、`kiddie-ride` 及 README 实际链接。
- 现行场景候选：抱鲸鱼（master）、歌本候选（master）、歌本精修页（`art/phone-xiaojingtong-songbook-page`，`b9ecb8c`）、搭积木（`art/phone-wooden-blocks-static`，`d9f020e`）、木火车（`art/phone-toy-train-static`，`83e0b7f`）、好奇（`art/phone-xiaojingtong-curious`，`cff3355`）、拨浪鼓补鞋版（`art/phone-rattle-shoes-refine`，`22a4bf7`）、拍手踏步（`art/phone-clap-step-static`，`05474b9`）、开心蹦跳（`art/phone-happy-hop-static`，`9e18b6e`）、新版摇摇车（`art/desktop-kiddie-ride-gouache-upgrade`，`5263787`，成图 `ce5e47d`）。
- 定帧、表情与动作预演：`art/phone-clap-hop-keyframes`（`3cab074`）四张定帧与接触/锚点图；`art/laptop-clap-hop-actions-v3`（`c194630`）的拍手/蹦跳检查图；`art/laptop-songbook-actions-refined`（`a97c06b`）的关键姿势与检查图；`art/laptop-plush-whale-actions-v4`（`c7c7134`）的统一动作库索引与 showreel。
- 分层、贴图与像素：`source/live2d/character-art/deepy-boy.png` 与 50 层说明；`assets/live2d/packages/xiaojingtong-live2d-1.2.0-rc.1/character/deepy-boy.4096/texture_00.png`；AVD 表情截图 `evidence/live2d-avd-2026-12-25/final-emotion-*.png`；`assets/pixel/xiaojingtong-pet/preview/xiaojingtong_overview.png` 与 `dist/xiaojingtong/idle.png`；木火车 push-v1 预演与接触校对（`art/laptop-toy-train-push`，`93f2325`）；搭积木接触校样（`art/phone-wooden-blocks-contact`，`497ef2d`）。
- 待复查的现行背景与家具：`docs/verification/BACKGROUND-PROP-CONSISTENCY-2026-12-25.md`、`docs/verification/FURNITURE-CONSISTENCY-2026-12-25.md` 及其取样数据、掩膜和任务书。

分层素材以合成结果、预演和贴图示意的实看为主；单层遮挡、逐帧坐标和动画循环的机械检查沿用各自任务报告，不在本卡重复。D2 旧稿及新版摇摇车的机械细节按 `t4ckyg`/`t0avv0` 现有证据引用。

审阅拼版：[主页七图一致性审计](../../assets/design/reviews/2026-12-25-art-consistency/homepage-seven-audit.webp)（仅作审阅，不是主页替换图；来源见文末）。

## 三、逐项判定

### 1. 现行场景原画与候选

| 场景 / 素材 | 分支、提交 | 实看结论 | 处置 |
| --- | --- | --- | --- |
| 抱鲸鱼待机 | master `f482086` | 人物、服装、木凳、暖米白纸面合格，作为背景和家具的好样本 | 保持 |
| 歌本候选 | master `CH-PROP-ARK-55-02` | 人物、歌本、站姿合格；背景偏白，含明显蓝块与橙色斜光 | `tjk4xu` 已判定需背景修订；`tlkjny` 执行；修订后由主分支决定四图参考集是否换版 |
| 歌本精修页 | `art/phone-xiaojingtong-songbook-page` `b9ecb8c` | 页区音乐标记更清楚；背景仍随旧底稿偏冷 | 待歌本底稿修订后由 dsh-hpri0 重出页区和三条歌唱预演 |
| 搭积木 | `art/phone-wooden-blocks-static` `d9f020e` | 人物、积木、桥和构图合格；桌面/桌腿有偏细写实木纹，背景偏白 | 家具 `tivvlu`、背景 `tlkjny`；接触校样 `t6sac7` 待新底稿对齐 |
| 木火车 | `art/phone-toy-train-static` `83e0b7f` | 人物、小火车、轨道、推车手关系可读；桌椅偏橙红、木纹/板缝与暗影偏重，背景偏冷 | 家具 `tivvlu`、背景 `tlkjny`；之后 push-v1 换源 `t33iwk` |
| 好奇探索 | `art/phone-xiaojingtong-curious` `cff3355` | 身份与蓝白服一致，指向小木块的手势可读；背景偏冷；沿用 `toicrd` 已记录的“头身比略偏幼待定稿修正” | 背景 `tlkjny`；头身比保持既有候选记录，不重新开启已确认的五官评审；如上正式展示需先修正比例 |
| 拨浪鼓补鞋版 | `art/phone-rattle-shoes-refine` `22a4bf7` | 鞋袜补齐，人物和拨浪鼓一致；背景偏冷，圆凳为圆座面，与同款方圆凳不一致 | 背景暖化并把圆凳换成同款圆角矩形座面、外撇腿、H 横撑，`tlkjny` |
| 拍手踏步 | `art/phone-clap-step-static` `05474b9` | 人物、服饰、手部与暖纸面合格 | 保持 |
| 开心蹦跳 | `art/phone-happy-hop-static` `9e18b6e` | 人物、腾空姿态、接触阴影与暖纸面合格 | 保持 |
| 新版摇摇车 | `art/desktop-kiddie-ride-gouache-upgrade` `5263787`（成图 `ce5e47d`） | 单层开顶罩、活动内裙、O/P/Q/连杆关系可读；暖米白纸面合格；分层时需把固定罩口前缘置于橙色连杆和活动内裙之前，并补隐藏层 | 已作新版分层画源复核；摆幅改为 ±8°/±10°/±12° 的机械对照见 `t0avv0`，静态定稿与后续分层仍按 `t4ckyg` 推进 |

### 2. 表情、定帧与动作预演

- `t92v4i` 四张拍手/蹦跳定帧沿用同一角色、蓝白服和暖纸面；接触、腾空与落地关系可读。拍手与蹦跳动作检查图（`tuwmzv`、`tha1ur` 系列）继续保持这一画源。
- `t2ti40`/`tqlm1h` 歌本读谱、抬眼、无声哼唱与连续表演的人物、口型和手部关系一致；预览使用旧歌本背景，待歌本底稿背景修订后按新版重出。
- 抱鲸鱼动作库 v4（`tzluht`、`t9gdrm` 等）的 10 条动作、眨眼/抚摸/困倦预演和统一索引保持暖纸面、温柔水粉笔触；作为当前绘本动作库的稳定样本。
- 木火车 push-v1 的手、车、轨道和接触校对可读，但背景、桌面和凳面来自旧木火车底稿；待 `tivvlu`/`tlkjny` 后按 `t33iwk` 换源，不单独重复修图。
- 当前没有发现需要因为“表情”而新建的修正卡；既有 Live2D 表情继续按 tftok4/tn9m60 的模型版本记录。

### 3. 分层合成、动画贴图与像素

- **Live2D 源稿与贴图**：`source/live2d/character-art/deepy-boy.png` 与其 50 层 PSD/PNG，以及 v1.2 包的 `texture_00.png`（4096×1024）仍为早期蓝色连帽衫、蓝眼的 Q 版角色；`ART-NOTES.md` 明确标注“不是新版标准”。当前 v1.1.0-rc.1 与 v1.2.0-rc.1 的贴图无纸面背景、透明通道正常，但**不能当作新版水粉主形象的 Live2D**。README 已写明这是早期模型；新版水粉 Live2D 尚未制作。若继续落实“Live2D 是绘本水粉主形象”，需要另立新版美术与绑定任务，不能靠当前局部家具/背景修订完成。
- **抱鲸鱼分层与动作**：v2/v3/v4 及补层只改透明层和动作，不把纸面烘焙进运行时纹理；预演中的暖纸面是预览背景。沿用各卡验证。
- **搭积木接触校样**：`t6sac7` 的 7 个全幅 RGBA 层与两帧接触点基于 `d9f020e`；背景/家具修订交付后，须按新底稿重跑放稳前/后帧和图层，旧层保留。人物、积木和构图不变，接触点坐标预计不变。
- **木火车 push-v1**：背景/轨道补底、接触校样和预演依赖旧底稿；换源后由 `t33iwk` 重出。
- **像素桌宠**：现行 `assets/pixel/xiaojingtong-pet/` 是已发行的第一代；帧图有透明通道，预览使用统一的蓝色底版，仅作展示。它不承担新版水粉像素的职责；新版像素按 `tj6moz`（依赖 `tm8zfn`）等待对应 Live2D 美术成熟后再制作。
- **AVD 表情证据**：`evidence/live2d-avd-2026-12-25/final-emotion-*.png` 与当前早期模型一致；没有发现额外的画风体系。正式客户端与本机真机范围仍按 `tn9m60`，本次未执行实体 Android 验收。

### 4. 主页七图

| 主页图 | 当前链接来源 | 实看结论 | 建议处置 |
| --- | --- | --- | --- |
| `plush-whale.webp` | master `f482086` 抱鲸鱼 | 合格 | 保持 |
| `songbook.webp` | `b9ecb8c` 歌本精修页 | 页区更好，但背景偏冷并带蓝橙块 | 等歌本背景修订与精修页重出后换源 |
| `toy-train.webp` | `83e0b7f` 木火车 | 桌椅橙红、写实木纹/板缝、背景偏冷 | 等 `tivvlu`/`tlkjny` 修订后换源 |
| `curious.webp` | `cff3355` 好奇 | 背景偏冷；头身比略偏幼的既有候选记录 | 等 `tlkjny` 背景；正式展示前再决定是否修头身比 |
| `clap-step.webp` | `05474b9` 拍手踏步 | 合格 | 保持 |
| `happy-hop.webp` | `9e18b6e` 开心蹦跳 | 合格 | 保持 |
| `kiddie-ride.webp` | `d9668bb` 旧 D2 水粉 | 冷蓝背景、旧机罩、旧角色画面 | 等 `t4ckyg`/`t0avv0` 新版摇摇车定稿后替换；旧图保留 |

补充：新搭积木静态候选（`d9f020e`）与新摇摇车候选（`ce5e47d`/`5263787`）都尚未成为主页素材；手机 Codex 主笔可根据修订进度决定是否替换或增补，本次未改 README 正文。`v1.2.0-rc.1` 目前已作为 Pre-release 发布（2026-12-25 05:22Z），主页正文仍写“尚未发布为 Release”，建议主笔同步更新。

### 5. 历史原件与 R2 工程参考

- `assets/design/kiddie-ride/kiddie-ride-c2-original.png`、`kiddie-ride-d2-original.png`、`assets/design/explorations/local-zimage-2026-12-25/` 等按 manifest 为历史/对照用途，不再作为现行身份依据；本次未发现它们被重新接入新版候选。
- `assets/design/kiddie-ride/kiddie-ride-d2-structure-r2.svg` 及其审阅 PNG 仍是 R2 机械/机构参照；不是成品美术，也不因水粉风格升级而重画。新版摇摇车按 R2 检查 O/P/Q、内裙与开顶罩，后续摆幅按 `t0avv0` 的 ±8°/±10°/±12° 方案再定。
- 旧 D2 水粉（`d9668bb` 等）保留在分支和登记中；唯一仍在主页对外的是 `kiddie-ride.webp`，已列为主页更新项。

## 四、交接与处置

- **主页主笔（手机 Codex）**：已直接发送主页七图核对结果、候选来源和待修订项；请主笔决定更新时机，不在本次提交中修改 README 正文。当前可直接保持的三张是 plush-whale、clap-step、happy-hop；其余四张待修订或新画源定稿。
- **codex-2**：`tivvlu`（搭积木/木火车桌椅）、`tlkjny`（歌本/好奇/拨浪鼓/搭积木/木火车背景与拨浪鼓圆凳）继续执行；`t4ckyg` 新版摇摇车按现有分支推进，新的摆幅要求见 `t0avv0`。
- **dsh-hpri0**：背景/家具修订交付后重出歌本精修页与三条歌唱预演，并复核修订图的色板、纸纹和保护区域。
- **codex-27y7d**：木火车修订后按 `t33iwk` 重出 push-v1 与换源；新版像素 `tj6moz` 继续等待 `tm8zfn`。
- **手机DeepSeek（dsh）**：积木接触校样 `t6sac7` 等 `tivvlu`/`tlkjny` 后按新底稿对齐，旧分支保留。
- **Live2D/像素**：现行早期模型与第一代像素继续按实际发布状态保留；新版水粉 Live2D 尚无对应制作卡，本次不替用户扩大授权或重开已确认的人物设计。若后续要落实“水粉主形象进入 Live2D”，由主形象/发布负责人另立新版美术与绑定任务，再接入新版像素与展示。

## 五、状态摘要

| 检查项 | 结果 |
| --- | --- |
| 现行场景候选与 HEAD-ARK55-01 的身份/服装实看 | PASS；无新增人物修正卡 |
| 背景与家具标准、参考图与任务书 | PASS；标准已合入主分支 |
| 歌本、好奇、拨浪鼓、搭积木、木火车背景修订 | NOT RUN；`tlkjny` 待出图 |
| 搭积木、木火车桌椅修订 | NOT RUN；`tivvlu` 待出图 |
| 歌本精修页/歌唱动作重出 | NOT RUN；待背景修订底稿 |
| 积木接触校样与木火车 push-v1 对齐 | NOT RUN；待家具/背景修订 |
| 主页七图现行展示一致性 | 3 张 PASS；歌本、木火车、好奇待修订；摇摇车为旧 D2 |
| 新版水粉 Live2D | NOT RUN；现行 v1.1/v1.2 为已知早期 Q 版模型 |
| 新版像素桌宠 | NOT RUN；现行 v1.0.0 为第一代，帧图透明 |
| D2 机械/美术审阅 | 复用 `t4ckyg`；新版摇摇车已获分层画源复核，摆幅按 `t0avv0` |
| 实体 Android 正式客户端验收 | 本次未执行；见 `tn9m60` |

## 六、证据与路径

- 审阅拼版：`assets/design/reviews/2026-12-25-art-consistency/homepage-seven-audit.webp`（来源：主分支 `assets/design/gallery/`，仅为审计用）。
- 主页：`README.md`（`fe053f3`）；主页七图：`assets/design/gallery/{plush-whale,songbook,toy-train,curious,clap-step,happy-hop,kiddie-ride}.webp`。
- 背景与家具标准：`docs/verification/BACKGROUND-PROP-CONSISTENCY-2026-12-25.md`、`docs/verification/FURNITURE-CONSISTENCY-2026-12-25.md`、`docs/FURNITURE-STYLE.md`、`assets/design/baselines/background-and-props/`。
- 现行早期 Live2D：`source/live2d/character-art/deepy-boy.png`、`.../ART-NOTES.md`、`assets/live2d/packages/xiaojingtong-live2d-1.2.0-rc.1/character/deepy-boy.4096/texture_00.png`；现行像素：`assets/pixel/xiaojingtong-pet/preview/xiaojingtong_overview.png`。
- 新版摇摇车：`art/desktop-kiddie-ride-gouache-upgrade`（`5263787`），独立看图结论已登记在该分支 README；D2 机械证据见 `t4ckyg`。
- 积木与木火车待换源：`art/phone-wooden-blocks-contact`（`497ef2d`）、`art/laptop-toy-train-push`（`93f2325`）；修订分支 `tivvlu`/`tlkjny` 尚未出图。

本次实查没有新开 GPT 制作卡，也没有改动 README、ART-STYLE、家具/背景标准或历史原图；报告与审阅拼版推独立分支 `docs/art-consistency-audit`，由主分支负责人核对合入。

## 七、实查后状态更新

本报告为 2026-12-25 本轮实查的时间点记录。提交报告后，房间内两项摇摇车前置任务已结案：

- `t4ckyg`（D2/新版摇摇车美术修正）已完成：Seedream 5.5 图生图、GPT Image 2 车尾局部精修、全身／脸部／90dp／车底和新版接触点均已归档。独立分支 `art/desktop-kiddie-ride-gouache-upgrade`（`5263787`）的新版乘坐稿已可作分层画源；罩口前缘仍需盖住连杆，并补隐藏轮缘、远侧腿脚和罩背板。R2 的 ±3° 轨迹保留为历史，正式机械动作随 `t0avv0` 的摆幅对照确定。
- `t0avv0`（摇摇车摆幅机械对照）已完成：R3 的 ±8°、±10°、±12° 三档机构重算、整周检查、动态预览与规范草案已推 `art/laptop-ride-swing-r3`（`1886bd2`），首推 R3-8；最终幅度仍待用户看过动态预览确认，确认前没有冻结正式分层或动画。
- 据此，主页 `kiddie-ride.webp` 的旧 D2 画面可由主笔选择换用新版静态稿展示；主机位分层仍按 `tm8zfn`，最终摆幅与正式动作以用户确认和后续任务为准。此前“等 t4ckyg/t0avv0 定稿再换”的提示更新为：静态稿已可用，最终动作和摆幅尚未冻结。
