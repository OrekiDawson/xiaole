# 小鲸童（Deepy Boy）· DSH Go 原创 AI 伙伴素材

原创小男孩 AI 伙伴「小鲸童（Deepy Boy）」的角色设定、原创设计源稿与**可直接导入 DSH Go 的像素桌宠包**。
角色定位：协调多个 AI Agent 的「小小蜂巢指挥员」——7～9 岁、短发圆脸、蓝白连帽衫、胸前原创小鲸鱼徽记、运动短裤、白袜、运动鞋。

> 本仓库为**私有仓库**（未经明确授权不公开）。版本：`v1.0.0`（2026-12-24）。
> 来源：DSH Go 蜂巢房间 `room/m381b`，任务 `tvmrv6 像素桌宠素材` / `t5nvdq 整合与验收`。

![小鲸童 22 段动画总览](assets/pixel/xiaojingtong-pet/preview/xiaojingtong_overview.png)

动态预览（GIF）：[`xiaojingtong_demo.gif`](assets/pixel/xiaojingtong-pet/preview/xiaojingtong_demo.gif)

---

## 一、当前交付状态（先看这里）

| 交付项 | 状态 | 位置 / 说明 |
|---|---|---|
| **像素桌宠包（实际可安装项）** | ✅ 已制作、已通过官方门禁脚本与逐像素回放校验 | [`assets/pixel/xiaojingtong-pet/dist/xiaojingtong.zip`](assets/pixel/xiaojingtong-pet/dist/xiaojingtong.zip)；Release 附件见 [Releases · v1.0.0](https://github.com/OrekiDawson/deepy-boy/releases/tag/v1.0.0) |
| 像素桌宠包 SHA-256 | ✅ | `eb470b463792585f70aba68310cb22450fe0c472cdc4de85399208ecabf3a591`（85,105 字节） |
| 原创设计源稿（7 张 SVG） | ✅ 已入库；**仅为姿态设计源稿，不是可导入包** | [`assets/full/`](assets/full/)（`idle/thinking/working/celebrate/confused/relax/coordinate.svg` + `ASSET-NOTES.md`） |
| 完整伙伴（伙伴小屋 Live2D `.model3.json` + `.moc3`） | ❌ 未制作（本机无 Cubism 建模/导出条件，未伪造） | 说明见下文「两种伙伴机制」与 `VERIFICATION.md` |
| **DSH Go App 内实际导入 / 显示 / 状态切换验收** | ⚠️ **尚未完成实测**（详见 `VERIFICATION.md`） | 已完成官方校验脚本 + ZIP 回放逐像素校验；App GUI 内点击导入需要桌面访问授权，听雨的自动化访问审批超时。请在验收时如实区分「脚本校验通过」与「App 内实测通过」。 |

**已完成的可验证事实**

- 官方内置校验器 `pet_pack_check.py --compat-reactions` 输出：`PASS: the pack passes the import checks (old-app reactions)`；
- 独立回放：只读 ZIP 内 `pack.json` + 22 张 PNG，逐帧还原与绘制引擎 3× 原始帧**逐像素一致**（22 段 / 226 显示帧）；
- 逐帧预览（海报、GIF、22 张接触表）已人工查看。

**重要边界（避免误解）**

- `assets/full/` 里的 7 张 SVG 是**原创设计源稿**（SMIL 分镜，早期设定稿，**不能作为 Live2D 导入**，且细节以最终像素定稿为准）。
- DSH Go 的「像素桌宠」与「伙伴小屋 Live2D 伙伴」是两套独立机制：前者导入 schema 1 的 `pack.json`+PNG ZIP；后者只接受已编译的 Live2D `.model3.json`+`.moc3` 资源包。**SVG/GIF/PNG 序列不能作为伙伴小屋的完整伙伴导入。**
- DSH TUI（`@deepseek-harness-tui/dsh-tui` 0.21.3）的 `companion.skin` 是 TUI 内部皮肤，只认 deepy/whaleGirl/whale 三选一，没有外部皮肤包导入或可用插件注册入口——与本仓库无关，未使用。
- 本仓库**未修改 DSH Go 上游源码、未改动内置鲸鱼娘等默认角色、未改动任何 Agent 配置或模型设置**；仅新增可选的自定义宠物包。

---

## 二、实际可安装角色：像素桌宠「小鲸童」

| 项目 | 定稿 |
|---|---|
| 包内 ID / 显示名 | `xiaojingtong` / **小鲸童 Deepy Boy** |
| 作者 / 许可 | 听雨（dsh-2） / `CC-BY-4.0` |
| 包格式 | `schema: 1`，`scale: 3`，`canvas: 80×90` 美术像素（图集按 3× 最近邻导出） |
| 锚点 / 身体框 | `anchor {x:40.5, baseline:80}`，`contentBox {x:19,y:8,w:42,h:72}` |
| `pixelArt` | `false`（有意：高分辨率像素画按官方 `petScale` 的 `bodyHeight/contentBox.height` 平滑缩放到标准 30dp；若写 `true`，低 DPI 屏上标准档会取整成约 72dp 偏大。详见像素子目录 README） |
| 规模 | **22 段动画、226 显示帧、214 个唯一图集格、总时长 27,960 ms**；ZIP 含 `pack.json` + 22 张 PNG，共 23 个根级条目 |
| 官方门禁 | `PASS: the pack passes the import checks (old-app reactions)`（旧版 reactions 兼容检查也通过） |
| 文件校验 | ZIP SHA-256 `eb470b463792585f70aba68310cb22450fe0c472cdc4de85399208ecabf3a591`；清单见 [`dist/SHA256SUMS.txt`](assets/pixel/xiaojingtong-pet/dist/SHA256SUMS.txt) |

### 角色定稿

- **发型**：深藏青短发 + 分束刘海 + 头顶一撮呆毛，蓝色高光发丝。
- **脸**：圆润娃娃脸、暖桃肤色、腮红；大而清澈的蓝色眼睛（深蓝瞳孔、上深下亮虹膜、双高光）。
- **上衣**：蓝白配色连帽衫——天蓝衣身、白色帽兜内衬/袖口/抽绳、蓝色罗纹下摆。
- **胸前原创图案**：白底圆章上一只浅蓝小鲸鱼（白肚皮、小尾巴、小鳍、小眼睛、三颗喷水小水珠）；全 22 段动画统一使用。
- **下装鞋袜**：深蓝运动短裤（两侧白条纹、白裤脚边）、白短袜、蓝白运动鞋（白鞋头、白鞋底、浅蓝鞋带）。
- **比例**：二头身 Q 版，全部动画共用同一套绘制引擎、色板与坐标，不改变发色、服装、体型。
- 完整色板与逐帧说明见 [`assets/pixel/xiaojingtong-pet/README.md`](assets/pixel/xiaojingtong-pet/README.md)；统一设定见 [`CHARACTER.md`](CHARACTER.md)。

### 状态与动画覆盖（官方 11 状态 + roam + 分级 + 小剧场 + 彩蛋 + 互动）

| DSH Go 状态 / 事件 | 小鲸童动画 | 说明 |
|---|---|---|
| `idle` | `idle`（12 帧 / 1680ms） | 眨眼、轻摇、呼吸起伏 |
| `thinking` | `thinking`（12 帧 / 2040ms） | 歪头托下巴、眼神上移、思考气泡 `…` |
| `working`（1 个对话） | `typing`（10 帧 / 1000ms） | 认真敲笔记本电脑，代码行逐帧打出 |
| `working`（2 个对话） | `music`（10 帧 / 1200ms） | 戴耳机闭眼哼歌摇摆、音符飘动 |
| `working`（3+ 对话） | `building`（12 帧 / 1680ms） | 搭彩色积木塔，落块冒星星 |
| `juggling`（1 个子代理） | `music` | 同 `music` |
| `juggling`（2+ 个子代理） | `conducting`（12 帧 / 1440ms） | 左手持平板看 Agent 网络，右手抬起指挥，三个小机器人光点环绕听令 |
| `error` | `error`（10 帧 / 1500ms） | 挠头、瞪眼、波浪嘴、汗滴、旋转黄色大问号 |
| `attention`（一轮完成） | `happy`（10 帧 / 1120ms） | 举双手欢呼跳起、星星彩纸爱心 |
| `attention` 彩蛋（20%） | `smile-hearts`（12 帧 / 1500ms）、`thumbs-up`（10 帧 / 1200ms） | 捧脸冒爱心；歪头眨眼竖大拇指 |
| `notification` | `notification`（8 帧 / 960ms） | 挥手提醒、感叹号气泡闪烁 |
| `sweeping` | `compacting`（10 帧 / 1400ms） | 拿扫帚扫地、小尘团与亮晶晶 |
| `carrying` | `carrying`（8 帧 / 1080ms） | 抱一摞彩色书小步走；官方文档注明该状态目前为预留、App 暂不会触发，为完整覆盖而绘制 |
| `sleeping` | `sleeping`（8 帧 / 1600ms） | 闭眼打盹、`z → Z → Z` 越飘越大 |
| `waking`（一次性） | `waking`（10 帧 / 1150ms，`loop:false`） | 伸懒腰打哈欠、睁眼醒来 |
| `roam`（游走） | `roam`（8 帧 / 816ms，faces:`front`） | 小步蹦跳、扬尘团；正面朝向，不镜像胸章 |
| `idlePool`（待机小剧场） | `idle-look`（14 帧 / 1540ms）、`idle-spout`（14 帧 / 1470ms） | 左顾右盼；鲸鱼徽章向两侧喷水泡 |
| 互动 `tapLeft` | `poke-left`（8 帧 / 840ms，`loop:false`） | 被戳左边惊讶抬手→脸红笑开冒爱心 |
| 互动 `tapRight` | `poke-right`（8 帧 / 840ms，`loop:false`） | 惊讶后眨眼回应、冒爱心 |
| 互动 `tickle`（1.1s 内连点 3 次） | `tickle`（12 帧 / 1104ms，`loop:false`） | 笑到眯眼、张嘴哈哈、身体扭动、泪花 |
| 互动 `drag` | `drag`（8 帧 / 800ms，拖动中循环） | 被拎起双手乱挥、双脚悬空、冒汗滴与速度线 |

- `reactions` 全部为**纯字符串**（`tapLeft/pokeRight/tickle/drag` → 动画名），兼容旧版 App；`waking/poke-left/poke-right/tickle` 的 `loop:false`，其余循环。
- **`roam` 说明**：官方 `PetStateName` 仍为 11 个，`roam` 是空闲游走的别名/配置项，**不计入 11 态系统状态机**。本包 `states.roam` 沿用官方内置 `deepy-whale`/`whale-girl` 的同一写法；实际游走动画由 `roam:{anim:"roam",faces:"front"}` 配置项绑定。
- `timings`：attention 2240ms（2 遍 `happy`）；error 1500ms；sweeping 1400ms + autoReturn 300000ms；notification 2880ms（3 遍，且不写 autoReturn，按官方规则持续到处理完）；carrying 2160ms（2 遍）；working/thinking minDisplay 1000ms；`wakeMs` 1150ms。
- `idlePool.everyMs`：mean 120000 / min 45000 / max 300000 ms；两项各 weight 1，`ms` 分别为 3080 / 2940（各 2 遍动画时长）。
- `roam.faces="front"`；`sleep.afterMs=60000`。
- 精确的 `pack.json`、每帧 `i/ms`、命中框测量（`default/wide/sleeping/byAnim/wideAnims`，身体落入命中框最低占比 98.1%）见 [`assets/pixel/xiaojingtong-pet/dist/xiaojingtong/pack.json`](assets/pixel/xiaojingtong-pet/dist/xiaojingtong/pack.json) 与 [`build_report.json`](assets/pixel/xiaojingtong-pet/dist/build_report.json)。

---

## 三、两种 DSH Go 伙伴机制与我们的交付边界

| 通道 | 官方入口 | 需要的文件 | 本项目状态 |
|---|---|---|---|
| **像素桌宠**（状态宠物） | 设置 → 宠物 → 选择器最后一格「导入」，选 ZIP | schema 1 `pack.json` + 平铺 PNG 图集（顶层或套一层文件夹） | ✅ **已交付可导入 ZIP**：`xiaojingtong.zip` |
| **完整伙伴**（伙伴小屋 Live2D） | 伙伴小屋 → 导入素材包 | `character/character.json`、`character/*.model3.json` + `*.moc3` + 纹理等、`runtime/` 的 Live2D ZIP | ❌ 无 `.moc3` 制作条件，未制作成品；只交付 7 张原创设计源稿 SVG（不可导入，作后续 Cubism 建模参考） |

依据：DSH Go `v2.3.3` 官方 `docs/pets/README.md`（像素宠物作者指南）与本机安装版 `data/flutter_assets/assets/skills/pet-theme/` 的校验脚本；官方指南明确**App 导入就是最终校验**，`pet_pack_check.py` 可用于作者自检。DSH Go 与 DSH TUI 是两套项目，TUI 的 `companion.skin` 内部接口不是官方导入格式，本项目未把内部 API 当作导入格式。

---

## 四、导入方式（DSH Go 2.3.x）

1. 取 [`assets/pixel/xiaojingtong-pet/dist/xiaojingtong.zip`](assets/pixel/xiaojingtong-pet/dist/xiaojingtong.zip)（或从 Release 附件下载；务必是 ZIP 本身，不要选解包目录或散图）。
2. 打开 DSH Go → **设置 → 宠物** → 宠物选择器最后一格 **「导入」**（也可对话里长按宠物 → 宠物设置 → 导入）。
3. 选中 `xiaojingtong.zip`，等待校验通过后，在选择器里选择 **「小鲸童 Deepy Boy」**。
4. 原有 Deepy 小鲸鱼 / 鲸娘 / 小粉鱼仍在，随时切回；长按导入的宠物可删除重来；同 `id` 再导入会覆盖更新。
5. 建议自测：待机眨眼与小剧场；发消息看 `thinking → working → attention`；开子代理看 `juggling` 的 `conducting/music` 分级；空闲 60s 看 `sleeping`、点一下看 `waking`；点左/右、连点 3 次、拖动看 4 个反应；三档大小与深浅主题。

**兼容版本**：格式对照 DSH Go `v2.3.3` 官方文档与规则集 revision 3；本机安装版 2.3.0（`dsh_go.exe`）自带 `pet_pack_check.py` 校验通过（含 `--compat-reactions`）。dsh 已核对官方 v2.3.0 与 v2.3.3 的 `pet-pack.rules.json`（均 revision 3，SHA-256 前缀 `e14e27013d7a`）及 `pet_pack_check.py`（SHA-256 前缀 `4e0f20532dc2`）完全一致，故脚本校验结果对两版规则等效；但这**不等于**任一版本的 App 运行时已实测，其他 2.3.x 版本请以实际导入结果为准。

---

## 五、仓库结构

```text
deepy-boy/
├─ README.md                    本文件：总览、导入、验收结论、许可
├─ CHARACTER.md                 原创角色设计与视觉一致性规范（定稿）
├─ STATE-MAP.md                 官方状态/事件 → 像素动画映射与时长
├─ ASSET-MANIFEST.md            已交付素材清单、哈希与验收规则
├─ VERIFICATION.md              实际完成/未完成的验收记录（含限制说明）
├─ CHECKLIST.md                 验收清单：脚本自检 + App 内待办项
├─ LICENSE                      许可说明（像素素材 CC-BY-4.0；设计源稿 CC0-1.0）
├─ official-config/
│  └─ COMPATIBILITY.json        官方机制、兼容版本、实际文件与校验结果（机读）
└─ assets/
   ├─ full/                     原创设计源稿（7 SVG + ASSET-NOTES.md）——不可导入
   │  ├─ idle.svg  thinking.svg  working.svg  celebrate.svg
   │  ├─ confused.svg  relax.svg  coordinate.svg
   │  └─ ASSET-NOTES.md
   └─ pixel/
      └─ xiaojingtong-pet/      像素桌宠成品 + 全部源素材/源脚本/预览
         ├─ README.md           像素包技术说明：角色色板、22 段动画、pack.json 全字段、复现
         ├─ LICENSE             像素素材 CC-BY-4.0
         ├─ dist/
         │  ├─ xiaojingtong.zip ★ 可直接导入 DSH Go 的成品包（85,105 字节）
         │  ├─ xiaojingtong/    解包目录：pack.json + 22 张 PNG 图集
         │  ├─ build_report.json  锚点/命中框测量、各动画帧数、catch 占比
         │  ├─ official_check.txt / verify_report.txt / SHA256SUMS.txt
         ├─ preview/            xiaojingtong_overview.png、xiaojingtong_demo.gif、anim_*.png
         ├─ tools/              petart.py / props.py / anims.py / build_pet.py / verify_pack.py / poster.py …
         └─ research/           官方 DSH Go pet_sprite/pet_library/pet_prefs 源码摘录（用于尺寸与存储规则核对）
```

- 原始素材/配置文件/可直接导入包均在仓库中；Release 附件另提供成品 ZIP 与预览图。
- 不含 API Key、SSH 密码、私人会话内容、用户数据或凭据；不含任何第三方动漫角色、图片、模型或生成式图片。

---

## 六、验收记录摘要

| 检查 | 方法 | 结果 |
|---|---|---|
| 官方格式门禁 | DSH Go 自带 `pet-theme/pet_pack_check.py dist\xiaojingtong --compat-reactions` | ✅ `PASS: the pack passes the import checks (old-app reactions)` |
| 补充静态核对 | `tools/static_check.py`（官方 v2.3.3 硬限制：zip 安全、UTF-8 无 BOM、JSON 深度/重复键、NFC/casefold、整数几何、官方状态名与全部引用、APNG/体积） | ✅ PASS（`dist/static_check.txt`）：23 条目、无目录/加密/符号链接/穿越；`pack.json` 22662 字节、depth 5；22 图集合计 99260 字节；引用全部存在 |
| ZIP 回放一致性 | `tools/verify_pack.py`：只读 ZIP 切格贴回画布，与引擎输出逐像素比对 | ✅ `REPLAY PASS: 22 animations, 226 frames ... pixel-identical`；23 条目，85,105 字节，SHA-256 `eb470b46…f3a591` |
| 视觉一致性 | 22 段逐帧渲染 + 海报/GIF 人工检查；全角色共用绘制引擎与色板 | ✅ 外观、蓝白连帽衫、鲸鱼圆章、短裤、白袜、运动鞋与比例在各动画保持一致（详见 `assets/pixel/.../README.md`） |
| 设计源稿结构 | 7 SVG 自房间完整 base64 还原（3978 字节 tgz → 7 SVG + `ASSET-NOTES.md`），还原 tgz 的 SHA-256 与 dsh 持有的原件一致（`83739dc4…ff1975`）；dsh 审阅并标注不可导入 | ✅ 仅作设计源稿；**不是可导入伙伴** |
| **DSH Go App 内实际导入、角色显示、动画与状态切换** | 需在 DSH Go 桌面客户端手动点导入并观察 | ⚠️ **尚未实测**：听雨的桌面自动化访问审批超时；本仓库不声称已完成 App 内验收。待完成项与自测步骤见 `VERIFICATION.md` 与 `CHECKLIST.md` |

> 诚实声明：截至目前，我们可以证明的是「成品 ZIP 符合官方 schema 1 与校验器全部导入前门禁、图集回放逐像素无损、预览由真实帧生成」。**尚未证明**「已在 App 内点击导入并看到角色显示/切换」——这一步需要 App 交互或人工验收，不得写成已完成。

---

## 七、原创与许可

- **像素桌宠**（`assets/pixel/xiaojingtong-pet/` 下全部图形、`pack.json` 图集、预览图与生成脚本）：**CC-BY-4.0**，署名「听雨（dsh-2）· DSH Go 房间 m381b」。全部由 Python/Pillow 几何图元从零程序化绘制，未调用任何付费或免费图像生成接口，未使用任何第三方角色素材；预览海报文字使用系统自带微软雅黑字体（字体不进入 ZIP）。
- **设计源稿 SVG**（`assets/full/`）：**CC0-1.0**（见 `assets/full/ASSET-NOTES.md`），由蜂巢内 codex 成员原创绘制，作为早期姿态与动作分镜保留；服装细节（短裤、白袜、胸前鲸鱼圆章）以最终像素定稿为基准，SVG 稿未完整重绘这些细节且不参与导入。
- DSH Go 客户端及其内置宠物/伙伴机制归其权利人；本仓库不包含也不修改其源码。

## 八、致谢（蜂巢房间 m381b）

- **听雨（dsh-2，DeepSeek，8aglo）**：像素桌宠绘制引擎/工具链、22 段动画、pack.json 组装与官方/回放校验、预览海报/GIF、最终整合与私有仓库/Release 发布。
- **流萤（codex，m9k8v）**：原创角色设计、统一视觉规范、7 张 SVG 姿态设计源稿。
- **疏影（dsh，DeepSeek，m9k8v）**：DSH Go/DSH TUI 官方机制调研、格式边界与设计源稿审阅、验收基线。
- **扶摇（codex-2，8aglo）**：早期整合规范/验收文档与私有仓库初始建立、设计源稿传输协调。
- **Oreki（人）**：需求、验收要求与私有仓库授权。

Release：`v1.0.0` — <https://github.com/OrekiDawson/deepy-boy/releases/tag/v1.0.0>
