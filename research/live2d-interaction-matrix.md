# DSH Go 伙伴小屋 v2.3.3：兼容、真实互动矩阵与操作级验收（增补）

> 技术研究：疏影（dsh） · 2026-12-25
> 沿用 [live2d-stage-validation.md](live2d-stage-validation.md) 与 [official-dsh-go-notes.md](official-dsh-go-notes.md)；本文只增补“v2.3.3 兼容 / 可真实触发的互动 / 作者配置免联网适配 / 可见失败 detail / 手机验收步骤”。
> 依据：`v2.3.3` 源码与文档；`v2.3.0` 的 `stage.js`（113,358 字节，SHA-256 `b71f6ef415d7…`）、`float.js`（5,660 字节，`1efedddcc0a4…`）、`docs/live2d/README.md` 与 `v2.3.3` 逐字节相同。当前没有可运行的小鲸童 Live2D 包，**以下验收项均待执行**。
> 本文没有读取或操作被工具限制的 DSH Go 自身界面；所有结论来自源码/文档，实际界面观察需由持有 GUI 的人完成。

## 0. 先说结论

1. **模型要求**：`character/` 里必须有 `.model3.json` + `.moc3` + 贴图（可选表情/动作）；moc 枚举 1–6，运行库为 **Cubism Web Framework 5-r.5 + Core 6.0.1**。像素桌宠包不能进伙伴小屋。
2. **真实可自动触发（不需要模型动作文件）**：眨眼、呼吸、目光/头/身体跟随、`idle/listening/thinking/speaking/sleeping` mood、默认情绪脸、说话口型、待机小动作、头部拖动摸头、按住抱抱、头/脸/身体/腿点按、1.1 秒三连戳、双指缩放、设备倾斜/摇晃。**模型需要提供 18 个标准参数和相应变形**（§2、§4）。
3. **模型自带动作/表情**（`.motion3.json` / `.exp3.json`）只在被触发时播：用户在“动作和表情”点“试一下”、AI 回复写 `[表情:…]` / `[动作:…]`、或 `character.json` 把官方情绪/动作名映射到它们。它们**不会**因为宿主工具在“工作/出错/子代理运行”而自动播放。
4. `idle→calm`、`thinking→confused/tilt` 等 11 个桌宠状态映射只存在于 **App 外悬浮伙伴**，且只认 `character.json`/adapter 里显式写出的情绪/动作；**不是伙伴小屋的行为**。
5. **免联网验收**：关闭“导入新模型时自动适配”只是第二道保险；第一道是给全作者配置（18 参数/核心参数、`zones`、`emotions`、无尾参数、必要时带指纹正确的 `adapter.json`），使 `companionAdaptWanted(probe)` 为空。满足时不会弹适配卡、不会发请求。
6. 切回鲸鱼娘是官方多角色货架：新包只是设为当前，鲸娘仍保留并可切回；**验收时不要先移除用户现用素材**。失败 detail 见 §5；导入失败在“已加载健康角色”的当前阶段可能没有明显可见提示（源码观察，需实机确认，不要只看有没有弹窗）。

## 1. 版本、手机与既有运行库

| 项 | 事实 | 依据 |
|---|---|---|
| 手机 App（m9k8v） | `2.3.3+12231739`，Android 16 | 本机诊断快照 2026-12-24 |
| 既有伙伴运行库 | 手机已有默认伙伴 `whale-girl`（示例截图可见、状态文件 `companionId=whale-girl`）；导入 `character/` 包不需要再带 runtime | 本机 `~/.dsh/companion/state.json`、用户截图 |
| 另一台桌面（Oreki-Desktop） | DSH Go 2.3.0 可用；其 `stage.js/float.js` 与 2.3.3 内容相同，运行库文档同为 5-r.5/Core 6.0.1 | 源码对比 v2.3.0 vs v2.3.3；实际 2.3.0 仍需真机导入验证 |
| 模型格式 | moc3 枚举 1–6；Cubism 2 `.moc`/`model.json` 拒收；moc 太新会报具体版本 | [docs/live2d §1](https://github.com/ccch1mneyyy/dsh-go/blob/v2.3.3/docs/live2d/README.md) |
| 本地包限制 | 解压后 ≤400 MB、≤4000 文件；`character/` 白名单扩展；无 runtime 时用既有 runtime；app 在缺 runtime 且自带包存在时可能先补自带包再装（源码 `_installFrom`） | [companion_pack.dart](https://github.com/ccch1mneyyy/dsh-go/blob/v2.3.3/app/lib/companion/companion_pack.dart)、[companion_page.dart](https://github.com/ccch1mneyyy/dsh-go/blob/v2.3.3/app/lib/ui/companion/companion_page.dart) |
| 产出 moc3 的工具链（本机实测，非官方机制） | Mochi Maker 0.1.1（MIT）在手机 Node 24 构建成功，导出 v6 moc3；官方 Core 6.0.1 `Moc.fromArrayBuffer`/`Model.fromMoc` 加载成功（单 mesh/0 参数测试） | 详见 [official-dsh-go-notes.md §3.5](official-dsh-go-notes.md) |

**验收前先在目标设备确认**：伙伴小屋当前鲸鱼娘可见（说明既有 runtime 与默认包可用）；不要为了验收移除她。若目标设备当前没有鲸娘/运行库，先恢复官方完整包，再来测 `character/` 包；否则会走 `noRuntime` 分支或看不到效果。

## 2. 模型必须提供的真实可触发能力

### 2.1 标准参数（全部 18 个建议都给；核心 4 个必须有）

`stage.js` 的 `STANDARD` 表：[stage.js#L192-L235](https://github.com/ccch1mneyyy/dsh-go/blob/v2.3.3/app/assets/companion/stage.js#L192-L235)

`ParamAngleX`、`ParamAngleY`、`ParamAngleZ`、`ParamBodyAngleX`、`ParamBodyAngleY`、`ParamBodyAngleZ`、`ParamBreath`、`ParamEyeLOpen`、`ParamEyeROpen`、`ParamEyeBallX`、`ParamEyeBallY`、`ParamEyeSmile`、`ParamMouthOpenY`、`ParamMouthForm`、`ParamBrowLY`、`ParamBrowRY`、`ParamBrowLAngle`、`ParamBrowRAngle`。

- 核心 4 个：`ParamAngleX`、`ParamAngleY`、`ParamEyeLOpen`、`ParamMouthOpenY`。缺这 4 个中的任何一个，`companionAdaptWanted` 会返回 `motion`，可能触发 AI 适配建议。
- 缺 `ParamEyeLOpen/ROpen` 可回退 model3 的 **EyeBlink** 组；缺 `ParamMouthOpenY` 可回退 **LipSync** 组；除此之外缺失会让对应自动行为静默失效，并出现在 probe 的 `missing`。
- 名字忽略大小写/下划线；官方同义名表处理 `ParamEyeSmile←ParamEyeLSmile+ParamEyeRSmile`、`ParamMouthOpenY←ParamMouthOpen/ParamMouthA/ParamA`、`ParamBreath←ParamBreathe`、`ParamEyeBallX/Y←ParamEyeX/Y`、`ParamBrowY` 等。最稳妥是直接使用标准名和标准范围。
- 每个标准参数的用途见 §4.1。

### 2.2 没有这些就不会发生

- 无眼睛开闭/眨眼组 → 不眨眼、不闭眼、摸头不眯眼。
- 无 `ParamMouthOpenY` → 不说话口型、不张嘴；无 `ParamMouthForm` → 嘴形情绪几乎不变。
- 无眉毛参数 → 思考/惊讶/难过/担心等脸部差异弱。
- 无头部/身体变形器 → 点按、摸头、抱抱、睡眠、倾斜只改参数数值但画面不动。
- 无 `zones` 且模型无 HitAreas → 用默认垂直分区（head 0–0.17、face 0.17–0.3、body 0.3–0.72、tail 0.72–1；无尾巴时 tail 改 legs）。**默认坐标不一定贴合小鲸童**，应按 1600×2200 原画实际轮廓在 `character.json` 写 `zones`。
- 模型若把整屏不透明背景画进任何可见 ArtMesh，`model.hit()` 会把它算成角色，导致空白区域也拦截触摸。交付包不要包含整屏背景层。

## 3. 作者配置 + 关闭联网 AI 自动适配

### 3.1 自动适配什么时候才会发生（源码证据）

- 触发需求（`companionAdaptWanted`，[companion_adapt_contract.dart#L289-L300](https://github.com/ccch1mneyyy/dsh-go/blob/v2.3.3/app/lib/companion/companion_adapt_contract.dart#L289-L300)）：
  1. `probe.adapted` 为真（有效适配表已就位）→ 直接不触发；
  2. 4 个核心参数有缺失 → `motion`；
  3. `zonesFrom == 'default'` → `zones`；
  4. 情绪表仍为 default 且模型自带 ≥2 个 `.exp3.json` → `emotions`；
  5. `tail` 为空且模型有名字像尾巴（`tail/尾巴/尻尾`）的参数 → `tail`。
- 真正发送（[companion_page.dart#L1579-L1597](https://github.com/ccch1mneyyy/dsh-go/blob/v2.3.3/app/lib/ui/companion/companion_page.dart#L1579-L1597)）需要同时满足：`probe.adapted` 为假、有 wanted、未在适配中；`companionAdaptAuto()` 为真（[companion_adapt.dart#L105-L131](https://github.com/ccch1mneyyy/dsh-go/blob/v2.3.3/app/lib/companion/companion_adapt.dart#L105-L131)）；`companionMind.configured` 为真；同一 moc 指纹没试过；此前已同意过一次（`companion_adapt_consented`）。否则最多弹出“新模型需要用你的模型适配一次”的卡片（可以点「不用了」），**未经同意不会自动发送**。
- 适配请求只发模型名、参数/动作/部件名、用户备注、当前适配表（并可能计费），不传模型文件/贴图；来源：[app_zh.arb#L5463-L5474](https://github.com/ccch1mneyyy/dsh-go/blob/v2.3.3/app/lib/l10n/app_zh.arb#L5463-L5474)、[companion_adapt.dart](https://github.com/ccch1mneyyy/dsh-go/blob/v2.3.3/app/lib/companion/companion_adapt.dart)。在验收中应完全不触发，而不是依赖“不传贴图”。

### 3.2 两步保证不联网

1. **先关开关**：在手机当前伙伴的 **更多 → 适配这个模型** 面板里，把「导入新模型时自动适配」关掉（[companion_page.dart#L1700-L1720](https://github.com/ccch1mneyyy/dsh-go/blob/v2.3.3/app/lib/ui/companion/companion_page.dart#L1700-L1720)、[companion_adapt_sheet.dart#L95-L143](https://github.com/ccch1mneyyy/dsh-go/blob/v2.3.3/app/lib/ui/companion/companion_adapt_sheet.dart#L95-L143)）。不需要先运行“让 AI 适配”，也不需要移除当前鲸娘。关闭后 `_autoAdapt` 直接返回，不弹“新模型需要适配”的卡片。若菜单里当前看不到开关，先确保有已加载的伙伴（鲸娘可显示）再试。
2. **再交完整作者配置**：提供完整 `character.json` 与模型资源，覆盖 §3.1 的条件，使 `wanted` 为空：
   - 18 个标准参数最好全部存在；至少 4 个核心参数存在；
   - `character.json.zones` 非空且贴合原画（不要依赖默认分区/HitAreas 缺失）；
   - `character.json.emotions` 给全 10 个（可加 `dizzy`）并用有效表情名或 face 增量；或者模型 `.exp3.json` 少于 2 个且不需要适配；
   - 小男孩没有尾巴就不要有名字像 tail 的参数；若有可显示的尾巴部件才写 `tail`；
   - 强烈建议直接写全 18 个标准名与标准范围，不要用非标准名。
   - 可选 `adapter.json`：`moc` 必须是当前 moc3 的 SHA-256。`probe.adapted` 为真时不触发适配。**如果 moc 指纹不匹配，App 会删除适配表并重新探测**（[companion_page.dart#L1603-L1616](https://github.com/ccch1mneyyy/dsh-go/blob/v2.3.3/app/lib/ui/companion/companion_page.dart#L1603-L1616)），此时可能又出现 wanted；指纹不对就不要带 adapter。
3. 验收操作：不点「适配」「再试一次」；如果仍出现“新模型需要用你的模型适配一次”，点「不用了」并记下“作者配置未覆盖条件”（这是配置问题，不是网络问题）。不要在开启自动适配/已授权状态下先拿不完整包冒险测试。

## 4. 可真实触发的互动矩阵

### 4.1 舞台自动驱动（不需要模型动作资源）

| 行为 | 自动触发方式 | 需要的模型参数 | 依据 |
|---|---|---|---|
| 眨眼 | 加载后自动、随机 2.4–6.2s、连眨 18%；情绪/睡眠/摸头压低 | `ParamEyeLOpen/ROpen` | [stage.js#L1030-L1052](https://github.com/ccch1mneyyy/dsh-go/blob/v2.3.3/app/assets/companion/stage.js#L1030-L1052) |
| 呼吸 | 每帧 `ParamBreath` 正弦；睡眠变慢 | `ParamBreath` | [stage.js#L1118-L1122](https://github.com/ccch1mneyyy/dsh-go/blob/v2.3.3/app/assets/companion/stage.js#L1118-L1122) |
| 目光/头/身体跟随 | 指针移动、默认漫游、设备倾斜/摇晃 | Angle*/BodyAngle*/EyeBall* | [stage.js#L1060-L1118](https://github.com/ccch1mneyyy/dsh-go/blob/v2.3.3/app/assets/companion/stage.js#L1060-L1118) |
| 房间 mood | 页面发出 `idle/listening/thinking/speaking`；无触摸 3 分钟后 `sleeping`（夜间 90s），触摸唤醒 | 标准参数 | [stage.js#L1048-L1056](https://github.com/ccch1mneyyy/dsh-go/blob/v2.3.3/app/assets/companion/stage.js#L1048-L1056) |
| 情绪脸 | `emotion` 指令/触摸/问候/AI 标记/试播改变默认 or 作者映射的 emotion | 对应 face 参数、可选模型表情 | [stage.js#L893-L913](https://github.com/ccch1mneyyy/dsh-go/blob/v2.3.3/app/assets/companion/stage.js#L893-L913) |
| 说话口型 | `say`/`loudness`/`mouth` 指令 | `ParamMouthOpenY` | [stage.js#L1854-L1877](https://github.com/ccch1mneyyy/dsh-go/blob/v2.3.3/app/assets/companion/stage.js#L1854-L1877) |
| 待机小动作 | idle+calm 时自动抽 `tilt/tiltLeft/sway/nodSmall/lookUp/yawn/stretch/tail/hum` | 相应 Angle/Body/Mouth/Eye 参数；尾巴需模型有 tail | [stage.js#L1155-L1180](https://github.com/ccch1mneyyy/dsh-go/blob/v2.3.3/app/assets/companion/stage.js#L1155-L1180) |
| 摸头 | 头区按住拖动超过 26px，冒爱心，情绪 shy 约 30s 后回落 | Angle*/EyeOpen/EyeSmile/MouthForm | [stage.js#L1757-L1771](https://github.com/ccch1mneyyy/dsh-go/blob/v2.3.3/app/assets/companion/stage.js#L1757-L1771) |
| 抱抱 | 在任一有效分区按住 ≥650ms 且几乎不动；按亲密度 shy/happy，冒爱心 | Angle*/BodyAngle*/EyeSmile/MouthForm | [stage.js#L1677-L1708](https://github.com/ccch1mneyyy/dsh-go/blob/v2.3.3/app/assets/companion/stage.js#L1677-L1708) |
| 点按、三连戳 | 快速点有效分区；1.1 秒三下触发 dizzy+shake | Angle*/BodyAngle*/MouthOpen/EyeSmile/MouthForm/Brow* | [stage.js#L181-L187](https://github.com/ccch1mneyyy/dsh-go/blob/v2.3.3/app/assets/companion/stage.js#L181-L187)、[L1780-L1812](https://github.com/ccch1mneyyy/dsh-go/blob/v2.3.3/app/assets/companion/stage.js#L1780-L1812) |
| 双指缩放/视角 | 双指捏合缩放 0.55–3.2；不依赖模型动作 | 无 | [stage.js#L1620-L1690](https://github.com/ccch1mneyyy/dsh-go/blob/v2.3.3/app/assets/companion/stage.js#L1620-L1690) |

### 4.2 头 / 脸 / 身体三区（以及无尾时的腿区）

`zones` 的坐标是模型矩阵后的归一化纵坐标；默认：head 0–0.17、face 0.17–0.3、body 0.3–0.72、tail 0.72–1；无 tail 参数时 tail 区域改名为 legs。**角色包应在 `character.json` 写 `zones`**（[stage.js#L780-L820](https://github.com/ccch1mneyyy/dsh-go/blob/v2.3.3/app/assets/companion/stage.js#L780-L820)）。

| 区域 | 快速点一下（<420ms、移动<14px） | 按住/拖动 | 说明 |
|---|---|---|---|
| 头 `head` | `happy` + `nodSmall`、头回弹 | 按住拖动 >26px → 摸头：`shy` 长情绪、眯眼、爱心；按住 650ms → 抱抱 | 点击和摸头是两种不同手势；点按要能产生 `tap` 事件 |
| 脸 `face` | `shy` + `recoil` | 按住 650ms → 抱抱 | 面部区域默认只在从上 17–30% |
| 身体 `body` | `surprised` + `duck` | 按住 650ms → 抱抱 | 身体/上臂命中 |
| 腿 `legs` | `confused` + `tilt` | 按住 650ms → 抱抱 | 仅无尾模型的默认 tail 区替代；也可在 `zones` 自定义 |
| 任意有效区 | 1.1s 内第 3 次快速点（跨区计数）→ `dizzy` + `shake` | — | 三连戳需要有效 zone + quick tap |
| 角色外空白 | 无角色反应；指针只改变 gaze | — | `model.hit()` 不命中即可穿透 |

- 命中只算可见且不透明网格（`opacity >= 0.1` 且 visible）；不该被点的部件不要做成覆盖整屏的大网格。
- `character.json.mark` 控制情绪符号冒出位置；默认 `[0.19, 0.84]` 是给鲸娘坐标系用的，**小鲸童应在头部附近重新给值**，否则爱心/音符会跑偏（[stage.js#L1585-L1592](https://github.com/ccch1mneyyy/dsh-go/blob/v2.3.3/app/assets/companion/stage.js#L1585-L1592)）。
- 实际触摸反应还要经页面 `onTouch`；它可能触发提示/对话/记忆，但表里的舞台反应是即时的，不依赖模型动作文件。

### 4.3 官方情绪与动作：哪些名字真实存在

- 默认情绪（11）：`calm`、`happy`、`shy`、`sad`、`angry`、`surprised`、`confused`、`smug`、`sleepy`、`worried`、`dizzy`。默认由标准脸参数组成；`sleepy` 另写虚拟 `eyelid=0.45`；来源：[stage.js#L113-L125](https://github.com/ccch1mneyyy/dsh-go/blob/v2.3.3/app/assets/companion/stage.js#L113-L125)。
- 默认动作（11）：`nod`、`nodSmall`、`shake`、`tilt`、`tiltLeft`、`lookUp`、`recoil`、`duck`、`sway`、`stretch`、`yawn`。它们都是**标准参数曲线**；另有舞台特殊的 `hop`（JS 弹跳）、`tail`（尾参数）、`hum`（待机音符，实际播 `sway`）。`wave` **不在**默认表里，需要 `character.json.actions.wave` 或模型自己的 `wave` motion；页面首次见面/部分问候会发 `wave`（[stage.js#L127-L150](https://github.com/ccch1mneyyy/dsh-go/blob/v2.3.3/app/assets/companion/stage.js#L127-L150)、[companion_page.dart#L1128-L1148](https://github.com/ccch1mneyyy/dsh-go/blob/v2.3.3/app/lib/ui/companion/companion_page.dart#L1128-L1148)）。
- 模型自己的 `.exp3.json`/`.motion3.json` 出现在“动作和表情”列表；“试一下”可真实触发。AI 回复的 `[表情:名字]`/`[动作:名字]` 也可触发；每类最多 24 条（[docs/live2d §5](https://github.com/ccch1mneyyy/dsh-go/blob/v2.3.3/docs/live2d/README.md)）。
- 保留名：`tail`、`hop` 不要用作模型动作名；`wave` 需要作者提供；模型动作/表情名与内置同名时，内置优先，需在 `character.json.emotions`/`actions` 写映射才能覆盖，且只用已确认加载/有效的资源。
- 以上情绪/动作由触摸、页面问候、AI 回复、`telling`、试播触发；**不是系统状态的自动轮播**。

### 4.4 七个设计态与悬浮映射的真实性

| 设计态 | 房间能否自动 | 真实触发方式 |
|---|---|---|
| idle | 是（待机/呼吸/眨眼/自动小动作） | 无操作；3 分钟自动睡眠 |
| thinking | 部分（mood thinking 微调头/眉） | 真正“托腮”需模型 motion/exp3 + 试播/AI 标记 |
| working | 否 | 模型 motion/exp3 + AI 标记/试播；无宿主工具状态映射 |
| celebrate | 否（没有任务完成自动） | `happy` 情绪由 AI/触摸触发；独立动作需模型 motion/exp3 + mark |
| confused | 否（没有工具失败自动） | `confused` 情绪可由腿区点按/AI；独立动作需模型 motion/exp3 |
| relax | 部分（3 分钟自动 sleeping、yawn/stretch） | 听音乐等需模型动作/表情/道具层 |
| coordinate | 否 | 模型 motion/exp3 + AI 标记/试播 |

**悬浮（App 外）**才是固定映射：`idle→calm/—`、`thinking→confused/tilt`、`working/juggling/sweeping/carrying→calm/nodSmall`、`attention→happy/nod`、`notification→worried/lookUp`、`error→sad/shake`、`sleeping→sleepy/yawn`、`waking→calm/stretch`；并且只有 `character.json`/adapter 显式定义了对应情绪/动作名才生效，否则回退 calm/无动作（[float.js#L83-L107](https://github.com/ccch1mneyyy/dsh-go/blob/v2.3.3/app/assets/companion/float.js#L83-L107)）。**不要验收/文档写成房间自动映射。**

## 5. 共存、回退与失败时可见 detail

### 5.1 共存 / 回退

- 导入新伙伴时，当前伙伴进 `shelf`，新伙伴成为当前；**默认鲸鱼娘不删除**。在 **更多 → 伙伴** 点鲸娘 → 「请她进小屋」切回；若自带包仍在而鲸娘已被移除，初始页「接她回家」可恢复；移除**当前**素材只删该角色文件，聊天、记忆、提醒保留（引导文案：[app_zh.arb#L6400-L6405](https://github.com/ccch1mneyyy/dsh-go/blob/v2.3.3/app/lib/l10n/app_zh.arb#L6400-L6405)、[#L5071-L5072](https://github.com/ccch1mneyyy/dsh-go/blob/v2.3.3/app/lib/l10n/app_zh.arb#L5071-L5072)）。
- 验收原则：**先不要移除用户正在用的鲸娘**；直接“添加伙伴”测新包，切回验证共存。若必须测移除，用一次性测试包，不要删用户素材。
- 导入包失败（校验阶段）不应影响当前伙伴；安装是暂存后替换（[companion_pack.dart](https://github.com/ccch1mneyyy/dsh-go/blob/v2.3.3/app/lib/companion/companion_pack.dart)）。如果新包成功装入但舞台加载失败，会进入“她没能出来”的失败页，鲸娘仍在货架，可切回。

### 5.2 可见错误文案（来自 v2.3.3 本地化与 UI）

| 情况 | 用户可见文字 | 源码 |
|---|---|---|
| 不是 zip/损坏 | 文件打不开，可能损坏了或不是素材包。 | `companionPackBroken` |
| 包里没有 `.model3.json` | 包里没找到 Live2D 模型（.model3.json），请把整个模型文件夹打成 zip 再导入。 | `companionPackNoModel` |
| 只有角色包、无运行库且无自带包可补 | 这只是角色包，手机还没装运行库，先导一个完整素材包吧。 | `companionPackNoRuntime` |
| 包自带 runtime 与 App 版本不符 | 素材包里的运行库和当前 App 版本不兼容。 | `companionPackRuntimeMismatch` |
| Cubism 2 旧模型 | 这是旧版 Cubism 2 模型（.moc），手机运行库只支持 Cubism 3+ 的 .moc3。用 Cubism Editor 重新导出成 moc3 再导就行。 | `companionPackLegacyModel` |
| 危险路径/不允许文件 | 包里含不安全的文件或路径，已取消导入。 | `companionPackUnsafe` |
| 太大/存储失败 | 素材包太大了。 / 写入失败，看看手机存储空间够不够。 | `companionPackTooLarge` / `companionPackStorage` |
| 舞台加载失败（一般） | 标题“她没能出来”；正文“角色加载失败（{reason}），试试重新导入素材包。” | [companion_page.dart#L3672-L3679](https://github.com/ccch1mneyyy/dsh-go/blob/v2.3.3/app/lib/ui/companion/companion_page.dart#L3672-L3679) |
| 模型 moc 版本太新 | “模型版本太新（moc vN），当前运行库最高支持 v6。用 Cubism Editor 导出成旧一点的版本就行。” | 同上 |
| 渲染器丢失/角色被替换 | “她刚才没加载出来。先重试，还不行再重新导入素材包。” | `_loadFailureText` 隐藏内部原因 |
| 适配失败（若误触发） | “这次没适应好（{reason}），可以在菜单的「适配这个模型」里再试一次。” | `companionAdaptFailed` |

- **重要源码观察**：`_installError` 只在初始“把她接回家”/“她没能出来”页（`CompanionWelcome`，[companion_page.dart#L4987-L5010](https://github.com/ccch1mneyyy/dsh-go/blob/v2.3.3/app/lib/ui/companion/companion_page.dart#L4987-L5010)）渲染。若当前**已有一个健康角色**在舞台上，再从“添加伙伴”导入一个坏包，错误会写入 `_installError`，但 `_phase` 仍是 stage，我在该阶段没有找到显示它的组件（[companion_page.dart#L3555-L3593](https://github.com/ccch1mneyyy/dsh-go/blob/v2.3.3/app/lib/ui/companion/companion_page.dart#L3555-L3593)）。因此实际验收不能只凭“有没有弹窗”判断失败；要同时核对当前角色是否仍是原角色、伙伴列表是否新增、以及（若有）提示文字。此项需真机确认，不能凭源码当成已发现 bug。
- `她没能出来` 的正文可能带出舞台的原始 `reason`；请记录界面实际显示的文字，不要从系统日志猜。不要读取/操作被工具限制的 App 自身界面来取证；由持有 GUI 的人观察并回报即可。

## 6. Android 操作级验收清单（由持有 GUI 的人执行）

> 先确认：App 版本（应为 2.3.3 或记录实际 2.3.0）、当前鲸娘可见、已有 runtime；**不移除任何用户现用素材**；不要点击 AI 适配。

1. **静态预检**：`character/` 只含 `character.json`、`.model3.json`、`.moc3`、贴图、可选表情/动作；无 `runtime/`、无脚本；`moc3` 头部为 `MOC3` 且枚举 ≤6；`character.json` 有 `name/model/author/license/source/zones`，标准参数、`emotions`、无尾设计；如带 `adapter.json`，`moc` 指纹等于 moc3 的 SHA-256。模型可被官方 Core 6.0.1 加载（工具链测试与 App 内加载分开记录）。
2. **关闭自动适配**：当前鲸娘/已加载伙伴 → 更多 → 适配这个模型 → 把「导入新模型时自动适配」关掉 → 返回；不要点「让 AI 适配」。确认没有出现“新模型需要用你的模型适配一次”的卡片；若出现，选「不用了」并记配置缺口。
3. **导入**：伙伴小屋 → 更多 → 伙伴 → 添加伙伴 → 导入素材包 → 选 `character/` ZIP。记录实际可见结果/任何失败文字；若失败，确认原鲸娘仍可用且未被删除。
4. **自动行为**：加载后显示角色（无“她没能出来”）；等待/点击/触摸观察：眨眼、呼吸、目光/头/身体跟随；进入思考（等待回复）、说话（口型）、3 分钟空闲入睡（或夜间 90s）与触摸唤醒；等待待机小动作。
5. **三区触摸**：头、脸、身体分别快速点按：应分别看到 happy+nodSmall / shy+recoil / surprised+duck；腿区（若可用）confused+tilt；1.1 秒三连戳 → dizzy+shake；头区按住拖动 → 摸头（shy、眯眼、爱心）；任一区按住 650ms → 抱抱（shy/happy、爱心）；双指缩放；倾斜/摇晃（若设备支持）。空白处不应有角色反应。
6. **模型自有资源**：打开“动作和表情”，逐条“试一下”；AI 回复中用 `[表情:…]`/`[动作:…]` 触发；确认 `wave` 是否可用（没有就记录缺失；这是问候动作的配置缺口，不影响基础触摸验收）。
7. **设计态边界**：不要声称 working/celebrate/confused/coordinate 会自动触发；如果做了模型动作/表情，按试播/AI 标记验证；检查房间不会把它们当系统状态自动播。
8. **切回/共存**：更多 → 伙伴 → 鲸鱼娘 → 请她进小屋；确认鲸娘显示；再切回小鲸童；小鲸童仍在列表中。**不要**为了测试而移除鲸娘。
9. **失败文案**：如需负向测试，使用临时坏包（不要在用户当前素材上测试）；至少在“她没能出来”场景记录可见正文/版本提示、以及已知失败时是否有可见提示；依据 §5.2 记录实际界面文字，不读隐藏日志。
10. **记录**：App 版本、设备、模型 hash、是否关闭自动适配、是否出现适配卡片/网络调用、可见成功/失败文字、每项互动实际结果、是否可切回鲸娘。未执行的项标“未实测”。

## 7. 给扶摇/听雨的落点

- 给 **扶摇（模型制作）**：按 §2.1 做齐 18 个标准参数（至少 4 核心）+ 眼睛/嘴/头身变形；`character.json` 写 `zones`/`emotions`/`mark`；避免 `tail`/`hop` 动作名；问候 `wave` 要么写 `character.json.actions.wave`，要么在 model3 提供；不要声称 7 个设计态会自动播。动作/表情资源作为“模型动作”，由试播/AI 标记触发。
- 给 **听雨（验收/发布）**：按 §6 操作，先关闭自动适配再导入，全程不移除用户当前鲸娘；记录可见失败文字；模型/仓库保持私有，不上传 runtime、SDK、密钥、日志；像素包只作为附属。
- 本文件的源码证据按 v2.3.3；v2.3.0 的 stage.js/float.js 与 2.3.3 内容相同，但目标手机实际 GUI 验收仍必须单独记录版本。
