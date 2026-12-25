# 美术资产登记（截至 2026-12-25）

本目录以私有仓库 `OrekiDawson/xiaole` 的 `main` 为正式版本入口，登记当前仍在使用或需要保留的美术候选、已确认的美术基准、结构基准与审阅副本。文件哈希与字节数见 [manifest.json](manifest.json)。**用户已认可当前 Seedream 5.5 原画的整个头部形象（发型、头型、脸型及五官），正式确定为小鲸童的头部美术基准 `HEAD-ARK55-01`（见下）；其他设计仍在推进，本目录中的“候选”不等于整体定稿。**

[独立衣柜](wardrobe/README.md) · [校园衣柜](wardrobe/wardrobe-school/README.md) · [阅读与叶脉观察](character-proposals/2026-12-25-study-reading-science/README.md) · [抱鲸鱼动作预演](character-proposals/2026-12-25-plush-whale-idle/actions-v2/README.md)

## 已确认的固定美术基准

### HEAD-ARK55-01｜整个头部形象（2026-12-25，用户确认）

最近更新：2026-12-25，用户把确认范围从此前的发型与头型扩大为**整个头部形象**；正式头部美术基准为 `HEAD-ARK55-01`，详见 [基准说明](baselines/HEAD-ARK55-01/README.md)。此前部分确认 `HAIR-HEAD-ARK55-01` 保留为历史记录，已由 `HEAD-ARK55-01` 扩展替代。

- **对应资产**：`CH-PROP-ARK-55-01`，原始高清图片保存在 [baselines/HEAD-ARK55-01/seedream55-xiaojingtong-proof.png](baselines/HEAD-ARK55-01/seedream55-xiaojingtong-proof.png)，原字节 5,639,781 B、1664×2496、SHA-256 `1c9c83eef06ef14d4778a8e1a569cda77b7f15465be7ba46ea50dc51e97fbeeb`，已纳入正式版本控制。
- **保留的特征**：蓬松自然的黑色短发及头顶翘起的小呆毛；圆润的头型、脸颊及现有头部比例；眼睛、眉毛、鼻子、嘴巴及耳朵的现有造型、比例和相对位置；自然的微笑、淡淡的红润脸颊及整体童稚感；11 岁中国小男孩的自然气质及绘本式艺术表现。
- **不得改动**：不再针对已确认的头部形象进行重新设计，也不得以提高年龄感、减少卡通化或追求写实比例为由擅自修改。
- **后续制作**：生图优先采用原画参考图编辑，保证不同表情、姿态、服装及游乐场景中的人物一致；允许按动作需要自然改变表情、视线、头部朝向及头发摆动，但不得改变基本容貌。Live2D 分层、模型绑定及像素桌宠制作均以该头部基准为准，尽可能保留辨识度。
- **确认范围**：本次确认针对整个头部形象；其他尚未确认的设计内容继续推进，不因此自动通过。
- **文档派生图**：`baselines/HEAD-ARK55-01/head-detail.webp` 是该正式原画的面部裁切（528×512 RGB WebP，45,810 B，SHA-256 `0dcf54ac…de8ef5`），manifest 登记 `BASE-HEAD-DETAIL-01`；仅供 CHARACTER 的基准图文示例，不是新的美术基准或生成稿，源仍为 `CH-PROP-ARK-55-01 / HEAD-ARK55-01`。

### 正式全身比例基准（2026-12-25 用户明确）

以同一张正式全身原画 `seedream55-xiaojingtong-proof.png`（`HEAD-ARK55-01` / `CH-PROP-ARK-55-01`，1664×2496）为用户指定的正式头身比测量基准。在 1664×2496 原图上按统一口径读取：主发团顶（不含小呆毛）y≈220、下颏底 y≈645、近鞋底接触点 y≈2390；头长≈425 px，投影总高≈2170 px（含鞋），头身比≈2170÷425≈5.11，即约 5.1 头身。派生标注参考：[body-proportion-reference.png](baselines/HEAD-ARK55-01/body-proportion-reference.png)，测量记录：[body-proportion-measurements.json](baselines/HEAD-ARK55-01/body-proportion-measurements.json)（manifest `BASE-BODYPROP-ARK55-01`、`BASE-BODYPROP-MEASURE-01`）。两者为测量/审阅用派生参考，不替代未加标注的原图；后续生图角色与比例输入仍使用正式原画原件。正式设定实际年龄11岁、赤足身高145 cm（普通场景145 cm参考；儿童向乐园/摇摇车/毛绒互动/儿歌律动/儿童游戏用140 cm人物表现及道具适配参考，共用同一头身比/结构/身份，不设第二人设、不低龄化）、面部视觉年龄7～8岁、服饰审美5～7岁；服饰童趣化不代表身体低龄化。后续服装试穿、角色原画、绘本场景及 Live2D 素材保持统一基础人体比例；像素桌宠可按显示尺寸必要简化，但同一像素版本内部统一。优先修正柑橘夏装封面、黄色雨衣和生日背带裤款的明显比例问题，其余随正常制作逐步改善，不做全量历史审计。用户确认 [夏季校服侧背 03](wardrobe/wardrobe-school/xiaole-school-summer-back-try-on-03.png) 最符合预期的身高观感，后续用它校对各视角的身形，正式头身比沿用原画实测。 用户同时认可 [放大镜观察树叶 optics](character-proposals/2026-12-25-study-reading-science/study-science-magnifier/study-science-magnifier-01-optics.png) 的身体比例及童稚程度，作为坐姿重要参考：主要校对肩宽、躯干、大腿与小腿、桌椅尺度及人与家具关系；侧背 03 主要校对站姿、整体身高、躯干与四肢。考虑坐姿/透视/衣物/鞋的影响，不直接以单张场景像素比作最终头身比，数值以正式测量为准。optics 纳入现有素材迁移，将局部移除经典运动服胸前鲸鱼徽章（保留比例/面容/姿势/构图/水粉，旧图/分层历史保留）。用户认可的 [秋季校服正视 try-on 01](wardrobe/wardrobe-school/xiaole-school-spring-autumn-try-on-01.png) 是第三张比例参考：重点正面站姿、头身比、肩宽、躯干、上下肢长度与自然立姿，并与侧背03、optics综合使用；其视觉身高约142cm为主观观感、不作新参数，正式仍11岁/145cm，不为微小差异刻意拉长，优先保留自然比例/面容/服装；数值以正式测量与最终确认为准。详见[基准说明](baselines/HEAD-ARK55-01/README.md)、[角色设定](../../docs/CHARACTER.md)与[美术规范](../../docs/ART-STYLE.md)。

### 年龄感与童稚化美术规范（2026-12-25 用户明确）

正式设定：男孩；实际年龄 11 岁；自然站立、赤足身高 145 cm；身体发育符合 11 岁中国男孩；脸型、五官及面部视觉年龄约 7～8 岁；全身着装风格约为 5～7 岁儿童的童趣服饰；整体自然、阳光、活泼、天真、童稚。以已确认的 Seedream 5.5 原画为正式美术基准，保持适度童稚化儿童绘本风格、现有头部基准与蓬松黑短发/小呆毛/圆润头型/柔和脸颊/清澈眼睛/自然笑容。服装允许采用约 5～7 岁儿童着装审美，实际尺寸符合 145 cm 体型；鼓励彩色卡通图案上衣、小鲸鱼/动物/玩具主题服饰、儿童背带裤、运动短裤、蓝白拼色运动服、彩色条纹袜、卡通运动鞋、儿童小书包、遮阳帽及其他童趣配饰；保留当前原画服装为经典造型，允许自主设计其他童趣服装，不因实际年龄限制低龄儿童服饰表现，不改为成熟少年风格。小鲸童热爱儿歌、童声合唱、儿童玩具、绘本及摇摇车；年龄、容貌、着装和兴趣是独立艺术设计维度，不要求机械对应同一年龄段。以 145 cm 身高为统一空间尺度设计摇摇车、玩具、儿童座椅及其他游乐设施，保持真实合理空间关系、乘坐姿态及机械运动逻辑。不得以年龄不符为由削弱童趣、提高视觉年龄或修改服饰风格；DeepSeek 后续审美以角色一致性、童趣表现、道具真实性及动作自然程度为重点，不再重新评审已确认的角色容貌，不擅自提高写实程度或收紧审美标准。详见正式 [美术规范](../../docs/ART-STYLE.md)；本规范替代此前年龄与着装口径，不重新开启角色评审，继续推进实际制作。

### 生图工作流：图生图与参考图编辑（2026-12-25 用户明确）

可直接用现有 GPT Image 做图生图或局部精修，也可选择 Seedream 5.5 等已授权工具。以 `CH-PROP-ARK-55-01` 高清原画（`baselines/HEAD-ARK55-01/seedream55-xiaojingtong-proof.png`）为唯一正式角色身份基准。每次生成包含小鲸童的图片都必须提供正式角色参考图；不得只用纯文字重新生成角色长相，不得长期只用上一轮生成结果作唯一参考而累积漂移。复杂场景可同时提供角色原画、已确认道具图、真实设备照片与姿态/构图参考；角色身份以正式原画为准，道具结构以正式参考为准。电脑Codex负责完善脚本的参考图/多参考输入与编辑能力；两位DeepSeek按角色一致性、童趣表现、道具真实性及动作自然程度审阅，不再重评已确认容貌。纯文生图仅用于不涉及小鲸童身份的独立道具、背景或其他原创素材。详见 [美术规范](../../docs/ART-STYLE.md)。

**最终美术定稿与精修**可按需要直接使用现有 GPT Image，也可复用 Seedream 5.5 等已授权工具。GPT Image 使用当前已配置的 **KimiArena Provider** 接口（复用现有 API Base URL、API Key 与授权配置；不新增供应商、不购买额外服务、不修改现有对话模型配置；不支持/权限不足/地区限制须如实报告，不绕过）。Codex 可扩展现有 Python 工具支持 KimiArena GPT Image 的图生图及编辑，先以一次实际图像编辑验证接口，成功后再投入正式制作，且不因接入研究暂停其他任务。所有涉及小鲸童的生成必须带已确认原画；最终精修同时带入确认原画及对应道具设计图（需要时带 R2 结构与姿态/构图参考），严格保留童稚容貌、145 cm、5～7岁低龄童趣服饰，不得重新设计；摇摇车必须保留正确的电机、减速箱、偏心轮、传动连杆、支点与防护罩。精修前后高清原图、参考图、提示词、模型版本与必要参数都要留存并及时推送；最终成果经用户确认后锁定版本，作为后续 Live2D 分层及动画的正式素材；GPT Image 暂不可用时继续其他可执行任务，不购买额外服务、不阻塞项目。详见 [美术规范](../../docs/ART-STYLE.md) 第八节。

## 当前条目

| 资产 ID | 路径 | 状态 |
| --- | --- | --- |
| CH-PROP-ARK-55-01 | `baselines/HEAD-ARK55-01/seedream55-xiaojingtong-proof.png` | 原始高清原画，重点绘本风方向；Seedream 5.5 Python SDK 真实生成，1664×2496，5,639,781 B，已纳入正式版本控制。电脑DeepSeek已实际查看原图，手机DeepSeek已实际查看全身/脸部压缩 WebP 校样并初评（未看全分辨率原PNG）。其**整个头部形象**已于 2026-12-25 由用户正式确定为头部美术基准 `HEAD-ARK55-01`；其他设计仍在推进，不含摇摇车。 |
| CH-PROP-ARK-55-02 | `character-proposals/2026-12-25-seedream55-songbook-candidate-01.png` | 歌本静态候选 01：基于 `HEAD-ARK55-01` 原始高清原画的一张 Seedream 5.5 参考编辑（1664×2496，5,525,305 B）。电脑DeepSeek已实际查看高清 PNG；手机DeepSeek已实际打开全身与细节压缩 WebP 校样（非高清原PNG）。双方认可头部容貌一致、歌唱神态自然、双手托书可行、胸章可读；双方指出缩小后歌谱识别偏弱，记为下一版道具细节改进、不阻塞本张候选，不改头部或原画，无需重出。仍未定稿、不发布。对应提示词 `character-proposals/2026-12-25-seedream55-songbook-prompt.txt`。 |
| CH-PROP-ARK-55-03 | `character-proposals/2026-12-25-plush-whale-idle/xiaole-plush-whale-idle-01.png` | **抱鲸鱼待机静态推荐候选**（听雨实看推荐保留，待用户最终审美确认；非定稿）：Seedream 5.5 以 `HEAD-ARK55-01` 唯一身份图生成，1664×2496，5,476,634 B，SHA-256 `827b3f09…9088f`。小鲸童坐四脚矮凳，两鞋平放落地，怀中蓝绿毛绒鲸横卧双膝且低于胸章，闭口温柔微笑，蓝白运动服/袜鞋完整；手腕袖口清楚。与预案偏差：画面左手在鲸头侧上方扣抱、右手在体侧胸鳍根上方轻抚，未用“腹下托+扶鳍根”；玩偶稳靠双膝不悬空，读作自然抱持，不判失败并如实注明。右下淡奶油地面有很淡「AI生成」水印，不压主体。原图、JSON、提示词与校样见[抱鲸鱼待机目录](character-proposals/2026-12-25-plush-whale-idle/README.md)；未做分层、绑定、动画或客户端试播。手机DeepSeek独立看图认为坐姿稿的头发体积、眼睛圆度与头身比稍偏幼，建议入层前放大复核；本轮保留两种判读，不追加生成。 |
| CH-PROP-C2-REVIEW-01 | `reviews/2026-12-25-c2-d-review-board.webp` | C2 海蓝绘本方向的审阅拼版副本；C2 保留为绘本方向候选，不是正式身份基准。右栏旧 D 已被替代。对应高清原始图已归档为 `CH-PROP-C2-ORIGINAL-01`。 |
| CH-PROP-C2-ORIGINAL-01 | `kiddie-ride/kiddie-ride-c2-original.png` | C2 海蓝绘本方向**高清原始候选**：1230×1278，2,547,474 B，SHA-256 `4451097eea14162fbed6d4355da37741b8feaeacd0f229e43f77b9c382c68f6d`；从手机原字节合并。C2 保留为绘本方向候选，但新版含小鲸童的生图身份仍须使用 `HEAD-ARK55-01`；本例生成元数据未留存。 |
| CH-PROP-D2-REVIEW-01 | `reviews/2026-12-25-d2-cel-review.webp` | D2 旧稿审阅副本，**已被替代**：旧摇摇车机械结构未通过，退出用户初选；角色美术、蓝白配色、鲸鱼小火车轮廓、玩具保留作参考。对应高清原始图已归档为 `CH-PROP-D2-ORIGINAL-01`。 |
| CH-PROP-D2-ORIGINAL-01 | `kiddie-ride/kiddie-ride-d2-original.png` | D2 旧稿**高清原始图**：1215×1295，1,798,452 B，SHA-256 `1af34c1a0b7fd9797b19ba7a879dd01a306020796038704aa7396eb97186d13e`；从手机原字节合并。仅保留车壳、配色、构图外观参考；旧机械未通过，不得作为摇摇车结构基准或新版角色身份基准。 |
| RIDE-D2-R2-01 | `kiddie-ride/kiddie-ride-d2-structure-r2.svg` | D2 摇摇车示意结构基准（R2），两位DeepSeek实际看图后认可；**不是制造图、实物或安全验收**。真实固定机位运行帧仍待补。 |
| RIDE-D2-R2-REVIEW-PNG | `kiddie-ride/kiddie-ride-d2-structure-r2.png` | R2 SVG 的渲染审阅预览，不是结构源；以 SVG 为准。 |

### 道具、家具与场景背景制作基准（2026-12-25，t1iofk／tjk4xu）

制作：笔记本DeepSeek（玄武）；分支 `docs/furniture-style` `da79b82`（含 `af56a44`），听雨以 `--no-ff` 合入 master `af09ec3`（当前 `1b452bc`）。该基准按用户任务书建立，用于后续制作与局部修订；**不是最终图像定稿，不替代用户逐图审美确认**。

- 规范：[FURNITURE-STYLE.md](../../docs/FURNITURE-STYLE.md)、[ART-STYLE.md](../../docs/ART-STYLE.md) 的「道具与家具共用美术基准」「场景背景与道具材质」、[桌椅一致性检查](../../docs/verification/FURNITURE-CONSISTENCY-2026-12-25.md) 与[背景与道具一致性检查](../../docs/verification/BACKGROUND-PROP-CONSISTENCY-2026-12-25.md)。
- 参考、审阅与修订准备资产（均见 manifest）：`BASE-BGPROP-BACKGROUND-01` 背景参考、`BASE-BGPROP-FURNITURE-01` 家具参考、`BASE-BGPROP-MEASURE-01` 背景测量；`REV-FURN-CONSISTENCY-COMPARE-01`、`REV-FURN-PALETTE-01`；`REV-FURN-BLOCKS-MASK-01`、`REV-FURN-TRAIN-MASK-01`、`REV-FURN-BLOCKS-PREVIEW-01`、`REV-FURN-TRAIN-PREVIEW-01`、`REV-FURN-MASKS-01`、`REV-FURN-MEASURE-01`。文件位于 `baselines/background-and-props/` 与 `reviews/2026-12-25-furniture-consistency/`。
- **已合格、不改**：抱鲸鱼、拍手踏步、开心蹦跳、摇摇车新版的暖米白背景；抱鲸鱼凳子的造型与木色作为同款样本。
- **修订未执行（NOT RUN）与原图保留**：`tivvlu`（codex-2）负责搭积木、木火车桌椅；`tlkjny`（codex-2）负责歌本、好奇、拨浪鼓、搭积木、木火车的背景及拨浪鼓圆凳换型。修订图尚未产生，本登记不把对照图、掩膜或参考图写成修订图。待修订图验收后再登记新资产并写明替代关系；在此之前旧底稿继续现行，原图全部保留不动。
- **预计替换关系（尚未生效）**：搭积木 `d9f020e`（`art/phone-wooden-blocks-static`）与木火车 `83e0b7f`（`art/phone-toy-train-static`）的木色、纹理与凳子修订副本拟命名 `xiaojingtong-wooden-blocks-01-wood.png`、`xiaojingtong-toy-train-01-wood.png`；搭积木、木火车、歌本、好奇、拨浪鼓的暖米白背景与拨浪鼓圆凳换型完成后，逐张新增修订资产并标注被替代的旧图。下游 `t6sac7`、`ty5cn7` 及歌本动作、预演等按修订底稿重出，旧版作为历史保留。

### 摇摇车 R3 摆幅对照与制作规范草案（2026-12-25，dsh-hpri0 制作，听雨审阅合入）

- 分支 `art/laptop-ride-swing-r3` 提交 `1886bd2`（含 `6195914`）经听雨核对后以 `--no-ff` 合入 master `8d48174`（基于 `fe053f3`）。规范草案：[KIDDIE-RIDE.md](../../docs/KIDDIE-RIDE.md)；实验与真实摆幅资料：[R3 摆幅对照](kiddie-ride/experiments/2026-12-25-ride-swing-r3/README.md)、[真实摆幅参考](kiddie-ride/experiments/2026-12-25-ride-swing-r3/real-ride-amplitude.md)。
- manifest 登记 6 项：`EXP-R3SWING-08-GIF`、`EXP-R3SWING-10-GIF`、`EXP-R3SWING-12-GIF`、`EXP-R3SWING-COMPARE-GIF`、`EXP-R3SWING-COMPARE-PNG`、`EXP-R3SWING-PARAMS-01`。听雨核对四张 GIF 与对照 PNG 的尺寸、帧数/时长并实际打开极位对照图；`ride-swing-r3-params.json` 在 Windows 临时使用本机中文字体后复算，JSON 结构与数值与提交一致（原脚本字体路径为 Linux，Windows 原生直接运行会找不到字体；分支脚本与提交的 GIF/PNG 未改动）。
- **版本与替代关系**：R2 ±3° 的结构图、三视图、极位、接触与动作资料全部保留为历史参考，不再作为新版动画的幅度依据；R3 是摆幅放大的新结构候选——±8° 首推、±10° 备选、±12° 不推荐按现有机构族使用。最终幅度待用户看完整动态预览确认；确认前不冻结正式动画，R2 与三档 R3 都保留。确认后只保留对应版本为现行 R3，其余候选保留并登记替代关系；水粉稿、车底、分层、Live2D 动作与像素素材须按确认后的 R3 参数统一重新对齐（NOT RUN，待确认后交对应负责人）。
- **验证边界**：单档 GIF 为 420×380、总时长 8.6 秒（首尾停留、10 fps）；对照 GIF 1308×426、25 帧×100 ms=2.5 秒，仅稳定段循环；对照 PNG 1308×1294 为三档的“车尾最低/中立/车尾最高”九格静帧。三档机构检查基于 R2 简化几何的 1440 相位采样，不是制造图、全零件碰撞或安全认证。真实投币摇摇车运行视频逐帧测量 **NOT RUN**，网页二手资料只作幅度与节奏参考；推荐幅度仍待用户观看动态预览后确认。

### 蹦床场景比例与动作基准（2026-12-25，dsh-hpri0 制作，听雨审阅合入）

- 分支 `art/laptop-trampoline-baseline` `343603a` 经听雨核对后以 `--no-ff` 合入 master `86993d9`（基于 `cec99c3`）。规范初稿：[TRAMPOLINE.md](../../docs/TRAMPOLINE.md)；参考目录与文件说明：[trampoline/README.md](baselines/trampoline/README.md)。
- manifest 登记 4 项：`BASE-TRAMPOLINE-SCALE-01` 比例与部件参考、`BASE-TRAMPOLINE-GUIDE-01` 连续弹跳示意 GIF、`BASE-TRAMPOLINE-PHASES-01` 六相位图、`BASE-TRAMPOLINE-PARAMS-01` 参数 JSON。听雨实际打开比例参考与六相位图，核对 GIF 560×620、24 帧×50 ms=1200 ms 循环、20 fps；`make_trampoline_reference.py` `py_compile` 通过（字体不可用时回退 Pillow 默认字体，Windows 重生成的文字外观会与提交不同，故未覆盖提交输出）。
- **当前状态与关系**：这里只有 DeepSeek 的比例/动作示意与制作规范初稿，**不是最终美术稿、关键帧、分层或循环动画**。手机 Codex `tvxgcp`（绘本原画与关键姿势）与笔记本 Codex `tdojo8`（人物/围网/护垫/可变形跳布分层、接触锚点与循环）尚未交付；DeepSeek `tymtvl` 负责审美与运动审阅，Live2D 竖屏与像素简化待后续。旧资产与其他制作全部保留，未被本基准替代；GPT 正式资产交付并验收后再逐项登记并写明版本关系。

### 滑板车场景比例、装备与运动基准（2026-12-25，dsh-hpri0 制作，听雨审阅合入）

- 分支 `art/laptop-kick-scooter-baseline` `c783640` 经听雨核对后以 `--no-ff` 合入 master `7f300db`（基于 `ec3d795`）。规范初稿：[KICK-SCOOTER.md](../../docs/KICK-SCOOTER.md)；参考目录与说明：[kick-scooter/README.md](baselines/kick-scooter/README.md)。
- manifest 登记 3 项：`BASE-KICKSCOOTER-SCALE-01` 比例与部件参考、`BASE-KICKSCOOTER-PHASES-01` 六相位示意、`BASE-KICKSCOOTER-PARAMS-01` 运动参数 JSON。听雨实际打开比例参考与六相位图，核对前双轮后单轮三轮脚蹬车、140 cm 站姿、车把/踏板/轮径标注与六个相位；`make_kick_scooter_reference.py` `py_compile` 通过（字体不可用时回退默认字体，Windows 重生成文字外观会与提交不同，未覆盖提交输出）。
- **审阅备注**：比例参考与相位图是侧面平涂示意，人物腿部/护具线条较粗、下肢连接读图不够自然，**不能作为最终美术或关节/护具结构依据**；几何尺寸与运动参数可作后续原画、运动校样与分层的约束。正式美术仍须按 HEAD-ARK55-01 与水粉规范由 GPT 完成。
- **当前状态与关系**：只有 DeepSeek 比例/相位示意与规范初稿，**不是最终原画、关键帧、分层、运动校样或循环动画**。手机 Codex `ty9ukt`（绘本原画与关键姿势）与笔记本 Codex `tll1t9`（接触运动校样）尚未交付，审阅卡 `tgmqnn` 待前置完成；Live2D 竖屏原地循环与像素简化未验证。旧资产全部保留、未被本基准替代；正式资产交付并验收后再逐项登记并写明版本关系。

### 摇木马、旋转木马、遥控车与变形玩具基准（2026-12-25，dsh-hpri0 制作，听雨审阅合入）

- 分支 `docs/horse-and-toy-baseline` `20a0382`（含已并入的 `docs/activity-library` `8c0806b` 与合并 `f897344`）经听雨核对后以 `--no-ff` 合入 master `eba96ef`（基于 `088b639`）。规范初稿：[ROCKING-HORSE-CAROUSEL.md](../../docs/ROCKING-HORSE-CAROUSEL.md)（`rocking-horse`／`carousel`）、[RC-CAR-TRANSFORMING-TOY.md](../../docs/RC-CAR-TRANSFORMING-TOY.md)（`rc-car`／`transforming-toy`）；活动库同步写入 [CHARACTER.md](../../docs/CHARACTER.md) 第九节、[PHASE-TWO-BOARD.md](../../docs/PHASE-TWO-BOARD.md) 与 [PROJECT-TIMELINE.md](../../docs/PROJECT-TIMELINE.md)，并保留文档原有内容。
- manifest 登记 4 项：`BASE-ROCKHORSE-CAROUSEL-REF-01` 摇木马与旋转木马结构参考、`BASE-ROCKHORSE-CAROUSEL-PARAMS-01` 参数、`BASE-RCCAR-TRANSFORMING-TOY-REF-01` 遥控车与变形玩具结构参考、`BASE-RCCAR-TRANSFORMING-TOY-PARAMS-01` 参数。听雨实际打开两张参考图（1280×810 与 1280×780），核对结构区分、尺寸标注与三形态示意；两个生成脚本 `py_compile` 通过（Pillow；字体不可用时回退默认字体，未覆盖提交输出），两个 JSON 可解析。
- **当前状态与关系**：这里只有 DeepSeek 结构/比例示意与规范初稿，**不是最终原画、关键姿势、分层、结构校样或动画**。GPT 制作卡 `tbs8n5`（摇木马/旋转木马）、`tpc76o`（遥控车）、`tojuxk`（变形玩具）尚未交付，审阅卡 `tqlpcl` 待前置；Live2D 竖屏与像素简化未验证。数字娱乐详细基准由 dsh 在 `tco46d` 制作 `docs/DIGITAL-PLAY.md`，已随后续数字娱乐基准分支交付；旧资产全部保留、未被本基准替代，正式资产交付并验收后再逐项登记并写明版本关系。

### 现代儿童数字娱乐设备、环境与原创界面基准（2026-12-25，dsh 制作，听雨审阅合入）

- 分支 `docs/phone-digital-play-baseline` `12b4822`（含合入 master `4702559` 的 merge `31563b5`）经听雨核对后以 `--no-ff` 合入 master `a018e8c`（基于 `4702559`）。规范：[DIGITAL-PLAY.md](../../docs/DIGITAL-PLAY.md)；参考目录说明：[digital-play/README.md](baselines/digital-play/README.md)。CHARACTER 第九节活动库、PHASE-TWO-BOARD、PROJECT-TIMELINE 与 docs/README 的数字娱乐占位已换成实际入口；AGENTS.md 未改。
- manifest 登记 4 项：`BASE-DIGITALPLAY-SCALE-01` 设备同尺度参考、`BASE-DIGITALPLAY-SETUP-01` 四组布置、`BASE-DIGITALPLAY-UI-01` 原创屏幕界面方向、`BASE-DIGITALPLAY-PARAMS-01` 参数 JSON。听雨实际打开三张 1800×1250 PNG，核对设备种类/比例、布置标注与原创界面方向；`make_digital_play_reference.py` `py_compile` 通过（字体缺失时回退默认字体，未覆盖提交输出），参数 JSON 可解析。
- **桌椅尺度已登记生效**：电脑椅面 38 cm／桌面 60～64 cm（建议 62）／桌下净空 50～55 cm／座深约 30～32 的“较高尺寸变体”，已由家具规范维护者 `dsh-hpri0` 于 2026-12-25 在 [FURNITURE-STYLE.md](../../docs/FURNITURE-STYLE.md) 登记生效（分支 `docs/computer-furniture-variant` `8f31293` 合入 `0b077b1`）。DIGITAL-PLAY.md、digital-play-params.json、SETUP 图登记与数字娱乐 README 的“待确认/不生效”标注均已同步为已生效；现有 30/55 矮玩桌继续有效、不替换，只在电脑/学习桌坐姿场景使用较高变体，不混用。
- **当前状态与关系**：只有 DeepSeek 基准示意与规范，**不含正式原画、关键姿势、分层、动作、Live2D 模型或像素素材**；首批原画卡 `tvnumq`（codex）与 `tyvy3e`（codex-2）已建、未交付。正式客户端 NOT RUN；旧资产不覆盖，正式资产交付并验收后再逐项登记版本关系。

### 猫窝和星星毛毯

- [独立生活道具](pet-props/sleeping-nest-v1/README.md)取材于布丁睡姿照，含浅口猫窝、灰蓝星纹毯、供卧猫合成的前后遮挡层以及支撑坐标。

### 常驻宠物猫布丁/曲奇现实原型参考照片（2026-12-25，用户提供，手机DeepSeek原字节归档，听雨核对）

- 分支 `art/phone-pet-cat-reference` `ba26ef5` 经听雨核对后以 `--no-ff` 合入 master `4f484f1`。三张原始 JPG 位于 [baselines/pet-cats/reference/](baselines/pet-cats/reference/README.md)，来自用户消息 `1504.m9k8v.ofgx` 的手机附件（用户正式定名：**布丁 Pudding** 以现实小桔宝为原型，橙白短毛公猫；**曲奇 Cookie** 以现实小狸花为原型，狸花短毛公猫；英文资产标识 `pudding`、`cookie`）。
- manifest 登记 3 项：`BASE-PETCAT-REF-PUDDING-COOKIE-01`（同框）、`BASE-PETCAT-REF-PUDDING-01`（布丁原型单猫）、`BASE-PETCAT-REF-COOKIE-01`（曲奇原型单猫）。三张均为 2560×1920 JPG，大小 912,846 / 776,498 / 606,754 B；SHA-256 与同目录 `SHA256SUMS` 一致，手机端与桌面已核对；听雨已实际打开三张核对：同框为橙白猫与狸花猫靠在绿椅上，布丁单照为橙白猫卧在星星图案软垫上，曲奇单照为狸花猫卧在椅上垫黑衣物。原图未改、未裁切；文件原名与附件 ID 记在[归档 README](baselines/pet-cats/reference/README.md)。
- **状态与边界**：仅作现实原型、毛色、体型与脸部参考，**不是角色定稿或正式美术资产**；花纹、脸型、个体性格的绘本表现仍由用户确认，不把猫拟人化或凭空添加性格。旧资产不覆盖；正式原画/三视图/动作交付并验收后再逐项登记版本关系。

### 布丁与曲奇新增生活姿态参考与独立原画候选（2026-12-25，台式机 DeepSeek）

- 用户追加两张现实生活姿态照，按原字节归档于 [baselines/pet-cats/reference/](baselines/pet-cats/reference/README.md)：`pudding-sleeping-20261225.jpg`（883,007 B，SHA-256 `a9326a9c…f646cd`）与 `cookie-chair-resting-20261225.jpg`（764,061 B，SHA-256 `c03ecdd3…bae6d1`），均 2560×1920 JPG。仅内部设计参考，不直接用于 README 展示。
- 用 Seedream 5.5 将新照与既有 `pudding-prototype-01.jpg` / `cookie-prototype-01.jpg` 做参考，先出三张独立猫咪水粉候选，再按独立审阅意见对曲奇做一次眼区半眯修正，共四张，归档于 [character-proposals/2026-12-25-pet-cats-life-pose/](character-proposals/2026-12-25-pet-cats-life-pose/README.md)：布丁 `xiaole-pudding-sleeping-02.png` 首选（前爪遮住眼睛，尾巴卷向前爪附近略外露），`xiaole-pudding-sleeping-01.png` 备选（睡脸可见但前爪未遮眼）；曲奇 `xiaole-cookie-chair-resting-02.png` 半眯首选候选（已独立复核，眼神略严肃；右下有两重淡色“AI 生成”标识，展示时保留依法要求的标识及相关元数据），`xiaole-cookie-chair-resting-01.png` 为闭眼休息备选（右下角一处淡“AI生成”水印）。四张均 2368×1776 PNG，附实际提示词与同名生成记录。
- **状态与边界**：现有四张（布丁两稿、曲奇两稿：半眯首选与闭眼休息备选）均为候选原画，**待用户最终确认，不是正式定稿、未分层、未绑定，也未进入动画或发布**；新参考照片与候选已登记 manifest（`BASE-PETCAT-REF-PUDDING-SLEEPING-01`、`BASE-PETCAT-REF-COOKIE-CHAIR-RESTING-01`、`CAND-PET-PUDDING-SLEEPING-01/02`、`CAND-PET-COOKIE-CHAIR-RESTING-01/02`）；[docs/PET-CATS.md](../../docs/PET-CATS.md) 已新增生活姿态参考与候选路径说明。不扩充 AGENTS.md，不重开基础角色设计。

### 学习与校园生活场景基准（2026-12-25，dsh 制作，听雨审阅合入）

- 分支 `docs/phone-learning-life-baseline` `2a88349`（基于 `docs/whale-park-learning` `6d6bc06`，已在 master `12b71ba`）经听雨核对后以 `--no-ff` 合入 master `9adc163`。规范：[LEARNING-LIFE.md](../../docs/LEARNING-LIFE.md)（257 行，SHA-256 `c03dbc21…feaa48`）；参考目录与说明：[learning-life/README.md](baselines/learning-life/README.md)。CHARACTER 第十七节末补详细规范链接，PHASE-TWO-BOARD 学习行、PROJECT-TIMELINE 学习条与 docs/README 入口同步；未改 AGENTS.md，未重复改学习/认知年龄定位。
- manifest 登记 2 项：`BASE-LEARNINGLIFE-REF-01`（`learning-life-reference.png`，1800×1250 RGB PNG，323,973 B，SHA-256 `48be7d38f61264fbf5ac2817a87ddfb07e863a7d6c5dd8d5965be7d021262ac9`）、`BASE-LEARNINGLIFE-PARAMS-01`（`learning-life-params.json`，15,524 B，SHA-256 `5f358576e068d5f33566d4a7e268843bcf2ca5af11caedb0390d8fc365980f2a`）。听雨实际打开基准图，核对椅面38/桌面60～64/净空50～55、台灯距离、首批五景（写作业/阅读/数学计算/科学观察/音乐学习）与学习用品尺寸示意；`make_learning_life_reference.py`（Pillow）`py_compile` 通过，params JSON 可解析、含 43 个场景。
- **状态与关系**：这里只有 DeepSeek 基准示意与详细规范初稿，**不是定稿美术、教材/课程标准、动作绑定数据或可发布素材**。首批工作沿用 `tsu3qq`（写作业与数学，codex）、`tm1mpp`（阅读与科学观察，codex-2）、`teados`（音乐学习，codex-27y7d），审阅 `t0q9pb`（dsh-hpri0）；原画、关键姿势、分层、动画、Live2D 与像素均未交付，正式客户端 NOT RUN。家具/数字学习分别复用已生效的 38/60～64 电脑学习桌椅变体与 DIGITAL-PLAY 设备规范；旧资产全部保留、未被本基准替代。另：`dsh` 的并发重复卡 `tp2xoy`、`tnhl4p` 已请看板维护者 codex 标注重复关闭，以 `tsu3qq`/`tm1mpp`/`teados` 为准。

### 汽车摇摇车静态候选汇入与 README 展示素材清单（2026-12-25，台式机 DeepSeek）

- 旧分支 `art/phone-kiddie-ride-car` 的提交 `91f7205` 原样摘入 main：目录 `kiddie-ride/experiments/2026-12-25-kiddie-ride-car/` 原有骑乘稿、空车 01 两张 1728×2400 PNG，以及总览 `kiddie-ride-car-review.webp`、提示词、生成记录与 `SHA256SUMS`；manifest 登记 `CAND-KIDDIERIDE-CAR-RIDING-01`、`CAND-KIDDIERIDE-CAR-EMPTY-01`。骑乘稿小乐穿经典蓝白服装、胸前有鲸鱼徽章（计入含鲸鱼服装≤30%）；空车稿无人物无鲸鱼。
- **2026-12-25 `tjkasv` 座舱坐垫统一：** 新增 `kiddie-ride-car-empty-02-seat-blue.png`（1728×2400，5,141,661 B；manifest `CAND-KIDDIERIDE-CAR-EMPTY-02`）及提示词、Seedream 生成记录：只把空车横向坐垫与靠背内芯从暖红改成与骑乘稿一致的柔和灰蓝/石青蓝水彩色，其余车体、轮组、深蓝底座、踏板、投币口/按钮/扬声孔和暖米白纸面保持，无人物无鲸鱼；右下留一处淡水印。空车 01 保留为暖红坐垫对照稿。可交用户确认的静态展示候选为骑乘 01（原图不变）+ 空车 02（均非定稿）；dsh-2 已独立实看空车 02：坐垫蓝与骑乘 01 更一致，车体/方向盘/轮饰/固定底座与暖纸背景保留，无人物无鲸鱼、无新增遮挡，列为蓝色坐垫统一版静态展示候选。两稿均未分层、未动画/机构验收，待用户确认后再排后续。
- 非鲸鱼 README 展示备选与审阅状态汇总见 [docs/README-SHOWCASE-ASSETS.md](../../docs/README-SHOWCASE-ASSETS.md)（供指定 GPT 主笔选题；不修改根 README 正文与最终选图）。

## 历史探索归档

早期本地 z-image 的七张有参考价值的候选原图及对应提示词已按原字节归档到 [explorations/local-zimage-2026-12-25/](explorations/local-zimage-2026-12-25/README.md)，在 manifest 中以 `EXP-LZ-*` 登记。它们仅作历史追溯，不是当前角色身份参考、也不是 Seedream 5.5 图生图输出；不再用于后续生图。

### D2 R2 图生图返修过程稿（未通过）

两张 1952×2080 的 Seedream 5.5 三参考图原始 PNG（含同名 JSON、提示词及说明）已从独立分支合并归档到 [kiddie-ride/experiments/2026-12-25-d2-r2-seedream/](kiddie-ride/experiments/2026-12-25-d2-r2-seedream/README.md)，manifest 登记为 `EXP-D2R2-01`、`EXP-D2R2-02`。**两张均未通过静态机械验收，不是定稿、身份基准、结构基准或发行素材；有“AI 生成”标识，仅内部对照。** 01 前横轴与服装较接近，但漏鞋袜、后连接含混；02 鞋袜与活动叉耳较清楚，但前支承仍单侧、连杆跨出观察窗且罩体开槽/内裙间隙无法确认。手机端 GitHub 授权已完成，可读取正式仓库。

### KimiArena GPT Image 接口验收样张（接口通过，机械未通过）

以 D2 过程稿 02 为编辑目标，同时带正式角色原画与 R2 结构图，使用现有 KimiArena Provider 的 `gpt-image-2` 能力发出唯一一次 `POST /images/edits`（`n=1`、`quality=low`、`size=auto`），返回 HTTP 200 与 1215×1295 PNG。原 PNG、同名 JSON（提示词、参数、有序参考、输出哈希）与说明已从独立分支合并到 [kiddie-ride/experiments/kimiarena-gpt-image-edit-probe/](kiddie-ride/experiments/kimiarena-gpt-image-edit-probe/README.md)，manifest 登记为 `EXP-GPTIMG-01`。电脑Codex与听雨均已实看；听雨放大复核结论：橙色连杆在画面投影上落入观察窗轮廓内，但 Q 上端销落在贴着银色窗框、带多枚螺钉的绿色长条板上，候选 02 的窗外绿色活动叉耳与窗内紫色活动内裙均消失，Q 端未通过；前横轴远侧支承、内外护罩活动间隙无法确认，P 偏心距未证，140 cm 乘坐尺度未复核；与 HEAD-ARK55-01 对照，候选 02 较粗描线、平涂的绘本画风偏差延续。输出 1215×1295、`quality=low`，只作接口验收样张，原“AI 生成”标识保留，同名 JSON 作为真实请求记录保持原样。**仅接口验收通过；样张不是定稿、角色新基准、结构放行或发行素材，未再发真实请求。**

### D2 底盘局部补绘对照修订版（归档，非候选、非验收）

手机Codex依据候选 02 与 R2 制作的 [D2 底盘补绘对照 rev2](kiddie-ride/experiments/2026-12-25-d2-r2-seedream/kiddie-ride-d2-mechanism-correction-guide-rev2.png)（1120×1380，460,498 B，SHA-256 `91c35b88c91372fdef911711cd99acc8fb9164cffa760cf0e39be4f2a278ad4b`）及 [手机复核记录](kiddie-ride/experiments/2026-12-25-d2-r2-seedream/kiddie-ride-d2-kimiarena-mobile-review.md) 已并入 master（`2465b14`，分支 `art/phone-kiddie-ride-correction-guide` 的 `626c9f6`），manifest 登记为 `EXP-D2R2-GUIDE-02`、`EXP-D2R2-REVIEW-MOBILE-01`。听雨已实际打开 rev2 并对照 R2：偏心盘和 P 销在固定罩内，绿色 Q 双叉耳随车身运动、在罩顶净开口范围内上下，Q 销可低于或高于固定罩上沿；初版 `kiddie-ride-d2-mechanism-correction-guide.png` 因“连杆和销在罩体覆盖范围内”的误读风险由 rev2 取代，仅作历史保留（`EXP-D2R2-GUIDE-01`）。**补绘对照只是返修参考，不是新候选、不放行候选 02、不替换 R2，D2 静态机械验收仍未通过。**

2026-12-25 用户要求转入 D2 车底三维几何专项修正（先建统一三维关系与透视参考，再由 GPT Image 做局部美术表达），本轮审阅门槛见 [kiddie-ride-d2-geometry-review-gates.md](kiddie-ride/kiddie-ride-d2-geometry-review-gates.md)。

### D2 车底三维透视参考与整周运动校样（几何参考审阅通过，非成品）

手机Codex在独立分支 `art/phone-kiddie-ride-perspective`（提交 `f75b9e4`，含 `aee6175`）交付 [透视参考图](kiddie-ride/experiments/2026-12-25-d2-geometry/kiddie-ride-d2-perspective-reference.png)（850×370，9,010 B，SHA-256 `e193713b008adabbfcbafd99e8a667e05047ba48cbb6712e38cf32dbb93b95e8`）与 [六视图审阅校样](kiddie-ride/experiments/2026-12-25-d2-geometry/kiddie-ride-d2-perspective-review.png)（1016×870，72,291 B，SHA-256 `75bb1611bd96eaef4affb7e35d659f6dcea198613b0ef8e130cc25f0e61fe064`），同目录另存 `kiddie-ride-d2-perspective-notes.md`、`kiddie-ride-d2-perspective-checks.json` 与两份 Python 源文件；听雨已合入 master `38336ae`，manifest 登记 `EXP-D2GEOM-REF-01`、`EXP-D2GEOM-REVIEW-01`。**听雨实际打开两图并放大核对后，几何参考审阅通过**：同一套三维几何中，X 前后、Y 横向、Z 高度，A/O/P/Q 轴均沿 Y、连杆在 X–Z 平面；正视可见一根横轴贯穿两处固定轴承座、绿色套筒连接活动车架；纵向剖示 O 盘轴与偏心销 P 分开；绿色 Q 双叉耳由活动车架下伸并抱住连杆上销，在蓝色固定罩顶部净开口内随车身上下运动，紫色活动内裙随车身与固定罩搭接；两极限使用同一相机与尺度。听雨独立复算 3,600 姿态，结果与 `kiddie-ride-d2-perspective-checks.json` 一致：车尾俯仰约 ±3.0°，Q 销中心相对固定罩上沿 -0.35/+0.11（示意单位），P–Q=1.14、O–P=0.23、A–Q=4.4，指定净距均为正。**这是简化几何的指定检查项，不是实体或任意部件全碰撞测试，也不是制造/安全验收；相机 19°/12° 为示意，未与原画像素套准；参考图不是新候选、成品或静态美术放行，D2 静态机械验收仍未通过。** 整合时修正了手机分支 notes 开头误带的 traceback 与四处 U+0010 控制字符，其余交付文件保持原字节。

**补充剖示（2026-12-25，提交 `4badfcb`）**：手机Codex追加 [Q 双叉耳与远侧驱动舱放大剖示](kiddie-ride/experiments/2026-12-25-d2-geometry/kiddie-ride-d2-joint-detail.png)（1100×650，94,727 B，SHA-256 `686af729e5019d725b822b64621669578db95283ab2fc1fe2e18ae4fe527bbbf`）及同目录 `kiddie-ride-d2-joint-detail.py`（4,280 B，SHA-256 `6a4b7e40a165aff7fafddab518ce4cbef86d46e3f05f251471d482b3d6566941`），听雨实看后并入 master `c496187`，manifest 登记 `EXP-D2GEOM-JOINT-01`。左图正视清楚分开左右两只耳板、贯穿耳板与连杆上端的 Q 横销、夹在两耳之间的杆端；右图为远侧壁纵剖：低位接口给固定减速箱让位，罩壁绕开箱体，箱体与底座相连，罩顶另有净开口。它与主审阅校样同一套三维关系，回应“Q 易读成单块”和“远侧驱动舱接口未剖示”的补充意见；仍为示意比例，不是实体全碰撞、制造/安全验收或成品。

### D2 车底定位补绘与离线预检（离线校样，非候选、非成品）

电脑Codex在独立分支 `art/desktop-kiddie-ride-d2-paintover` 提交 `2ccb33d`，新增 `kiddie-ride/experiments/2026-12-25-d2-local-edit/` 13 个文件：定位补绘 SVG、`compose.py`、结构参考合成图、三张掩模、`offline-preflight.json`、`prompt.txt` 与 `paintover-review/` 四张校样；听雨实看后并入 master `69c8845`，manifest 登记 `EXP-D2LOCAL-REF-01`、`EXP-D2LOCAL-PAINTOVER-01`、`EXP-D2LOCAL-CHASSIS-01`、`EXP-D2LOCAL-FACE-01`、`EXP-D2LOCAL-90DP-01`、`EXP-D2LOCAL-MASK-01`。

听雨实际打开[全幅](kiddie-ride/experiments/2026-12-25-d2-local-edit/paintover-review/d2-full.png)、[车底特写](kiddie-ride/experiments/2026-12-25-d2-local-edit/paintover-review/d2-chassis.png)、[脸部](kiddie-ride/experiments/2026-12-25-d2-local-edit/paintover-review/d2-face.png)与 [90dp](kiddie-ride/experiments/2026-12-25-d2-local-edit/paintover-review/d2-90dp-1x.png) 并放大：补绘在原单圆座前部加入远侧支承、横轴与绿色套筒下伸的定位，后部画出 O 盘轴、盘缘内侧的偏心 P、绿色双叉耳夹持 Q 销及连到两端的橙色连杆、随车身的紫色内裙与固定外罩的相对位置，可作后续线上精修的定位参考。**仍只是离线定位校样**：底座上沿与左侧有可见波状接缝、色差和残留；内裙/罩体是平涂块面，笔触与候选02不一致；前部是否确实由一根横轴贯穿两个固定支承仍读不清；远侧驱动舱向左伸出的带筋圆筒与灰色箱体没有明确封闭固定舱接口；内裙与外罩间隙不能确认。

实测离线预检：候选02底图 SHA-256 一致，结构参考哈希与 `offline-preflight.json` 一致；全幅 1952×2080 RGBA，二值允许区外 RGBA 四通道与候选02逐像素一致；脸与车底特写分别是全幅 (765,55)–(1185,465) 与 (470,1175)–(1850,1668) 的裁切。三参考为候选02、HEAD-ARK55-01、`d2-edit-geometry-reference.png`；记录参数 `gpt-image-2`、`quality=high`、`size=auto`、`n=1`、`output_format=png`，`request_sent=false`。**正式 KimiArena 精修尚未执行，精修图静态机械验收 NOT RUN；补绘不是新候选、定稿或放行，仍须按几何门槛审阅真实回图。**

**提示词与判读口径修订（2026-12-25，`f55d289`）**：只改 `prompt.txt`、本目录 README 与 `offline-preflight.json` 的请求 prompt；三张参考图、掩模、定位补绘与校样原字节未变。Q 处要求精修图放大后依次读出近侧耳板、夹在两耳之间的杆端与销身、远侧耳板及远耳外侧短销端；两耳同属活动车架叉座，叉座与净开口和侧窗框留出边界。远侧驱动舱要求固定支座贴合底座、O 轴穿过罩壁固定轴承座（座圈遮住罩壁收口线），减速箱位于罩壁和座圈之后、舱顶低于活动内裙。听雨核对 `prompt.txt` 正文完整包含于 JSON `request.prompt`（外层仅参考说明头），三张参考哈希、`request_sent=false`、`status=OFFLINE_PREFLIGHT`、`quality=high`、`size=auto`、`n=1`、`output_format=png` 均与上一版一致，已合并 master `f8d7a89`。这些是待用编辑提示与精修回图的判读口径，不代表当前参考或定位校样已经证明那些细节；正式精修与静态机械验收仍 NOT RUN。

### D2 摇摇车车底 Seedream 5.5 局部修正候选（两张均未通过，仅过程对照）

手机DeepSeek（dsh）在独立分支 `art/phone-kiddie-ride-d2-seedream-refine` 提交 `127680f`（听雨代推并 `--no-ff` 合入 master `23c19c1`），新增 `kiddie-ride/experiments/2026-12-25-d2-seedream-refine/` 15 个文件：两版原始 PNG、同名 JSON、提示词、README 与 `review/` 四类校样；manifest 登记 `EXP-D2SR-01`、`EXP-D2SR-02`。

- **候选01**（5,590,060 B，SHA-256 `80817dbd3af426bfb56d7d3ea0a0f8c665605ba262d1dbcf1bbcc44b6f537e15`；edit=候选02）：笔触较融但没有通过保留性——鲸尾鳍从薄荷绿变奶油白、右下出现第二枚更实「AI生成」重影；前部圆轴承端面与横轴不共轴；后部橙杆下端落黄盘轮毂/上缘附近、右下小圆孤立，窗外绿叉耳与窗内橙杆读不出连接，Q/罩顶净开口/远侧驱动舱接口未成立。**不推荐、不能作保留配色候选。**
- **候选02**（5,514,101 B，SHA-256 `7b8887fd61d66975056d1da05ad2a8708db68e7d60ac2e6732d420e19c5c9bdd`；edit=定位补绘全幅）：保住薄荷绿尾、单枚标识、角色/服装/玩具；但车底基本复现定位补绘的旧问题——前主座仍像旧圆墩，远侧驱动舱无明确封闭接口，紫色内裙硬边平涂、内外罩间隙未证，底座接缝仍在。**只作定位对照。**
- 两张均只作过程对照，未通过静态机械验收，不是定稿；不替代 KimiArena 正式回图，也不改确认基准。

### D2 正式 GPT Image 2 局部精修回图与合成校样（已执行单次 high 请求；仍为中间候选，未通过）

电脑Codex在独立分支 `art/desktop-kiddie-ride-d2-gpt-image` 提交 `a656159`（回图与合成校样）及 `fd631ad`（接入用户配置的 KimiArena 环境变量），听雨核对后以 `--no-ff` 合入 master `07652ac336ed09a1ca78229c53179860283ccafc`。目录 `kiddie-ride/experiments/2026-12-25-d2-gpt-image/` 新增原始 PNG、实际生成记录、全身/脸部/90dp/车底特写四件合成校样；manifest 登记 `EXP-D2GPT-RAW-01`、`EXP-D2GPT-COMPOSITE-01`、`EXP-D2GPT-CHASSIS-01`、`EXP-D2GPT-FACE-01`、`EXP-D2GPT-90DP-01`。

- **真实请求（1 次）**：现有 KimiArena `gpt-image-2` `/images/edits`，`quality=high`、`size=auto`、`n=1`、`output_format=png`；参考为候选02（edit）、HEAD-ARK55-01（identity）、`d2-edit-geometry-reference.png`（prop），实际参考哈希与文件一致；提示词含 `f55d289` 正文 1,026 字符。原始回图 1215×1295 PNG、2,130,253 B、SHA-256 `3341a88030f3c29f0b4a37ba9423748f3fb9280b473de1cb767d29a9d737d8b7`；实际生成记录统一 LF 后 5,015 B、SHA-256 `8a6763dbe8158bb0ce44ab70ede6131f2e454551c149067fe8c984ee95448ced`（与原始回执仅换行不同），不含凭据字段。
- **套框合成（听雨独立复算）**：`composite-review/d2-full.png` 1952×2080 RGBA、5,432,163 B、SHA-256 `85471e0caca66b6549d309d70981091c499208f523c85f49c85606793fc5e43a`，由 raw 等比缩放套准后经既有遮罩合成；以候选02与二值允许区复算，3,651,395 个区外像素 RGBA 四通道完全相同，alpha 全 255；脸部与候选02原裁切逐字节一致，仍是候选02既有头部。车底特写 SHA-256 `ee7a60ce…527c`，90dp 校样 `dd74ee15…715b`。
- **实看结论（codex-2 正式审阅，听雨、手机DeepSeek交叉复核）**：**未通过，仍为中间候选。** 前部 A 较旧稿明显进步（两固定座、贯穿银轴、绿色套筒画出），但 codex-2 复核两支承投影沿车身前后排布，与 R2 的车身横向轴不一致，只记局部改善，不据此放行。O/P 的杆端销偏近盘心，盘面右下孤立小圆不接杆，「杆下端只接偏心 P」未证；Q 双耳与横销较旧清楚，但连杆/近耳遮挡与观察窗位置关系仍不对，罩顶净开口、紫色活动内裙搭接与间隙未证；电机与减速箱仍完整画在近侧窗内并横放，固定轴座、罩壁收口与封闭远侧驱动舱接口无法确认。合成后笔触比旧定位校样自然，但左前支承/底座轮廓在遮罩边界有截断、底座仍有接缝，且编辑区由 1215×1295 raw 放大，线条较周围软，**不能当高清定稿或正式验收通过**。
- 本轮回图作为目前笔触最接近完整插画的中间基线保留；后续仅建议针对后部 Q/P、罩窗与远侧舱接口做局部修正，不再整图重生成，以免丢失已改善的前部画法。工具新增 `--use-kimiarena-env`（与原有渠道注入凭据开关互斥，仅读取用户配置的 `KIMIARENA_API_KEY`，不写记录、不打印、不换渠道）；`tests/seedream/test_ark_image.py` 6 项离线测试通过。

### D2 车尾局部续接准备稿（未回图、非候选、不通过）

电脑Codex在分支 `art/desktop-kiddie-ride-rear-layout` 提交 `5148f8b`；听雨核对后以 `--no-ff` 合入 master `690dea72f8c6ea5293eee1be5b356a72a6f97e32`。目录 `kiddie-ride/experiments/2026-12-25-d2-rear-layout/` 新增 6 个文件：1024×720 裁片、二值遮罩、遮罩预览、生成脚本 `prepare-rear.py`、短提示词与 README；manifest 登记 `EXP-D2REAR-TARGET-01`、`EXP-D2REAR-MASK-01`、`EXP-D2REAR-PREVIEW-01`。

- **裁片**：从候选02原图以左上角为原点裁出 `(904,1024)–(1928,1744)`，逐像素与原图一致；SHA-256 `9b098b43…b043`。**只含车尾局部，不含前 A**，底图是候选02而非正式回图合成稿。
- **遮罩**：1024×720 二值图，粉红预览上只覆盖后窗、驱动舱、紫色内裙与部分底座上沿（SHA-256 `e6d8d6e0…72dd3`）；短提示词集中于后端 Q/P、罩顶与远侧舱。听雨独立复跑 `prepare-rear.py`，target/mask/preview 三个产物与原提交逐字节相同。
- **状态与限制**：这是为后部续作准备的试验/定位素材，**尚无第二次回图，不能当候选、通过稿或最终替代**；前 A 旧问题、Q 上部及罩顶净开口是否被遮罩完整覆盖、合成基座选哪张仍须解决。听雨与手机DeepSeek已反馈：若下一轮以静态通过为目标，须以正式回图 1952×2080 合成稿为底、把前 A 两固定座/贯穿轴/两处绿套筒及后 Q/罩顶/远侧舱纳入两块遮罩，先出新预览再审；本轮正式回图机械仍 FAIL，未另发请求。

### D2 新范围局部精修准备稿：前A + 后驱动舱（已扩遮罩、待新回图）

电脑Codex在分支 `art/desktop-kiddie-ride-d2-chassis-refine` 提交 `a4de5b5`，听雨核对后以 `--no-ff` 合入 master `7616c1ae534c4cebe0d3e9d4666e5f81a9a7db1b`。目录 `kiddie-ride/experiments/2026-12-25-d2-chassis-refine/` 新增 7 个文件：`inputs/` 全幅允许区 envelope、裁片、软边遮罩、裁片粉红预览、全幅缩略预览，另有短提示词与 `compose-chassis-refine.py`；manifest 登记 `EXP-D2CR-ENVELOPE-01`、`EXP-D2CR-TARGET-01`、`EXP-D2CR-MASK-01`、`EXP-D2CR-PREVIEW-01`、`EXP-D2CR-FULL-PREVIEW-01`。

- **底图与裁片**：底图改为[正式回图套准合成稿](kiddie-ride/experiments/2026-12-25-d2-gpt-image/composite-review/d2-full.png)（SHA-256 `85471e0c…5e43a`）；裁片 1432×580，原坐标 `(448,1096)–(1880,1676)`，听雨逐像素比对与底图一致（SHA-256 `4aa773b9…5f24`）。
- **遮罩已扩为两块**：由旧允许区分别与“前 449–961×1200–1640、后 992–1850×1196–1659”两个矩形相交，并补前端可达多边形，再经 MinFilter5 + Blur1.4 得到 alpha。全幅 envelope 非零范围 `(460,1213)–(1829,1655)`，SHA-256 `ec2c7311…406b`。听雨独立重算 envelope、mask、preview，与提交文件逐字节一致。粉色覆盖前 A 两固定座/贯穿横轴/两处绿色活动套筒与吊架、后 Q 双耳与橙杆上段/偏心盘/紫内裙/远侧驱动窗；脸/头、尾鳍、鞋袜、前灯、投币/按钮/扬声器/灯面板等**保护区域均 0 允许像素**。全幅预览是 751×800 审阅缩略，不是最终画幅。
- **短提示词**（1,256 B，SHA-256 `18ad5661…a071`）：A 近侧座在右下、远侧座在左上，一根银轴沿景深斜贯两座并两端露出，两只绿色活动套筒各接吊杆，A/O/P/Q 同一横向透视；Q 两耳夹杆端、销贯穿三件，窗框在近侧，杆经罩顶净开；杆端只接盘缘内偏心 P、盘心 O 另辨；远侧罩壁在座圈收口、箱体在壁后；紫内裙搭接并留两条边与净空。禁标注、不重设角色/车壳。**听雨已复核并回复可按这次范围发一次局部编辑**。
- **状态**：仍是局部编辑前准备稿，**尚无第二次回图，不是候选、通过稿或定稿**；等待实际回图后按原裁片坐标套准，用 `compose-chassis-refine.py --aligned-crop` 合成，再复验区外 3,651,395 像素、脸部保持、接缝与机械关系。前次 `2026-12-25-d2-rear-layout` 的只修车尾/候选02底图限制，由本新范围准备稿修正并取代；旧稿保留作过程记录。

### D2 第二次正式回图：前 A 明显进步，后部仍未通过（停止同构图重复生成）

电脑Codex在 `art/desktop-kiddie-ride-d2-chassis-refine` 提交 `bd9e03f`，听雨核对后以 `--no-ff` 合入 master `f679c705d12687296e84370bc454246072876005`。目录 `kiddie-ride/experiments/2026-12-25-d2-chassis-refine/` 新增原始回图、实际请求记录、套框裁片、四类合成校样与接缝遮罩；manifest 登记 `EXP-D2CR-RAW-01`、`-ALIGNED-01`、`-COMPOSITE-01`、`-CHASSIS-01`、`-FACE-01`、`-90DP-01`、`-SEAM-ENVELOPE-01`、`-SEAM-MASK-01`。

- **第二次正式请求（1 次）**：KimiArena `gpt-image-2` `/images/edits`，`quality=high`、`size=auto`、`n=1`、PNG；edit=前次准备裁片、identity=HEAD-ARK55-01、prop=`d2-edit-geometry-reference.png`；实际 JSON 的 prompt 含短提示词正文（外层另加参考用途说明），记录 3,358 B、SHA-256 `f19e7299…9cf8`。原始回图为 1971×798 PNG、2,580,125 B、SHA-256 `a4f824d7295aa45725cae633e139a6a933f458f6260edbb263ca60946c25b5fb`；Lanczos 套框到 1432×580（`EXP-D2CR-ALIGNED-01`，非原始回图）。本轮后停止同构图重复生成。
- **合成与独立复算**：新版 `compose-chassis-refine.py` 在旧允许区内补一条 `(958,1341)–(995,1640)` 窄条，修复回图近侧支承跨过原两块遮罩窄缝造成的断轴；补入 8,976 个允许像素，全部位于旧全幅允许区内。合成全幅 1952×2080 RGBA、5,578,328 B、SHA-256 `17d041b9…f6fc`；alpha 全 255。听雨独立重算 envelope/mask 与提交逐字节一致，合成稿与重建结果逐像素一致；**3,645,304 个保护像素对上一版合成稿 RGBA 四通道零差异**，脸部仍是候选02原裁切（SHA-256 `24bdb3e3…176594`），接缝窄条连续；车壳下缘/底座局部仍可见笔触差异。
- **实际看图结论**：**前 A 有实质改善**——两固定座沿景深成远左上/近右下斜向，一根银轴贯穿两支承且两端露出，两只绿色活动套筒各接一根绿色吊架，已不是并排双柱/单套筒；与后部 O/P/Q 共用透视方向仍待一起核对。**后部仍未通过**：Q 双耳、销和杆端较前清楚，但橙杆仍跨/压过固定窗框左缘；橙杆端销与盘面另一圆点分离，哪一个是 O、哪一个是偏心 P 仍无法由轴和盘同时证实；电机与减速箱仍完整显露在近侧观察窗内，远侧壁收口与座圈未证；紫色内裙仍与窗框叠压、净开口和活动间隙未证。**整图仅作中间候选对照，静态机械未通过，不能当作高清定稿或发布；** 前 A 画法可保留供后续结构重绘参考，不再以同构图重复生图消耗额度。

### D2 后罩按 R2 投影重绘候选（听雨复核归档；非最终静态通过、非定稿）

电脑Codex在分支 `art/desktop-kiddie-ride-d2-rear-paint` 提交 `6d157a5` 与补绘 `7e28680`；听雨实看全幅、车底特写、脸部、90dp 校样并放大关键机构，独立复算后以 `--no-ff` 合入 master `047e182`。目录 `kiddie-ride/experiments/2026-12-25-d2-rear-paint/` 新增 R2 投影源、本地 Edge 渲染的上色裁片、SVG、合成器、README 与五张 `review/` 图；manifest 登记 `EXP-D2RPAINT-RENDER-01`、`-FULL-01`、`-CHASSIS-01`、`-FACE-01`、`-90DP-01`、`-ENVELOPE-01`。本轮未发新生图，保留第二轮前铰与全部既有版本。

- **实看改进**：近侧固定观察窗的边框与玻璃挡在橙色连杆前，橙杆不再跨过窗框侧边；黄盘中央银点 O 与盘缘浅色偏心销 P 已是两个可辨位置，橙杆端接 P，O 所在轴心通过水平轴通到远侧壁座圈；绿色叉耳/横销与紫色内裙是两组边界。按 R2 `solve(30°)` 的 P/Q/O/A 投射到同一画面，解释了“圆盘中心与偏心点分开”的读图疑问。
- **听雨独立复核**：新全幅 1952×2080 RGBA、5,440,125 B、SHA-256 `63dd189f…a9a7`、alpha 全 255；允许区灰度蒙版 1432×580 L 非零 284,821 像素，全幅其余 **3,775,339 个保护像素对第二轮底稿 RGBA 四通道零差异**；允许区内 284,820 像素改变。脸部校样 420×410 与上一版逐字节一致（SHA-256 `24bdb3e3…6594`）；车底特写与上一版一致（SHA-256 `24168740…f623`）。从提交的渲染裁片重跑合成器，五张输出与分支提交逐字节一致。
- **仍未证／未达最终验收**：外罩是透明玻璃盒造型，壁后的深色驱动箱仍能透见，因而“罩壁遮住箱体”、壁厚与远侧舱接口的读图仍需剖面或三维对照；紫色内裙新补折边被绿色叉架、车壳局部遮住，向车架固定端的接合与活动净空不能由单张图证实；后罩边线/色块较直硬，天空与底座交界仍有局部色阶/接缝，虽然第二轮补绘已软化一部分。只画 30° 一个代表姿态，不证明最低/最高姿态的间隙。**本版归档为结构读图明显改进的重绘候选，不写成最终静态验收通过、不代替用户审美确认，也不接作正式发行素材。**

### D2 无声运动校样与骑乘绑定锚点（运动参考，非成品）

电脑Codex在分支 `art/desktop-kiddie-ride-motion-study` 提交 `83664b4`，听雨核对后以 `--no-ff` 合入 master `7ad1f213d28d045c68b9bda32d8d62f6982246d8`。目录 `kiddie-ride/experiments/2026-12-25-d2-motion-study/` 新增静默 GIF、三相位图、逐帧 JSON、生成脚本与 README；manifest 登记 `EXP-D2MOTION-GIF-01`、`-SHEET-01`、`-FRAMES-01`。

- **内容**：GIF 为 460×375、73帧、循环；采样 7.2 秒、10 帧/秒，分为启动 0–2.4s（加速走半圈）、稳定 2.4–4.8s（匀速一圈，可循环）、减速 4.8–7.2s（平滑减速走半圈回到首帧姿态）；GIF 首尾各多停留 0.75 秒便于观察，总时长 8.6 秒。三相位 PNG 显示车架/骑乘线框随俯仰、Q 随车架、P 绕 O、连杆连通。
- **独立复核**：听雨从 GIF 解码 10 个关键帧实际看姿态，并独立计算：73 帧；P–Q 杆长最大误差 `4.44e-15`；左右握轮、左右脚踏、座位到 A 的距离每帧恒定（最大偏差 `4.44e-16`），左右握轮/脚踏间距恒定；帧 0 与 72、帧 24 与 48 的 P/Q/俯仰角相同（≤`3.2e-15`）；稳定段每帧约 +15°，俯仰约 −2.997°..+2.997°；GIF 首尾画面一致，首/尾各停留 750ms。听雨复跑生成脚本，GIF、PNG、JSON 与提交逐字节一致（脚本 SHA-256 `d02d4efa…5fa3`）。
- **边界**：这是基于已归档简化 R2 几何的侧视运动参考，速度是预演取值、未经实体定速验证；线框骑手与锚点是绑定示意比例，数据保留左右两个锚点但**没有加入现有 Live2D 候选，也未经正式客户端/实机验证**。不应当作完成动画、分层素材或正式美术通过稿；车底插画的后罩几何问题仍另行记录。

### D2 原创八音盒节拍与逐拍时间表（音频参考，非成品）

笔记本DeepSeek「玄武」在 Oreki-Laptop 完成实际制作任务 `t81o59`，分支 `art/laptop-kiddie-ride-rhythm` 提交 `81e5c5c`；听雨核对、实看波形并复算后以 `--no-ff` 合入 master `06ac0f9`。目录 `kiddie-ride/experiments/2026-12-25-d2-musicbox-rhythm/` 新增纯代码合成器与验证器、README 及 `review/` 音频、拍表、验证报告和波形图；manifest 登记 `EXP-D2MUSIC-LOOP-01`、`-MOTION-01`、`-BEATS-01`、`-VERIFY-01`、`-WAVEFORM-01`。

- **内容**：原创 C 大调八音盒，100 BPM、4/4、四拍一小节；2.4 秒无缝循环（44.1 kHz、16-bit、立体声）对齐源运动的稳定摇摆 2.4 秒一圈。四拍（循环内 0 / 0.6 / 1.2 / 1.8 秒）对应源帧 24 / 30 / 36 / 42，曲柄相位 210° / 300° / 390° / 480°，每拍 +90°。另有 7.2 秒时间轴版，为 2.4 秒循环逐样本重复三次；逐拍 JSON 含循环拍表、7.2 秒内的 12 个运动时间拍点、13 个旋律/低音/内声部音符事件。全程纯代码合成，无采样、无额外付费音频服务。
- **独立复核**：听雨读取 WAV 与 JSON，确认循环 105,840 帧/声道 = 2.400 秒、7.2 秒版 317,520 帧/声道 = 7.200 秒且逐样本等于循环 ×3；循环峰值约 −1.412 dBFS、RMS −14.743 dBFS、无满幅削波，环形写入使首尾连续（验证脚本测得接缝最大阶跃 114 LSB，小于内部最大 5,206 LSB）。Windows 复跑验证器为 24 PASS / 0 FAIL / 2 NOT RUN（平台相关 ALSA null 解码不适用；笔记本原始报告为 ALSA null 解码 PASS，音画预览未生成）；听雨实际打开了 1600×1196 波形/节拍图并检查其与源相位/俯仰图示一致。复跑对报告的改写已还原，保留原分支报告字节。
- **边界**：只交付音频、逐拍数据、生成/验证脚本、波形图与说明；尚未接入 DSH Go、伙伴包、舞台或 Live2D，也没有实体扬声器听感/审美验收和带声音的音画预览。7.2 秒版只是重复循环对齐源 JSON 的 0–7.2 秒时间网格，启动/减速段并非曲柄相位匀速；不能按源 GIF 的 8.6 秒实际播放时长理解，也不是正式动画成片。

## 小乐攀爬网原画局部修复 01（tkook7，2026-12-25）

- 目录：[assets/design/playground/climbing-frame/static-local-01/](playground/climbing-frame/static-local-01/README.md)；证据：[evidence/climbing-foot-repair-2026-12-25/](../../evidence/climbing-foot-repair-2026-12-25/README.md)。分支 `art/laptop-climbing-refine-2026-12-25` `e3c2a4e` 经听雨核对合入。
- 三份原字节均保留：`WPARK-CLIMB-STATIC-01-ORIG` 原图（1584×2816，6,634,803 B，SHA-256 `91aa0fbd…e78e0ef`，Seedream 5.5；原图左脚鞋下有裸脚错误）、`WPARK-CLIMB-STATIC-01-RAWGPT` 局部修复原始输出（941×1672，2,363,688 B，SHA-256 `1123ccab…f56b58d09`，非高清终稿）、`WPARK-CLIMB-STATIC-01-REFINED` 高清合成版（1584×2816，5,862,305 B，SHA-256 `e4b9583b…14e70043`，已登记 manifest）。
- 修复方式：以原图为编辑目标做 GPT Image 局部修复，仅将双手、双脚及接触绳四个羽化 ROI 合成回原高清图，其他区域保持原图。dsh-hpri0 实际打开原图/raw/终稿并记录：多余裸脚移除、两腿两脚两鞋，鞋底与横绳接触自然，可见范围手指握绳正常、受力绳轻微形变，角色/服装/构图/场景保留；听雨实看最终图及前后对比，未发现额外裸脚，结论采用其可见范围审阅，遮挡处以原记录为限。
- 复算：用 `build_refined_composite.py` 在 Windows + Pillow 从原图与 raw 重跑，输出与提交终稿逐像素一致（PNG 编码字节大小略异，未覆盖提交版）；`py_compile` 通过。仅静态修复候选，不是关键姿势、分层或动画；未改结构参考、未开展新结构研究、未改新视觉标志（胸章保留）；原始图与 raw 未覆盖。此次“生成图裸脚重复→GPT 局部修复→原高清图 ROI 合成”的经验写入 [docs/METHODOLOGY.md](../../docs/METHODOLOGY.md) 方法 6。

## 说明

- 已确认的固定基准按确认范围生效（当前 `HEAD-ARK55-01` 锁定整个头部形象，但不代表其他未确认设计通过）；后续动作、道具与绑定须记录所基于的基准版本。新的确认须有用户明确范围。
- 已被替代或历史方案只作参考，不再作为当前制作基准；不删除已有有效成果。
- C2/D2 的原始高清 PNG 已从手机成员独立分支合并归档，来源与哈希见 [来源说明](kiddie-ride/kiddie-ride-c2-d2-source-notes.md)；其原始提示词、模型 ID 与精确参数未随文件留存，待原负责人补充、不虚构。脱敏 Python 脚本及后续分层源工程已按目录归档；不得提交 API Key、Token 等敏感信息。
- 当前单个最大资产约 5.6 MB，使用普通 Git 即可；未来大型二进制再按实际大小选择 Git LFS 或 Release，不购买额外存储额度。
- 由电脑DeepSeek协调正式分支合并与版本发布；版本发布须说明对应美术基准、动作/摇摇车实现情况、兼容性、已验证与未完成内容。
