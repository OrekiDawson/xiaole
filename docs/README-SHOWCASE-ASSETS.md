# README 非鲸鱼展示素材备选与审阅状态（2026-12-25）

供指定 GPT 主笔更新 README 时选题使用；**本文件不修改 README 正文，也不代替主笔的最终选图**。清单只列 `origin/main` 上已有的真实图片、高清路径、规格与审阅状态，优先整理已通过实看、且不含鲸鱼图案的角色全身素材，不重新生成、不批量重绘、不删除历史资产。所有图片均为静态候选；候选不等于正式定稿，更不等于已可用的 Live2D／动画。

## 一、优先：无鲸鱼图案的服装与校服全身

| 方向 | 高清图片（相对仓库根） | 规格 | 审阅状态与使用提示 |
| --- | --- | --- | --- |
| 校服·夏装侧背 | `assets/design/wardrobe/wardrobe-school/xiaole-school-summer-back-try-on-03.png` | 1664×2496，4,412,751 B | **夏装侧背合成候选**。台式机 DeepSeek 独立放大复核（见本文件同批审阅回报）：白短袖浅蓝包边、藏蓝短裤、白袜运动鞋完整，红领巾宽浅背片与翻领遮挡正确、地上投影与站姿自然；无鲸鱼，暖米白纸面干净，右下只有淡水印。最适合做无鲸鱼红领巾主展示或封面候选之一。小偏差：背片下尖比 v2 示意略深长。 |
| 校服·夏装正视 | `assets/design/wardrobe/wardrobe-school/xiaole-school-summer-try-on-01.png` | 1664×2496，5,391,214 B | **夏装正视候选**。白短袖、藏蓝短裤、红领巾前结双尖尾与浅色运动鞋正面清楚，无鲸鱼。已知候选偏差：左手腕带手表、人物左肩红布稍宽、平结略大、左侧手被短裤遮住一部分、带抽象背景色块。适合与侧背稿成对展示；作封面前建议主笔留意手表与构图。 |
| 校服·春秋正视 | `assets/design/wardrobe/wardrobe-school/xiaole-school-spring-autumn-try-on-01.png` | 1664×2496，5,358,886 B | **春秋校服正视试穿静态候选（`tivevy`，本轮新出）**。浅蓝拉链运动外套肩袖留白、藏蓝束脚运动长裤、浅灰白运动鞋与白袜；红领巾从蓝色翻领下走过，胸前小布结加两条尖形巾尾、布褶自然（不是领带/蝴蝶结/围巾），领口白衬衫层次清楚；无鲸鱼、无校徽/品牌/手表，暖米白纸面，全身与双手完整。实看偏差：裤脚为束口而非参考平直裤脚、蓝色略深、右下一处淡“AI生成”水印。待用户确认，非定稿。 |
| 衣柜·夏装 | [高清 PNG](../assets/design/wardrobe/wardrobe-summer/xiaole-wardrobe-summer-02-proportion.png) | 2368×1776，4,928,763 B | **比例修订静态候选 02**。肩线、躯干与腿段按正式全身原画局部校正，头脸、胸前柑橘和右栏平铺保留。已独立实看通过，约 5.1 头身；主页可用[竖幅展示图](../assets/design/gallery/wardrobe/summer-proportion.webp)，原 01 保留为对照；待标准全身比例参考确认。 |
| 衣柜·雨装 | [高清 PNG](../assets/design/wardrobe/wardrobe-rain/xiaole-wardrobe-rain-04.png) | 2368×1776，4,679,143 B | **比例回校候选 04**，用于根 README。黄色连帽雨衣、深青短裤与雨靴完整，保留原有靴形与右栏服装平铺。 |
| 衣柜·生日装 | [高清 PNG](../assets/design/wardrobe/wardrobe-festival/xiaole-wardrobe-festival-08-tailoring.png) | 2368×1776，4,280,756 B | **服装精调候选 08**，用于根 README。平腰头、直筒背带短裤、橙红／暖黄／草绿星星及米白鞋袜，经 DeepSeek 实看通过。06 与 07 保留作对照。 |
| 衣柜·冬装（含鲸鱼徽章，**不作无鲸鱼优先项**） | `assets/design/wardrobe/wardrobe-winter/xiaole-wardrobe-winter-03.png` | 1664×2496，5,084,742 B | 冬装修订 03 静态候选，松针绿绗缝外套、砖红围巾/毛衣、手套、深色长裤、冬鞋完整；但**外套胸口及平铺右栏可见鲸鱼徽章**，属于含鲸鱼图案服装，只在展示鲸鱼服装比例（≤30%）内酌情使用，不列入无鲸鱼主推。 |

说明：上表六款无鲸鱼服装/校服中，三张衣柜横图为“左试穿＋右平铺”的整版候选，不是独立抠图；夏装正视/侧背与春秋正视三张校服是独立竖构图。款式结构图 `wardrobe-school/school-uniform-reference-v2.png` 只作规范与审阅依据，不宜代替人物原画展示。

## 二、经典汽车摇摇车（新汇入；空车 02 已统一蓝色坐垫）

`art/phone-kiddie-ride-car` 分支旧提交 `91f7205`（原提交说明“交付小乐的汽车摇摇车骑乘与空车静态稿”）在本轮整理中**原样摘入 main**，原文件、提示词、生成记录与 SHA256SUMS 均保留在 `assets/design/kiddie-ride/experiments/2026-12-25-kiddie-ride-car/`，并登记 manifest。它是现有、非鲸鱼车体的经典儿童汽车摇摇车静态候选，无需重新生成：

| 图片 | 规格 | 实看与状态 |
| --- | --- | --- |
| `assets/design/kiddie-ride/experiments/2026-12-25-kiddie-ride-car/kiddie-ride-car-riding-01.png` | 1728×2400，5,383,521 B | **骑乘静态候选（保留原图不变）。dsh-2 已独立实看：双手握方向盘、脚踏台、车壳与底座结构完整，可作静态展示候选。** 暖米白纸面水粉；珊瑚红圆车壳、暖黄保险杠、圆灯、蓝色方向盘与厚靠背、蓝色坐垫，深蓝底座接地；小乐坐在车内，双膝自然弯曲、近脚压在灰色脚台。小乐穿经典蓝白运动外套，**胸口有小鲸鱼徽章（服装含鲸鱼，出镜请计入≤30%）**。罩壳、轮饰为静态外观，机构摆幅/连续运动未据此验收。与空车 02 组成可交用户确认的静态展示候选（均非定稿）。 |
| `assets/design/kiddie-ride/experiments/2026-12-25-kiddie-ride-car/kiddie-ride-car-empty-02-seat-blue.png` | 1728×2400，5,141,661 B | **空车静态展示候选（蓝色坐垫统一版，优先用此稿；待用户确认，非定稿）**。只把座舱横向坐垫与靠背内芯从暖红改成与骑乘稿一致的柔和灰蓝/石青蓝水彩色，其余红黄车体、轮组、深蓝底座、踏板、投币口/按钮/扬声孔与暖米白纸面保持；无人物、**无鲸鱼元素**。台式机 DeepSeek 实看：蓝色坐垫/靠背内芯与骑乘稿一致、水彩纹理成立；右下有一处淡水印；与空车 01 约 14.5% 像素有细微重绘差异（非逐像素局部替换）。**dsh-2 已独立实看空车 02**：横向坐垫与靠背内芯已改成与骑乘 01 相近的柔和蓝，配色关系明显更一致；车体、方向盘、轮饰、固定底座与暖纸背景均保留，无人物、无鲸鱼，没有新增结构遮挡，可列为蓝色坐垫统一版的静态展示候选。它是 dsh-2 复核的空车 01 的统一版；仍静态候选、未分层/未动画、机械未验收、待用户确认，不写成定稿。 |
| `assets/design/kiddie-ride/experiments/2026-12-25-kiddie-ride-car/kiddie-ride-car-empty-01.png` | 1728×2400，5,303,170 B | 空车 01 原始候选，暖红坐垫；dsh-2 独立实看车体/底座结构完整，可作严格无鲸鱼备选。保留作**暖红坐垫对照稿与原生成记录**；座垫统一版请用空车 02。 |
| `assets/design/kiddie-ride/experiments/2026-12-25-kiddie-ride-car/kiddie-ride-car-review.webp` | 174,924 B | 原始 01 稿（含暖红坐垫空车）的骑乘、空车与接触细节总览，仅作审阅索引，不是高清主图，也不代表空车 02 的蓝色坐垫。 |

## 三、学习与游乐场景

| 场景 | 高清图片 | 规格 | 审阅状态与提示 |
| --- | --- | --- | --- |
| 阅读与自然观察 | `assets/design/character-proposals/2026-12-25-study-reading-science/study-reading/study-reading-01-clean-wall.png` | 1664×2496，4,927,101 B | `STUDY-READING-01` 静态候选；**dsh-2 独立实看通过（2026-12-25，候选，待主笔确认是否使用）**：翻页与双手关系、书本/桌面、双脚鞋袜和暖色书房均成立，角色外貌一致，未见阻断问题。**蓝白运动服胸口有鲸鱼徽章且清晰可见**，计入含鲸鱼服装出镜，不能当无鲸鱼封面/主图，适合“学习生活”辅图。 |
| 科学观察（放大镜看叶脉） | [无胸徽候选 02](../assets/design/character-proposals/2026-12-25-study-reading-science/study-science-magnifier/study-science-magnifier-02-plain-chest.png) | 1664×2496，5,209,795 B | 两位 DeepSeek 实看通过，根 README 使用[对应 WebP](../assets/design/gallery/study-leaf-plain-chest.webp)。蓝布补绘仅在原胸徽处，头脸、坐姿、桌椅接触及 AI 生成标识均保留。原 [optics 01](../assets/design/character-proposals/2026-12-25-study-reading-science/study-science-magnifier/study-science-magnifier-01-optics.png) 继续作为坐姿参考。 |
| 攀爬网 | `assets/design/playground/climbing-frame/static-local-01/repair/final/playground-climbing-refined-1584x2816.png` | 1584×2816，5,862,305 B | 局部修复高清合成候选（鞋脚重复问题修复稿），生活游乐活动辅图；**蓝白外套胸口有鲸鱼徽章**；现行文件名已统一为 `playground-climbing-*`（原始生成记录中的历史输入文件名不改写）；画面主体为儿童攀爬网与人物，不含鲸鱼玩偶/鲸鱼摇摇车。 |

当前 main 的旧图库 `assets/design/gallery/` 中 `plush-whale.webp`（抱鲸鱼）、`kiddie-ride-gouache.webp`（鲸鱼火车摇摇车）以及蓝白经典服胸带鲸鱼徽章的 `songbook.webp`、`clap-step.webp`、`happy-hop.webp`、`toy-train.webp`、`curious.webp` 继续作为历史与可选展示保留；README 若以“非鲸鱼独立品牌”为主线，建议这些不再占封面与连续主位，只作普通怀旧玩具/经典服装的少量出现，并按含鲸鱼服装≤30% 控制服装出镜。鲸鱼玩偶/鲸鱼摇摇车是独立道具，不计入服装比例，但也不宜集中出现。

## 四、宠物猫与生活道具（无鲸鱼）

| 内容 | 高清图片 | 规格 | 审阅状态与提示 |
| --- | --- | --- | --- |
| 布丁·星星毯午睡 | `assets/design/character-proposals/2026-12-25-pet-cats-life-pose/xiaole-pudding-sleeping-02.png` | 2368×1776，5,580,404 B | 独立宠物猫原画**首选候选**；前爪实实在在遮住双眼、身体蜷团，橙白毛色/星星毯/猫窝成立。偏差：尾巴向前爪附近卷出，比原照外露；待用户确认，非定稿。无鲸鱼。 |
| 曲奇·电脑椅休息 | `assets/design/character-proposals/2026-12-25-pet-cats-life-pose/xiaole-cookie-chair-resting-02.png` | 2368×1776，5,872,370 B | 独立宠物猫原画**半眯首选候选**（已独立复核：半眯达成，眼神略严肃/放松感稍逊，-01 为闭眼备选）。两重淡“AI生成”标识属依法应保留的标识与元数据，正式展示不得为美观去除，可作为合规标识保留；胸颈偏蓬、毛色略偏灰浅已记录；待用户确认，非定稿。无鲸鱼。 |
| 猫窝与星星毛毯独立道具 | `assets/design/pet-props/sleeping-nest-v1/exports/nest-and-blanket.webp` 等 | 见该目录与 manifest | 可独立使用的透明/合成道具候选（codex-2 交付），无鲸鱼；与布丁候选呼应，可作小型生活道具配图，不必单独占大图。 |

## 五、给主笔的选题建议（仅供选图，不改正文）

1. **封面**优先尝试 `xiaole-school-summer-back-try-on-03.png`（干净暖纸、无鲸鱼、红领巾宽浅背片、全身与鞋袜完整）或衣柜夏/雨装的全身试穿；`plush-whale.webp` 与鲸鱼摇摇车可从首屏主位退下。校服正视稿作封面时先权衡手表、肩侧红布宽度等既有审阅意见。
2. **多样服装**以夏装 02、雨装 04、生日装 08 为主，校服正面（夏装、春秋运动装）与侧背成对；冬装 03 因鲸鱼徽章不计入无鲸鱼主推，除非整体鲸鱼服装占比已控制。
3. **汽车摇摇车**优先用两张座舱蓝色坐垫统一后的静态展示候选：骑乘 01（有人物、服装含小鲸鱼徽章）与空车 02（无人物、无鲸鱼，适合单独展示）。空车 02 已经台式机与笔记本 DeepSeek 独立实看；空车 01 保留作暖红坐垫对照。三张均静态候选、待用户确认，**非定稿**，不宣称动效/机械验收；分层前仍需统一固定层与透视坐标。
4. **生活场景**可直接使用无胸徽的叶脉观察 02。阅读和攀爬候选仍有鲸鱼胸章，展示时计入服装出镜比例。
5. **宠物**继续使用布丁 `-02`、曲奇 `-02`，按候选标注状态；合规 AI 生成标识与相关元数据保留，不视为美术缺陷、不为展示去除。
6. 以上全部为静态候选；未分层、未绑定、未动画验收，下载与真实验收状态沿用根 README 与对应验证文档，不因展示整理而升级为正式稳定版。
