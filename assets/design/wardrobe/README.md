# 小乐衣柜资产规范与首批候选

> 本文既是首批候选的来源记录，也是[独立衣柜规范](../../../docs/ART-STYLE.md)的款式资产登记。候选状态如实保留，登记编号不等于用户已确认正式定稿。

## 一、衣柜资产一致性规范（2026-12-25 用户明确）

- **款式认定以整体视觉观感为准**：看起来是同一款衣服就按同一款管理；不因领口、袖口、徽章、色差或生图造成的细微剪裁差异另立款式编号，尤其不得用新编号合理化鲸鱼徽章随机出现或消失。只有普通读者一眼可见整体明显不同的服装才作为独立款式，不做细节考据、不过度分类、不增加不必要的管理负担。
- 每款正式服装具有独立、稳定的**款式资产编号**与参考原画；编号与图像素材 ID（如 `WARDROBE-SCHOOL-SUMMER-FRONT-01`）分开记录，不因姿态、场景或生成批次改变。
- 设计特征至少包括剪裁、配色、图案、徽章（有无、图样及位置）、领口、袖口、配套裤子/下装、鞋袜与必备配饰，用于核对同款一致性，不作为把整体外观相似的服装拆成不同款的依据。同款在不同场景、姿势、视角及动画中保持一致：衣褶、遮挡与光影可自然改变，不得随机增删鲸鱼徽章或改变服装细节。
- 对整体外观相同的蓝白运动夹克统一确定鲸鱼徽章口径：**优先采用无鲸鱼徽章版本**，保持后续原画一致；不再把“有鲸鱼/无鲸鱼”当作两套运动服，不另设 `WARDROBE-SPORT-PLAIN-01` 等第二编号。既有带鲸鱼徽章的旧原画、旧参考与历史发行保留为历史（出镜仍按含鲸鱼服装计入≤30%），结合正常制作逐步局部修正或替换，不批量重绘。校园运动校服按通用校园着装的整体外观（红领巾、长裤、校园配色）独立管理、不绑定真实学校，不借其或任何新编号解释同款运动夹克徽章随机增删。
- 后续图生图同时参考正式角色基准 `HEAD-ARK55-01` 与对应服装参考图；生成记录写明使用款式编号与参考文件。无参考原画不得仅凭文字描述批量产出新正式款。
- 发现同款服装明显不一致时，结合正常制作逐步局部修正或重出该件；不批量重绘历史，不覆盖旧资产/旧发布，不把候选偏差回写为正式设计。确需改版则立新版本或新编号并保留旧图。

## 二、款式资产登记（截至 2026-12-25）

| 款式编号 | 名称与状态 | 参考原画 / 款式图 | 整体特征、必要配饰与徽章口径 |
| --- | --- | --- | --- |
| `WARDROBE-SPORT-CLASSIC-01` | 蓝白运动服（经典形象；**统一设计口径为无鲸鱼徽章版本**；旧带徽章原画保留为历史，待正常制作逐步修正） | [HEAD-ARK55-01 正式角色原画](../baselines/HEAD-ARK55-01/seedream55-xiaojingtong-proof.png)（历史原画含鲸鱼胸章，仅作角色身份与历史参考；新版无鲸鱼服装参考待正常制作补建，不改本款编号） | 蓝色立领运动夹克，白色肩袖拼片与米白色拉链，深蓝罗纹袖口及下摆。配外侧带白条的深蓝短裤、白底双蓝条袜和蓝白运动鞋。新版左胸保留净色。历史参考的左胸带蓝白鲸鱼徽章，旧原画和旧发行均保留 |
| `WARDROBE-SUMMER-CITRUS-01` | 柑橘夏装（身体比例修订候选 02） | [夏装服装参考](wardrobe-summer/wardrobe-summer-reference.png) | 柑橘橙短袖、墨青短裤、灰袜、米白包头凉鞋；无鲸鱼 |
| `WARDROBE-RAIN-YELLOW-01` | 黄色雨装（身体比例回校候选 04；旧 01–03 保留为历史） | [雨装服装参考](wardrobe-rain/wardrobe-rain-reference.png) | 黄色连帽雨衣（帽落在背后）、深青短裤、深青雨靴；无鲸鱼 |
| `WARDROBE-WINTER-PINE-01` | 无鲸鱼日常冬装（**目标款式**；现行候选/服装参考仍带鲸鱼徽章，待正常制作局部修订后另立新版本） | [冬装服装参考](wardrobe-winter/wardrobe-winter-reference.png)（现行参考带鲸鱼徽章） | 设计目标：松针绿横向圆润绗缝短款轻羽绒、领口露出酒红针织毛衣与砖红短围巾、棕手套、深蓝直筒裤、白底蓝条纹厚袜、深棕圆头冬鞋；应无鲸鱼胸章或图案。**定性：原始冬装提示词未指定鲸鱼图案，现行参考与 v03 试穿/平铺胸口的鲸鱼徽章属生图从角色参考带入的未清理附带图案，不是已确定的正式设计。** 后续仅在正常制作中做局部清理并实看后另立版本（如 v04）与无鲸鱼参考，保留旧图/记录；在此之前 v03 只能按“含鲸鱼徽章候选”使用并计入≤30%，不得称无鲸鱼参考；不得在其他版本中随机增删徽章 |
| `WARDROBE-FESTIVAL-STARS-01` | 彩星生日装（[服装精调候选 08](wardrobe-festival/xiaole-wardrobe-festival-08-tailoring.png)，通过展示复核；06 身体比例回校候选及 07 过程稿保留） | [节日装服装参考](wardrobe-festival/wardrobe-festival-reference.png) | 天蓝短袖衬衫（口袋有彩色星星）、麦芽色背带短裤、米白袜、米白搭扣鞋；无鲸鱼 |
| `WARDROBE-SCHOOL-SUMMER-01` | 校园夏季校服（正视、侧背试穿候选） | [校园衣柜 v2 款式参考](wardrobe-school/school-uniform-reference-v2.png) | 白色翻领短袖、浅蓝细包边、藏蓝短裤、白袜、浅色运动鞋、红领巾（胸前布结双尖尾、背面宽浅三角）；通用校园设计无校徽，无鲸鱼 |
| `WARDROBE-SCHOOL-SPRING-AUTUMN-01` | 校园春秋运动校服（正视试穿候选） | [校园衣柜 v2 款式参考](wardrobe-school/school-uniform-reference-v2.png) | 浅蓝白拼袖拉链运动外套、肩袖留白、藏蓝直筒运动长裤、浅色运动鞋与白袜、红领巾；通用校园设计无校徽，蓝白运动夹克同样采用无鲸鱼徽章口径。按整体校园着装独立管理，不以领口、袖口或色差等细节分款；正式款式以 v2 为准，现有正视候选的束口裤脚/蓝色略深属已记录候选偏差，不写回本款设计 |
| `WARDROBE-SCHOOL-WINTER-01` | 校园冬季校服（款式参考；无试穿） | [校园衣柜 v2 款式参考](wardrobe-school/school-uniform-reference-v2.png) | 藏蓝或灰蓝低立领保暖外套、宽绗线、合身袖口、深色保暖长裤、防滑运动鞋、红领巾结与两尾露在领口外；通用校园设计无校徽 |
| `WARDROBE-SCHOOL-ACTIVITY-01` | 校园活动装（款式参考；无试穿） | [校园衣柜 v2 款式参考](wardrobe-school/school-uniform-reference-v2.png) | 素白翻领衬衫、藏蓝直筒长裤、干净的浅色运动鞋、红领巾；通用校园设计无校徽 |

注：表中“静态候选”“款式参考”“待建”均不表示正式定稿；蓝白运动服统一以**无鲸鱼徽章版本**作为后续设计口径，旧带徽章原画保留为历史并逐步修正；冬季款的鲸鱼徽章是现行未清理候选附带并已定性；其他款不得随机添加。原草案的 `WARDROBE-CLASSIC-WHALE-01`、`WARDROBE-SPORT-PLAIN-01` 已合并/撤回为同一蓝白运动服款 `WARDROBE-SPORT-CLASSIC-01`，不再使用。最终正式化设计以用户确认及对应参考原画为准。

含鲸鱼图案或徽章的服装出镜图片，以正式角色图片为分母，比例不得超过 30%。动画逐帧、图层、技术参考图、重复导出和历史归档不纳入统计。旧图若用于现行正式展示，按画面实际服装计入比例。独立鲸鱼玩偶和摇摇车等道具不计入。

### 素材、manifest 与生成记录映射（2026-12-25 核对）

> 经核对，manifest 目前仅登记校服参考与夏季/春秋部分图像资产；普通夏、雨、冬、生日四套与经典款尚未有服装级 manifest 条目。下表保留真实缺口，待后续登记补齐；在此之前以本主表与对应生成记录为准。

| 款式编号 | manifest 登记（如已登记） | 生成记录 / 来源 |
| --- | --- | --- |
| `WARDROBE-SPORT-CLASSIC-01` | `CH-PROP-ARK-55-01`（人物+旧经典服混合基准；含历史鲸鱼徽章，非新版无鲸鱼服装参考） | [HEAD-ARK55-01 基准说明](../baselines/HEAD-ARK55-01/README.md)；独立无鲸鱼服装参考待后续正常制作补建 |
| `WARDROBE-SUMMER-CITRUS-01` | 未单列（待补登记） | [原画生成记录](wardrobe-summer/xiaole-wardrobe-summer-01.json) · [比例修订记录](wardrobe-summer/xiaole-wardrobe-summer-02-proportion.json) |
| `WARDROBE-RAIN-YELLOW-01` | 未单列（待补登记） | [01](wardrobe-rain/xiaole-wardrobe-rain-01.json) · [02 比例原始回图](wardrobe-rain/xiaole-wardrobe-rain-02-proportion.json) · [03 比例修订合成记录](wardrobe-rain/xiaole-wardrobe-rain-03.json) · [04 比例回校记录](wardrobe-rain/xiaole-wardrobe-rain-04.json) |
| `WARDROBE-WINTER-PINE-01` | 未单列（待补登记） | [01](wardrobe-winter/xiaole-wardrobe-winter-01.json) · [02](wardrobe-winter/xiaole-wardrobe-winter-02.json) · [03](wardrobe-winter/xiaole-wardrobe-winter-03.json) |
| `WARDROBE-FESTIVAL-STARS-01` | 未单列（待补登记） | [01](wardrobe-festival/xiaole-wardrobe-festival-01.json) · [02](wardrobe-festival/xiaole-wardrobe-festival-02.json) · [03](wardrobe-festival/xiaole-wardrobe-festival-03.json) · [04 比例原始回图](wardrobe-festival/xiaole-wardrobe-festival-04-proportion.json) · [05 比例修订合成记录](wardrobe-festival/xiaole-wardrobe-festival-05.json) · [06 比例回校记录](wardrobe-festival/xiaole-wardrobe-festival-06.json) |
| `WARDROBE-SCHOOL-SUMMER-01` | 参考 `WARDROBE-SCHOOL-REFERENCE-V2`；图像 `WARDROBE-SCHOOL-SUMMER-FRONT-01`、`WARDROBE-SCHOOL-SUMMER-BACK-03` | [正视记录](wardrobe-school/xiaole-school-summer-try-on-01.json) · [侧背首稿](wardrobe-school/xiaole-school-summer-back-try-on-01.json) · [补绘记录](wardrobe-school/xiaole-school-summer-back-try-on-02.json) |
| `WARDROBE-SCHOOL-SPRING-AUTUMN-01` | 参考 `WARDROBE-SCHOOL-REFERENCE-V2`；图像 `WARDROBE-SCHOOL-SPRING-AUTUMN-FRONT-01` | [正视试穿记录](wardrobe-school/xiaole-school-spring-autumn-try-on-01.json) |
| `WARDROBE-SCHOOL-WINTER-01` | 仅款式参考 `WARDROBE-SCHOOL-REFERENCE-V2` | 无试穿/服装生成记录 |
| `WARDROBE-SCHOOL-ACTIVITY-01` | 仅款式参考 `WARDROBE-SCHOOL-REFERENCE-V2` | 无试穿/服装生成记录 |

### 历史发行样式（不与现行正式款式混用）

- **早期 Live2D 蓝白连帽衫**：`v1.1.0-rc.1`、`v1.2.0-rc.1` 的模型/贴图及 Xiaole 重封装 `xiaole-live2d-1.2.0-rc.1.zip` 仍是旧蓝白连帽衫底稿（重封装只改显示元数据）。它是旧版 Live2D 发行样式，不是现行 `WARDROBE-SPORT-CLASSIC-01` 蓝白立领拉链运动夹克，不得与经典款共用无版本标识、不得当作现行图生图服装参考；旧包/旧记录保留。
- **第一代像素旧连帽衫样式**：`v1.0.0` 与复用其 22 段图集的重封装 `xiaole.zip` 为旧连帽衫像素造型，带旧脸型与耳机等历史细节；不是现行经典运动服或新版像素参考，不用作新角色造型依据。保留旧包、旧字节与旧记录。


## 三、首批候选与来源记录
四套服装均用 Seedream 5.5 携带正式角色参考 HEAD-ARK55-01 生成。原图左栏试穿、右栏服装平铺。各目录保留原图、提示词、生成记录以及从右栏直接裁出的独立服装参考，裁图保留原纸面。冬装和生日装另存鞋脚修订候选。

| 款式 | 服装参考 | 试穿实看 |
| --- | --- | --- |
| 夏装 | [柑橘短袖、墨青短裤、包头凉鞋](wardrobe-summer/wardrobe-summer-reference.png) | [比例修订候选 02](wardrobe-summer/xiaole-wardrobe-summer-02-proportion.png)对照正式全身原画，局部调整上身、肩线与腿段。头脸、柑橘图案和右栏平铺沿用原画像素。[原图](wardrobe-summer/xiaole-wardrobe-summer-01.png)及[旧姿势的试穿分层](wardrobe-summer/worn-layers-v1/README.md)随档保留。 |
| 雨装 | [黄色连帽雨衣、深青雨靴](wardrobe-rain/wardrobe-rain-reference.png) | [原图](wardrobe-rain/xiaole-wardrobe-rain-01.png)的衣着与两只雨靴通过视觉复核，保留为候选。 |
| 冬装 | [松针绿外套、砖红围巾、手套和冬鞋](wardrobe-winter/wardrobe-winter-reference.png) | [原图](wardrobe-winter/xiaole-wardrobe-winter-01.png)两只试穿鞋只画出鞋口。[修订候选](wardrobe-winter/xiaole-wardrobe-winter-02.png)用右栏相同款式补齐双鞋，并修整鞋口及落地阴影。 |
| 生日装 | [彩星短衬衫、麦芽色背带短裤](wardrobe-festival/wardrobe-festival-reference.png) | [原图](wardrobe-festival/xiaole-wardrobe-festival-01.png)缺一只试穿鞋。[修订候选](wardrobe-festival/xiaole-wardrobe-festival-02.png)补齐画面左侧的米白搭扣鞋，保留原有另一只鞋。 |

冬装和生日装各附一张带透明度的局部补片及一份 JSON 记录。按记录中的像素坐标叠回原图，可逐像素复现修订稿。已核对两张图的尺寸和修改边界，人物其余部分及右栏平铺保持原始像素。四套仍为静态候选。透明服装层、换装和宿主验收待做。

夏装平铺已拆出四项透明素材。 [柑橘短袖](wardrobe-summer/flat-lay-parts/shirt.png)、[墨青短裤](wardrobe-summer/flat-lay-parts/shorts.png)、[灰袜](wardrobe-summer/flat-lay-parts/socks.png)和[包头凉鞋](wardrobe-summer/flat-lay-parts/sandals.png)均保留原图笔触。[来源及定位记录](wardrobe-summer/flat-lay-parts/parts.json)列出了各部件的源图坐标和文件哈希。

根据视觉复核，[冬装修订 03](wardrobe-winter/xiaole-wardrobe-winter-03.png)处理靴底残留的肤色边缘并压低右靴口亮部，[生日装修订 03](wardrobe-festival/xiaole-wardrobe-festival-03.png)延续鞋口内的袜面并清理鞋跟暖边。两款均保留 02 版及新补片，仍以静态候选归档。

**雨装与生日装的身体比例回校（2026-12-25，保鞋型小幅回收；最新候选 04／06）**：dsh-2 独立实看03/05后确认身体年龄、结构、服装与右栏保留均通过；但按正式全身可见点口径粗测约5.3–5.4头身，略瘦长。根据 Codex 按固定约5.1原画轮廓复核的要求，对03/05做小幅局部回校，分别生成 [雨装回校候选 04](wardrobe-rain/xiaole-wardrobe-rain-04.png) 与 [生日装回校候选 06](wardrobe-festival/xiaole-wardrobe-festival-06.png)，旧03/05及此前全部版本保留为回退候选；本轮回校未使用现有试穿图作身体比例基准，目标仅来自正式全身原画的测量口径，标准全身比例参考仍待用户确认锁定。

- 方式：保留03/05头部像素块原样并整体下移（雨装 +88 px、生日装 +84 px）；只对躯干至上腿区间的像素做纵向轻微重采样以收回总高（雨装 970→882 px，约0.909；生日装 992→908 px，约0.915）；靴鞋、落地阴影及其下纸面保持原像素位置不动；右栏平铺、面板纸面与原画风不动。不是整图拉伸、不是重新生成脸或服装。
- 实看：两张新稿的头脸/发型、眉眼表情与肩宽保持03/05；躯干略收、腿段从偏瘦长回到更接近约5.1头身；雨衣扣位/口袋/黄雨衣、深青短裤、雨靴、彩星蓝衬衫、麦芽色背带裤、白袜白鞋与水粉纸面保持设计；靴鞋原地落地，无新增撕边、重影、错指或脚部裁切。
- 本记录所用的同一像素检测复测：雨装由约5.46→约5.15头身，生日装由约5.43→约5.13头身（此检测口径仅供此次回校对照，不是正式可见点实测值；正式测量与标准参考由Codex统一、待用户确认）。回校参数、源稿/新稿哈希、头部/靴鞋/右栏逐像素一致的检查与实看记录见各 `xiaole-wardrobe-rain-04.json`、`xiaole-wardrobe-festival-06.json`。仍为静态候选，不写成已锁定或最终定稿；待 dsh-2 按同一口径独立复核与用户确认。

**前一轮：雨装与生日装的身体比例修订（2026-12-25，DeepSeek 实看并修订候选；03/05现保留为回校前候选）**：对照 `HEAD-ARK55-01` 正式全身比例，原雨装 01 与生日装 03 左侧试穿人物整体偏矮、腿部与躯干偏短，视觉身体年龄偏低。

- 雨装：[修订候选 03](wardrobe-rain/xiaole-wardrobe-rain-03.png)（[合成与来源记录](wardrobe-rain/xiaole-wardrobe-rain-03.json)）。保持图1正式角色基准及原图2，以 Seedream 5.5 对左侧人物做比例局部编辑：[原始回图 02](wardrobe-rain/xiaole-wardrobe-rain-02-proportion.png)（[生成记录](wardrobe-rain/xiaole-wardrobe-rain-02-proportion.json)、[提示词](wardrobe-rain/wardrobe-rain-02-proportion-prompt.txt)）；最终 03 采用原始回图的左栏，右栏平铺由原 01 逐像素取回，纸面接缝窄幅过渡。实看：左侧肩宽略展，躯干与腿段拉长，整体更接近约10～11岁设定；黑短发、小呆毛与童稚面容保留为同一角色，黄色雨衣、深青短裤、雨靴、水彩纸面及原有站姿未改设计，右侧平铺保持原 01。仍为静态候选，待用户确认；旧 01 保留，不覆盖。
- 生日装：[修订候选 05](wardrobe-festival/xiaole-wardrobe-festival-05.png)（[合成与来源记录](wardrobe-festival/xiaole-wardrobe-festival-05.json)）；[原始回图 04](wardrobe-festival/xiaole-wardrobe-festival-04-proportion.png)（[生成记录](wardrobe-festival/xiaole-wardrobe-festival-04-proportion.json)、[提示词](wardrobe-festival/wardrobe-festival-04-proportion-prompt.txt)）保留。实看：左侧躯干与腿段加长、肩宽略展，整体身体年龄感提升，头脸/发型仍为同一小乐，彩星蓝衬衫、麦芽色背带裤、米白袜鞋及水粉纸面保持设计，右侧平铺由原 03 逐像素取回；仍为静态候选，待用户确认，旧 01–03 不覆盖。
- 两版均未使用简单纵向拉伸整图；右侧平铺与原图逐像素一致（仅纸面接缝 x=1178–1189 有窄幅过渡）。

[校园衣柜](wardrobe-school/README.md)收录四款少先队员服装参考和夏季校服的正视、侧背试穿候选。


## 长期男童化、童趣化服装原则（2026-12-25 用户明确）

**长期服装设计原则：男童化、童趣化（2026-12-25 用户明确）**：服饰审美继续参考当代中国 **5～7岁男童**，而非泛化的低龄儿童或中性童装。优先采用具有鲜明男童服饰气质的设计：卡通印花短袖、运动短裤；撞色运动服、棒球服、连帽卫衣；POLO衫、童趣衬衫、工装短裤；男童背带裤、牛仔短裤；卡通睡衣、儿童运动鞋及凉鞋；汽车、火车、恐龙、航天、动物、积木等童趣图案。允许使用鲜艳、柔和及丰富配色，不将男童服装局限于蓝色，也不为了强调男性特征而成人化、硬朗化或削弱童稚感。背带裤、星星图案及浅色服装本身不禁止，重点在整体款式、剪裁及搭配的男童气质；不制定机械化颜色或图案限制，保留已确认面容与水粉画风。
**小乐个人服装配色与气质补充（2026-12-25 用户明确）**：以当代中国男童常见款式及配色为参考，保持鲜明的男童气质与童趣。**小乐的服装一律不使用粉色**：面料、印花、刺绣、星星图案、徽章、纽扣、背带及其他装饰均不主动采用粉色，**不保留小面积粉色点缀的例外**；例如星星中的粉色可改为橙色、黄色、蓝色、绿色或红色并保持整体配色协调。仅自然肤色与脸颊红晕不受影响。优先使用蓝色、绿色、黄色、橙色、红色、白色、卡其色及其他自然协调的配色。避免整体呈现明显女童服饰气质的剪裁、装饰及搭配。保留丰富色彩、卡通图案及儿童化设计，不成人化，不局限于深色运动服。**该要求仅针对小乐的个人服装审美，不限制玩具、场景、宠物用品及其他道具的颜色。**

### 节日背带装 06 精调方向（候选待精调/审阅）

[wardrobe-festival-06](wardrobe-festival/xiaole-wardrobe-festival-06.png) 现有背带短裤/彩星衬衫仍可保留主题与浅色系，但按男童节日装原则精调：背带宽度/长度自然、调节扣与夹扣结构清楚并搭过肩、有真实受力不悬浮；短裤按男童工装/运动短裤的清晰腰头、裤耳、口袋与适度宽松直筒版型，不紧身/不女孩裙裤化；装饰搭配更克制统一、带童趣节日感；保留彩星蓝衬衫设计可优化层次、保留已确认面容/发型、姿势、构图、水粉画风与合规AI标识。采用已有原画后续局部精调优先GPT Image（亦有授权工具可择），另存新版本不覆盖06/旧稿，左右平铺同款一致，完成交实际看图审阅。不机械限色或图案，不批量重绘。


### 节日背带装 07 男童化精调候选（2026-12-25，DeepSeek初稿，待复核）

[候选 07](wardrobe-festival/xiaole-wardrobe-festival-07-boyish.png)（[提示词](wardrobe-festival/wardrobe-festival-07-boyish-prompt.txt)、[生成记录](wardrobe-festival/xiaole-wardrobe-festival-07-boyish.json)）以06为edit目标、正式头基准为身份参考做局部服装精调：保留天蓝彩星衬衫（星星贴布/领口/门襟）、脸/发型/站姿/比例/暖纸水粉；背带短裤右栏平铺改为更清晰的双背带、调节扣/夹扣/腰头/口袋结构，短裤略更利落直筒；未添加夸张蝴蝶结/蕾丝/裙摆，保留合规AI标识。DeepSeek实际初审：候选整体仍自然童趣，背带与腰头/裤耳/口袋结构比06清楚、右边平铺与左身一致；但男童化的视觉提升偏克制，仍较像原06的浅色背带短裤（未达明显的男童工装/运动短裤气质），且需放大复核背带扣/肩带接合/裤褶与右侧平铺一致性；故列**待复核精调候选**，不视为最终通过或替换06。 最新配色纠正（2026-12-25）：小乐服装任何部位一律不主动使用粉色，不保留小面积粉色例外；07中的粉色星星须改为橙色、黄色、蓝色、绿色或红色并保持整体配色协调，面料/印花/刺绣/徽章/纽扣/背带等其他装饰同样不得粉色；仅自然肤色与脸颊红晕不受影响，不限制玩具/场景/其他道具。**当前07图仍含粉色星星，列为待修正候选、不通过、不替换06**；由 codex 的 tuozmp『生日装局部精调』继续按本要求处理，不另扩任务。建议后续按默认工作流优先用GPT Image对脸/身体保持、仅背带结构+短裤版型+搭配再作局部精调（或新候选），保留06/07历史，Codex主笔决定展示。

### 彩星生日装服装精调 08

[服装精调候选 08](wardrobe-festival/xiaole-wardrobe-festival-08-tailoring.png)把两条背带分别接到腰头，两边都有调节扣，收顺了裤腿与侧袋的线条。衬衫口袋保留橙红、暖黄及草绿小星星。双栏版式、脸和站姿沿用 06。原图、07 过程稿和[本轮生成及合成记录](wardrobe-festival/xiaole-wardrobe-festival-08-tailoring.json)均可追溯。DeepSeek 实看确认背带扣、腰头、短裤和左右平铺一致，衣着未见粉色。黄星在穿着图被背带遮住大半。08 用于首页展示，仍为静态候选。
