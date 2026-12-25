# 小乐衣柜资产规范与首批候选



> 本文既是首批候选的来源记录，也是[独立衣柜规范](../../../docs/ART-STYLE.md)的款式资产登记。候选状态如实保留，登记编号不等于用户已确认正式定稿。

## 一、衣柜资产一致性规范（2026-12-25 用户明确）

- 每套正式服装具有独立、稳定的**款式资产编号**与参考原画；编号与图像素材 ID（如 `WARDROBE-SCHOOL-SUMMER-FRONT-01`）分开记录，不因姿态、场景或生成批次改变。
- 设计特征至少包括剪裁、配色、图案、徽章（有无、图样及位置）、领口、袖口、配套裤子/下装、鞋袜与必备配饰。同款在不同场景、姿势、视角及动画中保持一致：衣褶、遮挡与光影可自然改变，不得随机增删鲸鱼徽章或改变服装细节。
- **经典鲸鱼运动服、无鲸鱼图案运动服与校园运动校服是三个独立款式**，分别编号、分别有参考原画；相似轮廓不等于同一款。无鲸鱼运动服须独立建参考，不得用经典款去徽章/换色替代；校园校服不混用经典款徽章或编号。
- 后续图生图同时参考正式角色基准 `HEAD-ARK55-01` 与对应服装参考图；生成记录写明使用款式编号与参考文件。无参考原画不得仅凭文字描述批量产出新正式款。
- 发现同款服装明显不一致时，结合正常制作逐步局部修正或重出该件；不批量重绘历史，不覆盖旧资产/旧发布，不把候选偏差回写为正式设计。确需改版则立新版本或新编号并保留旧图。

## 二、款式资产登记（截至 2026-12-25）

| 款式编号 | 名称与状态 | 参考原画 / 款式图 | 固定设计特征（当前登记） |
| --- | --- | --- | --- |
| `WARDROBE-CLASSIC-WHALE-01` | 经典鲸鱼运动服（现行经典造型；过渡期沿用现行鲸鱼徽章） | [HEAD-ARK55-01 正式角色原画参考](../baselines/HEAD-ARK55-01/seedream55-xiaojingtong-proof.png)（经典款独立平铺参考可后续补充，不改此编号与历史） | 蓝色身片、白色肩袖、白色立领拉链、左胸白色鲸鱼徽章、深蓝白边短裤、白蓝条纹袜、蓝白运动鞋；含鲸鱼徽章服装，出镜计入≤30% |
| `WARDROBE-SPORT-PLAIN-01` | 无鲸鱼图案运动服（预留；待建独立款式，尚无正式参考原画） | —（待独立服装参考原画） | 全款不得含鲸鱼胸章或鲸鱼图案；正式立款前须在独立参考原画中至少定义并固定一处明显可见的设计区别（拼色、领口、袖口、图案或配件等），再确定剪裁、配色与裤装；不得只是删除经典款徽章或换色，不得与校园款混同 |
| `WARDROBE-SUMMER-CITRUS-01` | 柑橘夏装（静态候选） | [夏装服装参考](wardrobe-summer/wardrobe-summer-reference.png) | 柑橘橙短袖、墨青短裤、灰袜、米白包头凉鞋；无鲸鱼 |
| `WARDROBE-RAIN-YELLOW-01` | 黄色雨装（静态候选） | [雨装服装参考](wardrobe-rain/wardrobe-rain-reference.png) | 黄色连帽雨衣（帽落在背后）、深青短裤、深青雨靴；无鲸鱼 |
| `WARDROBE-WINTER-PINE-01` | 无鲸鱼日常冬装（**目标款式**；现行候选/服装参考仍带鲸鱼徽章，待正常制作局部修订后另立新版本） | [冬装服装参考](wardrobe-winter/wardrobe-winter-reference.png)（现行参考带鲸鱼徽章） | 设计目标：松针绿横向圆润绗缝短款轻羽绒、领口露出酒红针织毛衣与砖红短围巾、棕手套、深蓝直筒裤、白底蓝条纹厚袜、深棕圆头冬鞋；应无鲸鱼胸章或图案。**定性：原始冬装提示词未指定鲸鱼图案，现行参考与 v03 试穿/平铺胸口的鲸鱼徽章属生图从角色参考带入的未清理附带图案，不是已确定的正式设计。** 后续仅在正常制作中做局部清理并实看后另立版本（如 v04）与无鲸鱼参考，保留旧图/记录；在此之前 v03 只能按“含鲸鱼徽章候选”使用并计入≤30%，不得称无鲸鱼参考；不得在其他版本中随机增删徽章 |
| `WARDROBE-FESTIVAL-STARS-01` | 彩星生日装（修订 03，静态候选） | [节日装服装参考](wardrobe-festival/wardrobe-festival-reference.png) | 天蓝短袖衬衫（口袋有彩色星星）、麦芽色背带短裤、米白袜、米白搭扣鞋；无鲸鱼 |
| `WARDROBE-SCHOOL-SUMMER-01` | 校园夏季校服（正视、侧背试穿候选） | [校园衣柜 v2 款式参考](wardrobe-school/school-uniform-reference-v2.png) | 白色翻领短袖、浅蓝细包边、藏蓝短裤、白袜、浅色运动鞋、红领巾（胸前布结双尖尾、背面宽浅三角）；通用校园设计无校徽，无鲸鱼 |
| `WARDROBE-SCHOOL-SPRING-AUTUMN-01` | 校园春秋运动校服（正视试穿候选） | [校园衣柜 v2 款式参考](wardrobe-school/school-uniform-reference-v2.png) | 浅蓝白拼袖拉链运动外套、肩袖留白、藏蓝直筒运动长裤、浅色运动鞋与白袜、红领巾；通用校园设计无校徽，无鲸鱼。与经典鲸鱼运动服区别：本款戴红领巾、无鲸鱼胸章、浅蓝白拼袖外套与长裤（候选为束脚）；正式款式以 v2 为准，现有正视候选的束口裤脚/蓝色略深属已记录候选偏差，不写回本款设计 |
| `WARDROBE-SCHOOL-WINTER-01` | 校园冬季校服（款式参考；无试穿） | [校园衣柜 v2 款式参考](wardrobe-school/school-uniform-reference-v2.png) | 藏蓝或灰蓝低立领保暖外套、宽绗线、合身袖口、深色保暖长裤、防滑运动鞋、红领巾结与两尾露在领口外；通用校园设计无校徽 |
| `WARDROBE-SCHOOL-ACTIVITY-01` | 校园活动装（款式参考；无试穿） | [校园衣柜 v2 款式参考](wardrobe-school/school-uniform-reference-v2.png) | 素白翻领衬衫、藏蓝直筒长裤、干净的浅色运动鞋、红领巾；通用校园设计无校徽 |

注：表中“静态候选”“款式参考”“待建”均不表示正式定稿；经典鲸鱼运动服的鲸鱼徽章是固定设计特征，冬季款的鲸鱼徽章是现行未清理候选附带并已定性，其他款不得随机添加。最终正式化的设计以用户确认及对应参考原画为准。

### 素材、manifest 与生成记录映射（2026-12-25 核对）

> 经核对，manifest 目前仅登记校服参考与夏季/春秋部分图像资产；普通夏、雨、冬、生日四套与经典款尚未有服装级 manifest 条目。下表保留真实缺口，待后续登记补齐；在此之前以本主表与对应生成记录为准。

| 款式编号 | manifest 登记（如已登记） | 生成记录 / 来源 |
| --- | --- | --- |
| `WARDROBE-CLASSIC-WHALE-01` | `CH-PROP-ARK-55-01`（人物+经典服混合基准；非独立服装参考板） | [HEAD-ARK55-01 基准说明](../baselines/HEAD-ARK55-01/README.md)；后续可补独立平铺参考，不改编号 |
| `WARDROBE-SPORT-PLAIN-01` | —（待服装级登记） | —（待独立参考原画） |
| `WARDROBE-SUMMER-CITRUS-01` | 未单列（待补登记） | [xiaole-wardrobe-summer-01.json](wardrobe-summer/xiaole-wardrobe-summer-01.json) |
| `WARDROBE-RAIN-YELLOW-01` | 未单列（待补登记） | [xiaole-wardrobe-rain-01.json](wardrobe-rain/xiaole-wardrobe-rain-01.json) |
| `WARDROBE-WINTER-PINE-01` | 未单列（待补登记） | [01](wardrobe-winter/xiaole-wardrobe-winter-01.json) · [02](wardrobe-winter/xiaole-wardrobe-winter-02.json) · [03](wardrobe-winter/xiaole-wardrobe-winter-03.json) |
| `WARDROBE-FESTIVAL-STARS-01` | 未单列（待补登记） | [01](wardrobe-festival/xiaole-wardrobe-festival-01.json) · [02](wardrobe-festival/xiaole-wardrobe-festival-02.json) · [03](wardrobe-festival/xiaole-wardrobe-festival-03.json) |
| `WARDROBE-SCHOOL-SUMMER-01` | 参考 `WARDROBE-SCHOOL-REFERENCE-V2`；图像 `WARDROBE-SCHOOL-SUMMER-FRONT-01`、`WARDROBE-SCHOOL-SUMMER-BACK-03` | [正视记录](wardrobe-school/xiaole-school-summer-try-on-01.json) · [侧背首稿](wardrobe-school/xiaole-school-summer-back-try-on-01.json) · [补绘记录](wardrobe-school/xiaole-school-summer-back-try-on-02.json) |
| `WARDROBE-SCHOOL-SPRING-AUTUMN-01` | 参考 `WARDROBE-SCHOOL-REFERENCE-V2`；图像 `WARDROBE-SCHOOL-SPRING-AUTUMN-FRONT-01` | [正视试穿记录](wardrobe-school/xiaole-school-spring-autumn-try-on-01.json) |
| `WARDROBE-SCHOOL-WINTER-01` | 仅款式参考 `WARDROBE-SCHOOL-REFERENCE-V2` | 无试穿/服装生成记录 |
| `WARDROBE-SCHOOL-ACTIVITY-01` | 仅款式参考 `WARDROBE-SCHOOL-REFERENCE-V2` | 无试穿/服装生成记录 |

### 历史发行样式（不与现行正式款式混用）

- **早期 Live2D 蓝白连帽衫**：`v1.1.0-rc.1`、`v1.2.0-rc.1` 的模型/贴图及 Xiaole 重封装 `xiaole-live2d-1.2.0-rc.1.zip` 仍是旧蓝白连帽衫底稿（重封装只改显示元数据）。它是旧版 Live2D 发行样式，不是现行 `WARDROBE-CLASSIC-WHALE-01` 蓝白立领拉链运动夹克，不得与经典款共用无版本标识、不得当作现行图生图服装参考；旧包/旧记录保留。
- **第一代像素旧连帽衫样式**：`v1.0.0` 与复用其 22 段图集的重封装 `xiaole.zip` 为旧连帽衫像素造型，带旧脸型与耳机等历史细节；不是现行经典运动服或新版像素参考，不用作新角色造型依据。保留旧包、旧字节与旧记录。


## 三、首批候选与来源记录
四套服装均用 Seedream 5.5 携带正式角色参考 HEAD-ARK55-01 生成。原图左栏试穿、右栏服装平铺。各目录保留原图、提示词、生成记录以及从右栏直接裁出的独立服装参考，裁图保留原纸面。冬装和生日装另存鞋脚修订候选。

| 款式 | 服装参考 | 试穿实看 |
| --- | --- | --- |
| 夏装 | [柑橘短袖、墨青短裤、包头凉鞋](wardrobe-summer/wardrobe-summer-reference.png) | [原图](wardrobe-summer/xiaole-wardrobe-summer-01.png)的衣着与两只鞋袜通过视觉复核，保留为候选。 |
| 雨装 | [黄色连帽雨衣、深青雨靴](wardrobe-rain/wardrobe-rain-reference.png) | [原图](wardrobe-rain/xiaole-wardrobe-rain-01.png)的衣着与两只雨靴通过视觉复核，保留为候选。 |
| 冬装 | [松针绿外套、砖红围巾、手套和冬鞋](wardrobe-winter/wardrobe-winter-reference.png) | [原图](wardrobe-winter/xiaole-wardrobe-winter-01.png)两只试穿鞋只画出鞋口。[修订候选](wardrobe-winter/xiaole-wardrobe-winter-02.png)用右栏相同款式补齐双鞋，并修整鞋口及落地阴影。 |
| 生日装 | [彩星短衬衫、麦芽色背带短裤](wardrobe-festival/wardrobe-festival-reference.png) | [原图](wardrobe-festival/xiaole-wardrobe-festival-01.png)缺一只试穿鞋。[修订候选](wardrobe-festival/xiaole-wardrobe-festival-02.png)补齐画面左侧的米白搭扣鞋，保留原有另一只鞋。 |

冬装和生日装各附一张带透明度的局部补片及一份 JSON 记录。按记录中的像素坐标叠回原图，可逐像素复现修订稿。已核对两张图的尺寸和修改边界，人物其余部分及右栏平铺保持原始像素。四套仍为静态候选。透明服装层、换装和宿主验收待做。

夏装平铺已拆出四项透明素材。 [柑橘短袖](wardrobe-summer/flat-lay-parts/shirt.png)、[墨青短裤](wardrobe-summer/flat-lay-parts/shorts.png)、[灰袜](wardrobe-summer/flat-lay-parts/socks.png)和[包头凉鞋](wardrobe-summer/flat-lay-parts/sandals.png)均保留原图笔触。[来源及定位记录](wardrobe-summer/flat-lay-parts/parts.json)列出了各部件的源图坐标和文件哈希。

根据视觉复核，[冬装修订 03](wardrobe-winter/xiaole-wardrobe-winter-03.png)处理靴底残留的肤色边缘并压低右靴口亮部，[生日装修订 03](wardrobe-festival/xiaole-wardrobe-festival-03.png)延续鞋口内的袜面并清理鞋跟暖边。两款均保留 02 版及新补片，仍以静态候选归档。

[校园衣柜](wardrobe-school/README.md)收录四款少先队员服装参考和夏季校服的正视、侧背试穿候选。
