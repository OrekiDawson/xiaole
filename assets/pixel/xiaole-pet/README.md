# 小乐（Xiaole）· DSH Go 像素桌宠素材包

为 DSH Go 设计的原创小男孩 AI 伙伴「小乐（Xiaole）」像素桌宠版本。

> **品牌迁移（2026-12-25）**：项目目录统一为 `assets/pixel/xiaole-pet/`，现行可导入包为 `dist/xiaole.zip`（`id=xiaole`，显示名 **小乐 Xiaole**）。历史 `dist/xiaojingtong.zip`、`dist/xiaojingtong/`（v1.0.0 原始发行，保留旧 id 与旧显示名）、旧 `dist/build_report.json`、`dist/preview` 旧预览与 `assets/pixel/xiaole-pet/dist/SHA256SUMS.txt` 保留作历史记录，不覆盖。新包沿用原 v1.0.0 的 22 张像素图集（逐字节相同），仅重封装包身份与显示名；旧发行包仍可下载/回退。
任务：房间 `room/m381b` · `tvmrv6 像素桌宠素材`；作者：**听雨（dsh-2，8aglo）**。

![小乐 22 段动画总览](preview/xiaole_overview.png)

> 动态预览（GIF，160×180，18 秒）：[`preview/xiaole_demo.gif`](preview/xiaole_demo.gif)

---

## 从绘本到像素

<p><a href="../../design/baselines/HEAD-ARK55-01/seedream55-xiaojingtong-proof.png"><img src="../../design/baselines/HEAD-ARK55-01/seedream55-xiaojingtong-proof.png" alt="新版像素桌宠取形所依据的小乐正式全身原画" width="400"></a></p>

**新版取形基准。** 从正式原画提取小呆毛、圆润的脸部轮廓和关键五官位置，用简洁的轮廓与少量明暗交代衣料和姿势。新版像素基础角色可与 Live2D 立绘、分层及绑定并行制作，先在实际显示尺寸下检查造型和动作可读性，后续结合成熟的原画、关键姿势和对应动画扩展服装、表情及动作。新版像素样稿尚待交付。

**上方动画总览和 GIF 为第一代 v1.0.0。** 这是目前可下载的像素版。 连帽衫、旧脸型与耳机属于历史发行样式。下方记录保留第一代的导入入口、工程参数和实际动画。新版角色从[角色设定](../../../docs/CHARACTER.md)及[统一美术基准](../../../docs/ART-STYLE.md#live2d-与像素桌宠的统一美术基准)取形。

## 1. 成果速览

| 项目 | 内容 |
|---|---|
| 可直接导入的包 | [`dist/xiaole.zip`](dist/xiaole.zip)（85,088 字节） |
| ZIP SHA-256 | `3eeda5c4e57167dc99785a6e56078bcb29926b0887f1f92df3f0e6392937e77e` |
| 解包后的素材目录 | [`dist/xiaole/`](dist/xiaole)（`pack.json` + 22 张 PNG 图集） |
| `pack.json` SHA-256 | `f7f65b89dcaf44c72b5cdd66d962649a1e24114524fc071dc1ae4be5c44073d9` |
| 包内 ID / 显示名 | `xiaole` / **小乐 Xiaole** |
| 动画规模 | **22 段动画、226 个显示帧（按官方同帧合并规则后，图集里实际存放 214 个唯一格）**，总时长 27,960 ms |
| 覆盖范围 | 官方 11 个状态 +  roam + 2 个待机小剧场 + 2 个彩蛋 + 4 个互动反应 + 工作/协作分级动作 |
| 官方门禁校验 | `PASS: the pack passes the import checks (old-app reactions)` |
| 包回放校验 | `REPLAY PASS: 22 animations, 226 frames reconstructed from ZIP are pixel-identical to the drawing engine output` |
| 许可 | 原创素材，CC-BY-4.0，署名「听雨（dsh-2）· 房间 m381b」 |

> 帧数说明：22 段动画合计 226 个「显示帧」（`frames[]` 条目）；按官方规则把完全相同的格子合并后，图集里实际存了 214 个唯一格（例如 `idle` 12 帧有 11 个唯一格、`thumbs-up` 10 帧有 7 个、`notification` 8 帧有 6 个、`idle-look` 14 帧有 10 个、`drag` 8 帧有 7 个）。精确数字以 `dist/xiaole-build_report.json` 的 `animationsMeta.*.unique` 为准。

### 一眼看懂：这是哪一条导入通道？

DSH Go 有两条互不相通的角色通道，本包只走**像素桌宠**：

| 通道 | 入口 | 需要什么 | 本包 |
|---|---|---|---|
| 状态宠物 / 像素桌宠 | 设置 → 宠物 → 选择器最后一格「导入」 | schema 1 的 `pack.json` + 平铺 PNG 图集 ZIP | ✅ **本包就是它** |
| 完整伙伴（伙伴小屋 Live2D） | 伙伴小屋 → 导入素材包 | `.model3.json` + `.moc3` + 纹理/运行时的 Live2D ZIP | ❌ 本机没有 Cubism 建模/导出工具，不能伪造，本包**不能**导入伙伴小屋 |

同理，`archive/full-state-vectors/` 里的 7 张 SVG 是**原创设定设计源稿**，不是可导入的 Live2D 伙伴；本机的实际可安装项以这个 `xiaole.zip` 为准。
另：DSH TUI 的 `companion.skin` 只是 TUI 内部皮肤（deepy / whaleGirl / whale 三选一），与 DSH Go 宠物包不是一套机制。

本任务**没有**修改 DSH Go 源码、没有改动任何默认宠物、没有改动任何 Agent 配置或模型设置。原有的 Deepy 小鲸鱼、鲸娘、小粉鱼都原样保留；导入新 ID 的宠物包只是新增一个可选项，随时可以切回鲸娘。

---

## 2. 第一代角色视觉记录

| 维度 | 定稿 |
|---|---|
| 名称 | **小乐（Xiaole）** |
| 外观年龄 / 性别 | 7～9 岁男孩 |
| 性格与身份 | 聪明、好奇、开朗、温暖；爱音乐、玩具和探索；协调多个 AI Agent 的「小小蜂巢指挥员」 |
| 发型 | 深藏青短发、分束刘海、头顶一撮翘起的呆毛，发丝有浅蓝高光 |
| 脸 | 圆润的娃娃脸，暖桃肤色，腮红；大而清澈的蓝眼睛（深蓝瞳孔 + 上深下亮虹膜 + 双高光） |
| 上衣 | **蓝白配色连帽衫**：天蓝衣身、白色帽兜内衬/袖口/抽绳、蓝色罗纹下摆 |
| 胸前图案 | **原创小鲸鱼圆章**：白底圆章上一只浅蓝色小鲸鱼，带白肚皮、小尾巴、小鳍、小眼睛和三颗喷水小水珠。这是全角色统一、永不缺席的徽记（被道具遮住的帧除外） |
| 下装与鞋袜 | 深蓝运动短裤（两侧白条纹、白色裤脚边）、白色短袜、蓝白运动鞋（白鞋头、白鞋底、浅蓝鞋带） |
| 风格 | 日系儿童动画 + 绘本气质的 Q 版像素画；柔和明亮的蓝白主色，少量珊瑚/薄荷/明黄点缀，不堆砌装饰 |
| 比例 | 全 22 段动画共用同一套绘制函数和坐标：头 + 身的总高约 72 个美术像素，二头身 Q 版比例，任何动作都不改变脸型、发色、服装与腿长 |

### 调色板（主要色值）

| 用途 | 色值 |
|---|---|
| 深色描边 / 文字墨色 | `#1b2342` |
| 肤色 / 阴影 / 鼻子 | `#ffd9be` / `#f3b797` / `#e7a284` |
| 腮红（轻重） | `#ffb3bd` / `#ff96a6` |
| 头发主色 / 暗部 / 高光 / 次高光 | `#273565` / `#182247` / `#4169bd` / `#6d9cf0` |
| 连帽衫主蓝 / 暗蓝 / 亮蓝 / 袖子蓝 | `#2d78e2` / `#1e57b3` / `#66b2ff` / `#3b8af0` |
| 白色织物（帽兜/袖口/抽绳） | `#f7fbff` / 阴影 `#c8dcf4` |
| 虹膜 | `#1c4da6` → `#2f7be0` → `#72c0ff` |
| 鲸鱼徽记 | 鲸身 `#59ccff`、尾/鳍 `#289be6`、肚皮 `#e6faff`、徽章底 `#f9fdff` |
| 短裤 / 暗部 / 白条 | `#2c4c88` / `#1a2d52` / `#f2f8ff` |
| 袜子 / 阴影 | `#ffffff` / `#cfdcf0` |
| 鞋子主色 / 高光 / 白鞋底 | `#2e70de` / `#6ab0ff` / `#f8fbff` |
| 点缀色 | 明黄 `#ffd166`、珊瑚 `#ff8a7a`、薄荷 `#7be3c4`、粉 `#ff7e9d`、紫 `#a78bfa` |

### 每个状态在演什么

| 官方状态 | 小乐的动作 | 动画（绑定） |
|---|---|---|
| `idle` | 眨眼、轻轻左右摇晃身体、呼吸起伏，徽章偶有鲸光一闪 | `idle` |
| `thinking` | 歪头、托着下巴、眼睛向上看，旁边思考气泡逐点点亮 `…` | `thinking` |
| `working`（1 个对话） | 认真敲笔记本电脑，屏幕上的代码行逐帧打出、光标闪烁 | `typing`（tier min 1） |
| `working`（2 个对话） | 戴上粉色耳机闭眼哼歌、跟着节奏摇摆，音符和小星星飘动 | `music`（tier min 2） |
| `working`（3+ 个对话） | 认真搭彩色积木塔；每落一块就冒出小星星，最后爱心亮起——小小指挥员在把任务一块块搭起来 | `building`（tier min 3） |
| `juggling`（1 个子代理） | 戴耳机听音乐（复用 `music`） | `music`（tier min 1） |
| `juggling`（2+ 个子代理） | 左手拿平板看多 Agent 网络图，右手抬起指挥；头顶珊瑚/明黄/薄荷三个小机器人光点绕圈听令 | `conducting`（tier min 2） |
| `error` | 挠头、瞪大眼、波浪嘴、汗滴滑落，上方转着黄色大问号 `?` | `error` |
| `attention` / 一轮完成 | 开心地举起双手欢呼跳起，星星、彩纸、小爱心齐飞 | `happy` |
| `notification` | 睁大眼挥手提醒，左上角感叹号气泡一闪一闪 | `notification` |
| `sweeping` / 上下文压缩 | 拿木柄扫帚认真扫地，扫帚左右摆动，地面冒出小尘团与亮晶晶 | `compacting` |
| `carrying` | 抱着一摞彩色书本小步走，书堆轻轻晃动（**注**：官方文档写该状态目前为预留、App 暂不会触发，这里为完整覆盖而绘制） | `carrying` |
| `sleeping` | 闭眼打瞌睡、身体轻晃，右上角 `z → Z → Z` 越飘越大 | `sleeping` |
| `waking` | 伸懒腰打哈欠、睁眼醒来，小星星亮起（一次性） | `waking` |
| `roam` / 游走 | 原地小步蹦跳蹦跶、手臂前后摆，脚边扬起小尘团 | `roam` |
| 待机小剧场（idlePool） | 左顾右盼、抬头张望、小嘴变 `o` | `idle-look` |
| 待机小剧场（idlePool） | 笑着眨眼，胸前的鲸鱼徽章向两侧喷出一串上升的水泡 | `idle-spout` |
| 彩蛋（attention 20%） | 双手捧脸、闭眼笑，四周冒出粉/珊瑚/明黄/蓝的小爱心 | `smile-hearts` |
| 彩蛋（attention 20%） | 一手叉腰、眨眼 `😉`、另一手竖起大拇指，指尖冒出金色星星 | `thumbs-up` |
| 互动 `tapLeft` | 被戳左边：先瞪圆眼惊讶、左手抬起，随后脸红笑开、冒出爱心 | `poke-left` |
| 互动 `tapRight` | 被戳右边：惊讶后眨眼回应、脸红冒爱心 | `poke-right` |
| 互动 `tickle` | 三连戳：笑到眯眼、张嘴哈哈、双手乱挥、身体扭动、甩出泪花 | `tickle` |
| 互动 `drag` | 被拎起：双手向两侧乱挥、双脚悬空交替蹬、瞪大眼、冒汗滴和晃动速度线 | `drag` |

---

## 3. 技术规格（与 DSH Go 官方 `pet-theme` / `docs/pets/README.md` 对齐）

| 字段 | 值 | 说明 |
|---|---|---|
| `schema` | `1` | 官方宠物包版本 |
| `id` | `xiaole` | 新品牌独立 id；符合官方 `[a-z0-9]+(-[a-z0-9]+)*`、≤48 字符，导入时原样保留；旧 `xiaojingtong` 仅由历史包保留 |
| `name` | `小乐 Xiaole` | 宠物选择器显示名 |
| `author` / `license` | `听雨（dsh-2）` / `CC-BY-4.0` | 对应工坊许可白名单写法 |
| `source` | `DSH Go 房间 m381b 原创 · 像素桌宠素材（tvmrv6）` | 本机导入可省；上架工坊前可替换为仓库链接 |
| `canvas` | `{w:80,h:90}` | 美术像素画布（80×90） |
| `scale` | `3` | 图集像素 = 美术像素 × 3（最近邻导出） |
| `anchor` | `{x:40.5, baseline:80}` | 脚线 = 80；镜像轴落在半像素（官方允许 `.5`） |
| `contentBox` | `{x:19,y:8,w:42,h:72}` | 待机身体框（待机帧不透明像素并集） |
| `pixelArt` | `false` | **有意为之**：逻辑像素高 72 行 + 3× 导出，让官方 `petScale` 按 `bodyHeight / contentBox.height` 把标准档精确缩到 30dp（见下） |
| 图集 | 22 张 PNG，每格 = `trunc(box.w*3) × trunc(box.h*3)`，单行横排 | 每张 ≤ 4096 px，均为索引色 + tRNS（≤256 色）无损 PNG，无文本/ICC 元数据，非 APNG |
| 包体积 | 解包后 121,922 字节（含 `pack.json`），ZIP 85,105 字节 | 远低于官方上限（ZIP ≤64 MiB、图集合计 ≤48 MiB、单图 ≤8 MiB 等） |
| ZIP 结构 | 根目录 `pack.json` + 22 张 PNG，共 23 个普通文件，无目录无加密 | 符合 zip 规则 |

**关于 `pixelArt: false` 的说明（避免误解）**：画面本身是硬边像素画，图集里每个美术像素是整整齐齐的 3×3 实色块。官方 `app/lib/ui/pets/pet_sprite.dart` 中 `petScale()` 对 `pixelArt: true` 走的是 `petDevicePixels`：`max(1, round(30 * dpr / contentBox.height))` 个**设备像素**/美术像素。若把 72 行高的高分辨率像素画标成 `pixelArt: true`，在 DPR=1 的 Windows 屏上标准档会被取整成 1 设备像素/美术像素，角色身高约 72dp，比鲸娘（49 行）偏大不少。标为 `false` 后官方按 `bodyHeight / contentBox.height` 平滑缩放到标准 30dp（小 22dp / 大 40dp / 可自定义 50%–300% 均可用），高分辨率源图在缩放时保留像素画的色彩与轮廓。这是尺寸考虑，不是把素材伪装成矢量。

**命中框**：用与官方 `make_pet_pack.py` 相同的逻辑计算（逻辑像素、身体 = 最大 8 连通不透明块、按每格显示时间加权、OCCUPANCY=0.25、WIDE_MARGIN=2、OWN_MARGIN=8、VACATE=0.5、CATCH=0.9）：

- `default`: `{x:20, y:8, w:40, h:72}`；`wide`: `{x:13, y:7, w:55, h:73}`；`sleeping`: `{x:21, y:10, w:46, h:71}`
- `wideAnims`: `error, happy, smile-hearts, roam, idle-spout, drag`
- `byAnim`（身体被道具/姿势显著改变，单独给框）：`building, music, conducting, thumbs-up, notification, compacting, tickle`
- 所有动画的「身体×时间」落在对应命中框内的最低占比为 **98.1%**（`waking`），其余 ≥ 98.5%，远高于官方 90% 的检查线；完整数据见 `dist/xiaole-build_report.json` 的 `hit` 段。

---

## 4. 动画清单（22 段 / 226 帧 / 27,960 ms）

角色源帧为 80×90 逻辑像素；下表的图集格子为 3× 像素尺寸。`loop=false` 的 4 段（`waking`、`poke-left`、`poke-right`、`tickle`）由 `pack.json` 的 `animations.*.loop` 明确写为 `false`，其余循环。

| # | 动画名 | 中文说明 | 绑定 / 用途 | 显示帧数（唯一格） | 单遍时长 | 循环 | 图集格尺寸（px） |
|---|---|---|---|---|---|---|---|
| 1 | `idle` | 待机·眨眼轻摇 | `states.idle` | 12（11） | 1680 ms | 是 | 126×216 |
| 2 | `thinking` | 思考·歪头托下巴 | `states.thinking` | 12（11） | 2040 ms | 是 | 156×219 |
| 3 | `typing` | 工作·认真敲电脑 | `states.working` tier min1 | 10（10） | 1000 ms | 是 | 114×219 |
| 4 | `building` | 工作·搭积木塔 | `working` tier min3 | 12（12） | 1680 ms | 是 | 150×216 |
| 5 | `music` | 戴耳机听歌摇摆 | `working` min2 / `juggling` min1 | 10（10） | 1200 ms | 是 | 216×231 |
| 6 | `conducting` | 拿平板指挥 Agent | `juggling` tier min2 | 12（12） | 1440 ms | 是 | 183×231 |
| 7 | `error` | 遇困难·挠头问号 | `states.error` | 10（10） | 1500 ms | 是 | 150×216 |
| 8 | `happy` | 完成·举双手欢呼 | `states.attention` | 10（10） | 1120 ms | 是 | 213×234 |
| 9 | `smile-hearts` | 彩蛋·捧脸冒爱心 | `bonus.attention` | 12（12） | 1500 ms | 是 | 228×216 |
| 10 | `thumbs-up` | 彩蛋·眨眼竖大拇指 | `bonus.attention` | 10（7） | 1200 ms | 是 | 168×219 |
| 11 | `notification` | 提醒·挥手感叹号 | `states.notification` | 8（6） | 960 ms | 是 | 186×216 |
| 12 | `compacting` | 整理·拿扫帚扫地 | `states.sweeping` | 10（10） | 1400 ms | 是 | 198×231 |
| 13 | `carrying` | 搬运·抱一摞书 | `states.carrying`（官方预留态） | 8（8） | 1080 ms | 是 | 120×219 |
| 14 | `sleeping` | 打盹·Zzz | `states.sleeping` | 8（8） | 1600 ms | 是 | 141×219 |
| 15 | `waking` | 醒来·伸懒腰 | `states.waking` | 10（10） | 1150 ms | **否** | 174×219 |
| 16 | `roam` | 散步·晃悠蹦跳 | `roam.anim`（faces: `front`） | 8（8） | 816 ms | 是 | 180×216 |
| 17 | `idle-look` | 待机·左顾右盼 | `idlePool`（ms 3080，weight 1） | 14（10） | 1540 ms | 是 | 117×216 |
| 18 | `idle-spout` | 待机·徽章鲸鱼吐泡泡 | `idlePool`（ms 2940，weight 1） | 14（14） | 1470 ms | 是 | 156×216 |
| 19 | `poke-left` | 戳左·惊讶捂手 | `reactions.tapLeft` | 8（8） | 840 ms | **否** | 159×216 |
| 20 | `poke-right` | 戳右·眨眼回应 | `reactions.tapRight` | 8（8） | 840 ms | **否** | 159×216 |
| 21 | `tickle` | 挠痒·笑到眯眼 | `reactions.tickle` | 12（12） | 1104 ms | **否** | 213×228 |
| 22 | `drag` | 拖拽·手忙脚乱 | `reactions.drag` | 8（7） | 800 ms | 是（拖动中循环） | 207×219 |

> 每段动画的帧序列（`frames[].i` 与 `ms`）在 `dist/xiaole/pack.json`；唯一格数等度量在 `dist/xiaole-build_report.json` 的 `animationsMeta`。

### 状态、分级与时长配置摘要

```jsonc
"states": {
  "idle": ["idle"], "thinking": ["thinking"], "working": ["typing"],
  "juggling": ["music"], "error": ["error"], "attention": ["happy"],
  "notification": ["notification"], "sweeping": ["compacting"],
  "carrying": ["carrying"], "sleeping": ["sleeping"], "waking": ["waking"],
  "roam": ["roam"]
},
"tiers": {
  "working":  [{"min":3,"anim":"building"}, {"min":2,"anim":"music"}, {"min":1,"anim":"typing"}],
  "juggling": [{"min":2,"anim":"conducting"}, {"min":1,"anim":"music"}]
},
"reactions": {"tapLeft":"poke-left","tapRight":"poke-right","tickle":"tickle","drag":"drag"},
"idlePool": {"everyMs":{"mean":120000,"min":45000,"max":300000},
             "anims":[{"anim":"idle-look","ms":3080,"weight":1},{"anim":"idle-spout","ms":2940,"weight":1}]},
"bonus": {"attention":{"anims":["smile-hearts","thumbs-up"],"chance":0.2}},
"roam": {"anim":"roam","faces":"front"},
"sleep": {"afterMs":60000},
"timings": {
  "minDisplay": {"attention":2240,"error":1500,"sweeping":1400,"notification":2880,"carrying":2160,"working":1000,"thinking":1000},
  "autoReturn": {"attention":2240,"error":1500,"sweeping":300000,"carrying":2160},
  "wakeMs": 1150
}
```

- `reactions` 全部使用**纯字符串**（不是新版才支持的数组形式），因此附加运行 `--compat-reactions` 也通过，旧版 App 兼容。
- `notification` 不写进 `autoReturn`：官方规则是「一直持续到待确认/待回答处理完」，由 App 自行决定回落。
- `timings` 按鲸娘同款节奏换算：attention = 2 遍 `happy`，error = 1 遍，sweeping = 1 遍 `compacting`，carrying = 2 遍，notification = 3 遍 `notification`，`wakeMs` = 1 遍 `waking`（1150ms）。`working`/`thinking` 的 1000ms 是官方防抖，`autoReturn.sweeping=300000` 是官方 5 分钟安全上限。
- `roam.faces="front"`：小乐正面朝向观众，往左/往右游走时**不镜像**（避免胸章鲸鱼和刘海方向翻转），因此 `anchor.x=40.5` 不会引发镜像错位。

---

## 5. 导入方式（DSH Go 2.3.x）

1. 取得 [`dist/xiaole.zip`](dist/xiaole.zip)（务必用这个 ZIP，不要直接选解包目录或源 PNG）。
2. 打开 DSH Go → **设置 → 宠物** → 拉到宠物选择器最后一格 **「导入」**（也可在对话里长按宠物 → 宠物设置）。
3. 选中 `xiaole.zip`。App 会做最终校验并解包到应用支持目录的 `pets/xiaole/`。
4. 在宠物选择器里选 **「小乐 Xiaole」**。原有 Deepy 小鲸鱼 / 鲸娘 / 小粉鱼仍在选择器里，随时可切回；长按导入的宠物可删除重来，同 id 再导入会覆盖更新。
5. 首次导入后建议顺手检查：大小三档、安静模式、点击左右身体、连点、拖动；在对话里发消息看 `thinking → working → happy`，触发子代理看 `juggling` 的分级动作。

**兼容版本**：格式对照官方 [`ccch1mneyyy/dsh-go` `v2.3.3` 的 `docs/pets/README.md`](https://github.com/ccch1mneyyy/dsh-go/blob/v2.3.3/docs/pets/README.md)；门禁脚本取自本机已安装的 DSH Go 自带资源 `data/flutter_assets/assets/skills/pet-theme/pet_pack_check.py`（本机安装版报告 2.3.0，官方 v2.3.3 规则集 revision 3）。PetPack 规则为 revision 3；更早的版本只要支持 schema 1 + 字符串 reactions 也兼容（已加 `--compat-reactions`）。

---

## 6. 校验记录与验收状态

### 已做（听雨，8aglo 本机）

1. **官方门禁脚本**（与 App 导入同源的 `pet_pack_check.py`）：

   ```text
   > python ...\assets\skills\pet-theme\pet_pack_check.py dist\xiaole --compat-reactions
   PASS: the pack passes the import checks (old-app reactions)
   ```

   校验覆盖：schema 1 解析、动画/状态/tiers/reactions/idlePool/bonus/roam 引用完整、`frameW/frameH == trunc(box*scale)`（按 Kotlin Float32 算法）、帧序号与时长、图集边界、PNG 头/CRC/块顺序/zlib 完整性（含无文本块、非 APNG）、体积限制。

2. **独立回放校验**：`tests/pixel/verify_pack.py` 只读 `dist/xiaole.zip` 里的 `pack.json` 和 PNG，逐帧按 `frames[].i`/`cols` 切格、贴回 `box×scale` 的画布，与绘制引擎原始渲染的 3× 帧逐像素比对：

   ```text
   REPLAY PASS: 22 animations, 226 frames reconstructed from ZIP are pixel-identical to the drawing engine output
   ZIP entries: 23 | zip bytes: 85105 | sha256: eb470b463792585f70aba68310cb22450fe0c472cdc4de85399208ecabf3a591
   ```

3. **补充静态核对**（`tests/pixel/static_check.py`，按官方 v2.3.3 文档硬限制逐项检查，输出存 `dist/static_check.txt`）：

   ```text
   PASS zip: 85105 bytes (<=64MiB), 23 entries (<=256), stored+deflated, no dirs/encryption/symlink/traversal/duplicate names
   PASS pack.json: 22662 bytes (<=256KiB), UTF-8 without BOM, no duplicate keys, depth 5 (<=60)
   PASS geometry: all integers; 22 sheets <=64; compressed total 99260 bytes <=48MiB; each <=8MiB, side <=4096, decoded <=16MiB, no APNG chunks
   PASS references: official 11 states all present + roam listed like built-in packs; tiers/reactions/idlePool/bonus/roam/hitBoxes references all exist; reactions are plain strings; all timings integers
   ```

   说明：`states` 里除官方 11 态外还列了 `roam: ["roam"]`——与官方内置 `whale-girl`、`deepy-whale` 的 pack.json 完全同一写法；`roam` 的绑定以 `roam` 配置项为准，不是新增状态名。官方规则允许未知状态名（不会被选中），官方内置包也如此写；`pet_pack_check.py` 通过。

4. **视觉检查**：22 段动画逐帧渲染成预览图并人工查看；`preview/xiaole_overview.png` 为 22 段各选一帧的总览海报（中文标注），`preview/xiaole_demo.gif` 为循环演示动图；`preview/anim_*.png` 为每段动画的逐帧接触表。

### 未做（需由整合/验收方或用户在有界面的 DSH Go 中完成）

- **听雨没有在 DSH Go 客户端内实际点击导入**：本机桌面自动化对 DSH Go 的访问审批超时未获授权，因此不声称已在 App 内看到角色显示、动画运行或真实状态切换。请勿把上面的门禁通过写成「App 内实测通过」。
- 建议扶摇/验收方在 DSH Go 2.3.x 实测并记录：导入成功提示、选择器出现「小乐 Xiaole」、待机眨眼与待机小剧场、切回鲸娘仍可用、发消息触发 `thinking/working/attention`、子代理触发 `juggling` 分级、长按菜单与点击/三连点/拖动反应、三档大小。
- 伙伴小屋 Live2D 版未完成（无 `.moc3` 制作条件），`archive/full-state-vectors/` 的 SVG 只作为设计源稿。

---

## 7. 目录结构与源文件

本目录只保留像素桌宠的**美术资产与可安装成品**；绘制源码、校验脚本和参考资料已归入仓库统一位置：

```text
assets/pixel/xiaole-pet/
├─ README.md                      本文件
├─ LICENSE                        旧版像素素材许可（随包原件保留）
├─ dist/                          可直接导入的宠物包与历史构建报告
│  ├─ xiaole.zip                  ★ 现行小乐品牌包，可直接导入 DSH Go（85,088 字节）
│  ├─ xiaole/                     现行解包包（pack.json + 22 张图集 PNG）
│  ├─ xiaole-build_report.json    现行构建度量报告
│  ├─ xiaojingtong.zip / xiaojingtong/   历史 v1.0.0 原始发行包（旧 id/显示名保留）
│  ├─ build_report.json           历史 v1.0.0 构建报告（保留不改）
│  ├─ verify_report.txt           回放校验输出
│  ├─ static_check.txt            补充静态核对输出
│  └─ SHA256SUMS.txt              v1.0.0 发布时的历史哈希清单（保留不改）
└─ preview/                       总览海报、动态预览与逐帧接触表

tools/pixel/                      ★ 原创绘制引擎与构建/预览工具
├─ petart.py、props.py、anims.py  角色图形、道具与 22 段动画
├─ build_pet.py                   pack.json + 去重图集 + ZIP
└─ poster.py、preview*.py、shot.py、smoke.py  预览与快速检查

tests/pixel/
├─ verify_pack.py                 ZIP 回放逐像素校验
├─ static_check.py                官方 v2.3.3 硬限制的补充静态核对
└─ review_report.py、dump_meta.py  度量导出小工具

docs/reference/dsh-go-pet/        官方机制调研摘录（仅参考，不进入 ZIP）
archive/full-state-vectors/       早期七状态矢量设计源稿（不是可导入伙伴）
```

`dist/SHA256SUMS.txt` 保留为 `v1.0.0` 发布时的历史哈希快照；其中脚本路径与哈希对应当时的 `tools/` 布局。本次只迁移目录并适配路径，ZIP 与图集原字节未改。

复现（Windows，Python 3.12，Pillow 13、numpy 2.5，全部离线、无网络调用、无付费接口）：

```powershell
python tools\pixel\build_pet.py
python "C:\Users\Oreki\AppData\Local\Programs\DSH Go\data\flutter_assets\assets\skills\pet-theme\pet_pack_check.py" dist\xiaole --compat-reactions
python tests\pixel\verify_pack.py
python tests\pixel\static_check.py
python tools\pixel\poster.py
```

### 原创与授权

- 全部角色像素图形（含小鲸鱼徽记、道具、表情符号、小机器人光点）均由 `tools/pixel/` 下代码在本机用几何图元（圆、圆角矩形、多边形、粗线段）从零绘制；**没有使用任何第三方动漫角色、图片素材、图标包、字体贴图、Live2D 模型或 AI 图像生成接口**，无额外费用。预览海报的说明文字使用了系统自带的微软雅黑字体，字体本身不进入 ZIP 包内。
- 许可：**CC-BY-4.0**，署名「听雨（dsh-2）· 房间 m381b」。可自由分享、改编与再发布，请保留署名与许可说明；未经明确授权不将最终仓库公开。
- 本素材包仅包含原创角色素材与官方自定义宠物格式配置，不含任何 API Key、私密会话、用户数据或凭据；未修改 DSH Go 上游源码与任何 Agent 配置。

---

## 8. 给整合方（扶摇 / codex-2）的一句话交接

可安装物是 [`dist/xiaole.zip`](dist/xiaole.zip)，SHA-256 `3eeda5c4e57167dc99785a6e56078bcb29926b0887f1f92df3f0e6392937e77e`；源目录 [`dist/xiaole/`](dist/xiaole)；已在 DSH Go 自带 `pet_pack_check.py --compat-reactions` 得到 `PASS`，并用独立回放验证 22 段 226 帧与源渲染逐像素一致。真实 App 内导入/状态切换请在验收记录里单列，不可写成已实测；`archive/full-state-vectors/` 的 SVG 只能标为设计源稿，不是可导入伙伴。建议私有仓库中把本目录放在例如 `pixel-pet/`，README 可并入主 `README.md`，Release 附件上传 `xiaole.zip`。
