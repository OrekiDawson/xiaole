# DSH Go 伙伴小屋 Live2D 舞台规范与验证

> 技术研究：疏影（dsh） · 2026-12-25（UTC+8）
> 基线：本机 DSH Go `2.3.3+12231739`；源码 tag `v2.3.3`（`da15c4d8…`）。另核对 `v2.3.0` 的 `app/assets/companion/stage.js`、`float.js`、`docs/live2d/README.md` 与 `v2.3.3` **逐字节相同**（stage.js 113,358 字节，SHA-256 前缀 `b71f6ef415d7`；float.js 5,660 字节，前缀 `1efedddcc0a4`）。两版文档均写 **Cubism Web Framework 5-r.5 + Core 6.0.1**，moc3 枚举 1–6。
> 本文件是**舞台规范与验收清单**，不是已通过验收的报告。截至本文撰写，真正的小鲸童 Live2D 模型尚未产出，伙伴小屋实机导入/表情/动作验收未执行。
> 导入包格式、限制、适配契约的完整说明见 [official-dsh-go-notes.md](official-dsh-go-notes.md) §3；本文件只补充舞台**如何自动驱动模型**、模型需要提供什么，以及哪些行为**不会自动发生**。

## 0. 结论速览

1. 截图里的界面是**伙伴小屋**，角色是 Live2D；要替换它必须提供真正的 Live2D 伙伴包：`character/character.json` + `.model3.json` + `.moc3` + 贴图（及可选表情/动作）。像素桌宠包、GIF、PNG 序列帧不能进入这个舞台。
2. 舞台**自动驱动 18 个标准参数**（下表），自己完成眨眼、呼吸、目光、头部/身体摆动、情绪面部、说话口型、触摸反应和待机小动作。模型只要提供这些参数及对应变形，不用写脚本，就能自动“活”起来。
3. 舞台还支持**模型自己的表情和动作**（`.exp3.json` / `.motion3.json`），用户可在“动作和表情”里启用/试播，AI 回复可用 `[表情:名字]` / `[动作:名字]` 触发；`character.json` 可以把内置情绪/动作名映射到模型资源。它们是**被触发时播放**，不是按系统状态自动轮播。
4. **伙伴小屋不会自动把宿主工具的 11 个桌宠状态映射成模型动作**。`idle→calm`、`thinking→confused/tilt` 等映射只在 **App 外悬浮伙伴**（`FLOAT`）里存在，而且只认 `character.json`/adapter 明确写出的情绪/动作名（见 §4）。房间里的自动状态只有 mood：`idle / listening / thinking / speaking / sleeping`；“working / celebrate / confused / relax / coordinate”这类设计态应做成模型自己的动作或表情，由 AI 标记、按钮试播或用户操作触发，不能声称会随系统工具状态自动切换。
5. 切回鲸鱼娘是官方多角色货架能力：导入新伙伴不会删除默认鲸鱼娘，只是把新伙伴设为当前、鲸娘下架；在 **更多 → 伙伴** 列表点鲸娘即可切回。删除当前角色素材不会删除聊天和记忆（§5）。
6. 截至本文件：官方导入机制已从源码确认；Mochi Maker 可导出 Core 6.0.1 能加载的 moc3（单 mesh 技术测试，见 official notes §3.5）；但 **DSH Go 舞台中的实际加载、参数/表情/触摸、切回鲸娘尚未实测**。不得把技术测试或静态检查写成实机验收。

## 1. 导入机制、格式与版本

- 入口：**伙伴小屋 → 更多 → 伙伴 → 添加伙伴 → 导入素材包**（也可从创意工坊获取）。伙伴列表可切换/移除；默认鲸鱼娘若仍在手机上可直接点“请她进小屋”，若已被移除且 App 自带素材仍在，可“接她回家”。来源：[companion_page.dart#L4274-L4305](https://github.com/ccch1mneyyy/dsh-go/blob/v2.3.3/app/lib/ui/companion/companion_page.dart#L4274-L4305)、[docs/guide/zh/19-companion.md](https://github.com/ccch1mneyyy/dsh-go/blob/v2.3.3/docs/guide/zh/19-companion.md)。
- 包内容：本地导入接受完整包（`runtime/`+`character/`）或裸模型 ZIP；**发布/交换用包只放 `character/`**。`character/` 必须有 `.model3.json`；支持 `.moc3`、PNG/JPEG/WebP 贴图、表情/动作/物理 JSON、wav/mp3、txt/md；会拒绝对 `character/` 里放脚本/HTML/未知扩展名、路径穿越、符号链接和归一化重名。见 [docs/live2d/README.md §2](https://github.com/ccch1mneyyy/dsh-go/blob/v2.3.3/docs/live2d/README.md)。
- 模型格式：只认 **Cubism 3+ 的 `.moc3`**，moc 枚举 1–6；Cubism 2 的 `.moc`/`model.json` 不支持；比 Core 6.0.1 更新的 moc 会被拒。渲染器固定为 **Framework 5-r.5 + Core 6.0.1**，作者不能替换或自带运行库。
- 本地导入限制：解压后 ≤400 MB、≤4000 个文件；作者包不要带 `runtime/`。`character.json` 本地可省略（安装器会生成最简版本），但正式交付应提供，且工坊要求 `schema=1`、`name`、`model`、`author`、`license`、`source` 齐全一致。
- 角色配置字段（`character.json`）：`model`（相对 character/ 的 model3 路径）、`framing {zoom,y}`、`mark [x,y]`、`tail`、`zones`、`emotions`、`actions`。`zones` 每项 `{id: head|face|body|tail|legs, from, to, xFrom?, xTo?}`；坐标是模型矩阵后、相机前的归一化坐标：`from = (1 - 顶部)/2`、`to = (1 - 底部)/2`，要求 `0 ≤ from < to ≤ 1`。`zones` 缺失时依次用模型 HitAreas、再回退默认分区（无尾巴的模型把 tail 区改为 legs）。
- 适配：`adapter.json` 或 AI 适配只能做参数/情绪/动作/区域映射，不生成脚本。舞台优先用标准参数 ID；模型用别的 ID 时必须靠同义名或 adapter 映射，否则该行为缺省。
- 版本核对：本机 App 2.3.3；Oreki-Desktop 为 2.3.0。两者 `stage.js`/`float.js` 哈希相同且文档都写同一运行库；**这是源码级一致，不等于已实机验证**。参考：[app/assets/companion/stage.js](https://github.com/ccch1mneyyy/dsh-go/blob/v2.3.3/app/assets/companion/stage.js)、[companion_pack.dart](https://github.com/ccch1mneyyy/dsh-go/blob/v2.3.3/app/lib/companion/companion_pack.dart)。

## 2. 舞台的标准参数契约

`stage.js` 的 `STANDARD` 表（[stage.js#L192-L235](https://github.com/ccch1mneyyy/dsh-go/blob/v2.3.3/app/assets/companion/stage.js#L192-L235)）是自动驱动的唯一参数集合：

| 标准参数（建议全部提供） | 舞台写入范围 | 自动用途 |
|---|---|---|
| `ParamAngleX` | -30..30 | 头左右跟随指针、点按回弹、边缘倾斜等 |
| `ParamAngleY` | -30..30 | 头上下（点头、睡眠低头、摸头） |
| `ParamAngleZ` | -30..30 | 头左右歪（思考、睡眠、摸头、摇动） |
| `ParamBodyAngleX` | -10..10 | 身体左右转/身体摇 |
| `ParamBodyAngleY` | -10..10 | 身体上下（睡眠、哈欠） |
| `ParamBodyAngleZ` | -10..10 | 身体左右歪 |
| `ParamBreath` | 0..1 | 呼吸，随睡眠变慢 |
| `ParamEyeLOpen` | 0..1 | 自动眨眼、睡眠闭眼、摸头眯眼、情绪 virtual eyelid |
| `ParamEyeROpen` | 0..1 | 同上（右眼） |
| `ParamEyeBallX` | -1..1 | 目光左右跟随 |
| `ParamEyeBallY` | -1..1 | 目光上下跟随、动作附加 |
| `ParamEyeSmile` | 0..1 | 开心/撒娇/平静时微笑；可用 `ParamEyeLSmile+ParamEyeRSmile` 同义名 |
| `ParamMouthOpenY` | 0..1 | 说话口型/音量、惊讶、哈欠、喂点心期待 |
| `ParamMouthForm` | -1..1 | 情绪嘴形、平静微笑、摸头 |
| `ParamBrowLY` | -1..1 | 情绪眉毛（左） |
| `ParamBrowRY` | -1..1 | 情绪眉毛（右） |
| `ParamBrowLAngle` | -1..1 | 情绪眉角（左） |
| `ParamBrowRAngle` | -1..1 | 情绪眉角（右） |

- **名字匹配**先忽略大小写和下划线；还支持同义名表（例如 `ParamEyeSmile`←`ParamEyeLSmile`+`ParamEyeRSmile`，`ParamMouthOpenY`←`ParamMouthOpen`/`ParamMouthA`/`ParamA`，`ParamBreath`←`ParamBreathe`，`ParamEyeBallX/Y`←`ParamEyeX/Y`，`ParamBrowY` 代表左右眉）。见 [stage.js#L220-L235](https://github.com/ccch1mneyyy/dsh-go/blob/v2.3.3/app/assets/companion/stage.js#L220-L235)。
- 若某标准参数不在模型里，舞台会把它记入 probe 的 `missing`；唯一例外是：缺 `ParamEyeLOpen/ROpen` 时用 model3 的 **EyeBlink** 组，缺 `ParamMouthOpenY` 时用 **LipSync** 组。仍缺失则该驱动静默失效，适配页会据此建议 AI 适配。
- 舞台对模型原生范围会做适配：当原生范围与标准范围比例小于 0.2、大于 5，或完全不重叠时，按比例映射；否则直接用原值（`fitParams`，[stage.js#L306-L338](https://github.com/ccch1mneyyy/dsh-go/blob/v2.3.3/app/assets/companion/stage.js#L306-L338)）。**建议仍按上表的标准范围和 ID 建参数**，减少适配误差。
- 情绪面部增量还可以来自 `character.json.emotions.<name>.face`（在舞台的 `STANDARD` 范围内；`ParamEyeLOpen/ROpen` 不建议在 face 里用，眨眼/睡眠会用 `eyelid` 虚拟项覆盖）；模型自己的 `.exp3.json` 也可被 `character.json.emotions.<name>.expression` 引用。见 [stage.js#L1122-L1152](https://github.com/ccch1mneyyy/dsh-go/blob/v2.3.3/app/assets/companion/stage.js#L1122-L1152)、[docs/live2d §2.3](https://github.com/ccch1mneyyy/dsh-go/blob/v2.3.3/docs/live2d/README.md)。

## 3. App 自动驱动的行为（不需要模型动作资源）

以下均来自 v2.3.3 舞台源码；模型只需要有对应标准参数和几何变形。

### 3.1 舞台自动（每帧）

- **加载后**：设为 `calm`，播一次内置 `nodSmall`；清晨（dawn）会先 `stretch` 再 `yawn`。来源：[stage.js#L2670-L2700](https://github.com/ccch1mneyyy/dsh-go/blob/v2.3.3/app/assets/companion/stage.js#L2670-L2700)。
- **眨眼**：随机间隔约 2.4–6.2 秒，有 18% 概率连眨；情绪/睡眠/摸头会压低眼睑。见 [stage.js#L1030-L1052](https://github.com/ccch1mneyyy/dsh-go/blob/v2.3.3/app/assets/companion/stage.js#L1030-L1052)。
- **目光/头部**：指针或默认漫游驱动 `ParamEyeBallX/Y`、`ParamAngleX/Y/Z` 和身体参数；睡眠、思考、倾听、说话有不同 gaze；设备倾斜/摇晃会加 sway（`ParamBodyAngle*`、`ParamAngle*`）。
- **呼吸**：`ParamBreath = 0.5 + 0.5·sin(t·rate)`，睡眠时变慢。
- **情绪面部**：`DEFAULT_EMOTIONS` 的 `face` 在 `STANDARD` 范围内缓动写入；`calm` 会按 vitals 的 valence 加轻微微笑；`thinking` 加眉毛；摸头时加 `ParamEyeSmile`/`ParamMouthForm` 并压低眼睑。
- **自动入睡**：房间中 `idle` 且 3 分钟无触摸→`sleeping`（夜间 `SLEEP_AFTER_MS/2`，即 90 秒）；任意触摸唤醒回 `idle` 并 post `wake`。`SLEEP_AFTER_MS` 见 [stage.js#L58](https://github.com/ccch1mneyyy/dsh-go/blob/v2.3.3/app/assets/companion/stage.js#L58)、[stage.js#L1048-L1056](https://github.com/ccch1mneyyy/dsh-go/blob/v2.3.3/app/assets/companion/stage.js#L1048-L1056)。注意这与桌宠的 60 秒不同。
- **说话口型**：`say` 指令按字数生成口型，`loudness` 用真实语音音量，`mouth` 可覆盖；见 [stage.js#L1854-L1877](https://github.com/ccch1mneyyy/dsh-go/blob/v2.3.3/app/assets/companion/stage.js#L1854-L1877)。
- **待机小动作**：空闲且 calm 时从 `tilt / tiltLeft / sway / nodSmall / lookUp / tail / hum`（清晨另加 `stretch/yawn`）中抽；`tail` 只在模型有尾巴参数时有反应；`hum` 实际播 `sway` 加音符。来源：[stage.js#L1155-L1180](https://github.com/ccch1mneyyy/dsh-go/blob/v2.3.3/app/assets/companion/stage.js#L1155-L1180)。
- **尾部摆动**：如果模型有 `tailIds`（`character.json.tail` 或名字像尾巴的参数），舞台在物理之后额外驱动；**没有尾巴的小男孩不会自动有尾部摆动**。
- **触摸**（详见 §3.3）：点头部/脸/身体/腿、1.1 秒内三连戳、在头部拖动（摸头）、按住 650ms（抱抱）、双指缩放、设备倾斜/摇晃。所有触摸会重置睡眠计时。

### 3.2 房间 mood（App 自动切换）

`setMood` 的可选值：`idle / listening / thinking / speaking / sleeping`。房间页面会在思考/等待时发送 `thinking`、回复时发送 `speaking`、聚焦/通话时发送 `listening`；回到无输入则 `idle`。页面也可发 `quiet`、`loudness`、`beat`、`vitals`。见 [companion_page.dart#L1641-L1675](https://github.com/ccch1mneyyy/dsh-go/blob/v2.3.3/app/lib/ui/companion/companion_page.dart#L1641-L1675)、[#L1993](https://github.com/ccch1mneyyy/dsh-go/blob/v2.3.3/app/lib/ui/companion/companion_page.dart#L1993)、[#L2671](https://github.com/ccch1mneyyy/dsh-go/blob/v2.3.3/app/lib/ui/companion/companion_page.dart#L2671)。

**房间的自动行为只有这些**；它没有基于主对话工具状态（thread working/error 等）的自动表演。

### 3.3 触摸与互动（自动反应表）

| 手势 | 舞台行为（默认情绪/动作） | 需要的模型能力 |
|---|---|---|
| 点头部 | `happy` + `nodSmall`，并 post `touch tap` | `ParamAngleY`、`ParamEyeSmile`、`ParamMouthForm` 等 |
| 点脸 | `shy` + `recoil` | `ParamAngleY`、`ParamBodyAngleX`、`ParamEyeSmile`、`ParamMouthForm` |
| 点身体 | `surprised` + `duck` | `ParamAngleY`、`ParamBodyAngleY`、`ParamMouthOpenY`、`ParamBrow*` |
| 点腿 | `confused` + `tilt` | `ParamAngleZ`、`ParamEyeBallY`、`ParamBrow*` |
| 1.1 秒内三连戳 | `dizzy` + `shake` | `ParamEyeSmile`（负向）、`ParamMouthForm`、`ParamAngleX` |
| 头部按住拖动 >26px | 摸头：`shy` 长情绪、闭眼眯眼、冒爱心；post `touch pat` | `ParamEyeLOpen/ROpen`、`ParamEyeSmile`、`ParamMouthForm`、`ParamAngle*` |
| 在角色上按住 ≥650ms | 抱抱：按亲密度 `shy/happy`，冒爱心；头/身体靠向手；post `touch hug` | `ParamAngle*`、`ParamBodyAngle*`、`ParamEyeSmile`、`ParamMouthForm` |
| 双指缩放 | 镜头缩放 0.55–3.2；不是角色参数 | — |
| 倾斜/摇晃手机 | 加 sway 到 `ParamBodyAngle*`/`ParamAngle*` | 同上 |
| 喂贝壳点心/点泡泡/靠软垫 | 舞台道具互动、`activity`、`ParamBodyAngle*`/`ParamAngle*` 等 | 标准参数；道具由舞台绘制，不需要模型内画 |

触摸分区来源优先级：`adapter.zones` → `character.zones` → 模型 HitAreas → 默认 head 0–0.17 / face 0.17–0.3 / body 0.3–0.72 / tail 0.72–1（无尾巴改 legs）。**请为小鲸童按模型实际轮廓写 `zones`**，否则默认坐标可能把头部划错。触摸命中先经 `model.hit()`：只有可见、不透明网格才算命中；**不要在模型里放整屏不透明背景层**，否则会拦截所有触摸。来源：[stage.js#L105-L110](https://github.com/ccch1mneyyy/dsh-go/blob/v2.3.3/app/assets/companion/stage.js#L105-L110)、[#L1610-L1830](https://github.com/ccch1mneyyy/dsh-go/blob/v2.3.3/app/assets/companion/stage.js#L1610-L1830)、[#L236-L243](https://github.com/ccch1mneyyy/dsh-go/blob/v2.3.3/app/assets/companion/stage.js#L236-L243)。

## 4. 模型资源、AI 指令与不能被自动映射的部分

### 4.1 模型自己的表情/动作

- `.model3.json` 里列出的 `.exp3.json` / `.motion3.json` 会被舞台读出；`ready` 消息返回 `expressions`/`motions` 名称，页面“动作和表情”可逐条开关、改名、试播；AI 学到的标记是 `[表情:名字]` / `[动作:名字]`（每类最多 24 条）。来源：[docs/live2d §5](https://github.com/ccch1mneyyy/dsh-go/blob/v2.3.3/docs/live2d/README.md)、[stage.js#L2690-L2712](https://github.com/ccch1mneyyy/dsh-go/blob/v2.3.3/app/assets/companion/stage.js#L2690-L2712)。
- 舞台的 `emotion` 指令：若情绪名在 `character.json/emotions`（或默认情绪表）里，使用其 `expression` 和 `face/gaze`；如果模型自己的表情与内置情绪同名，默认优先用内置定义，除非通过 `native` 标记或 `character.json.emotions` 覆盖。见 [stage.js#L893-L906](https://github.com/ccch1mneyyy/dsh-go/blob/v2.3.3/app/assets/companion/stage.js#L893-L906)。
- 舞台的 `action` 指令：`hop` 是舞台自己的弹跳，不是模型动作；`tail` 是尾巴参数专用，**不要把模型动作命名为 `tail` 或 `hop`**。名字在内置 `ACTIONS`/`character.json.actions` 里时按该定义播放（`motion` 可调用模型动作，`tracks` 是标准参数曲线）；否则尝试 `model.playMotion(name)`。见 [stage.js#L1837-L1853](https://github.com/ccch1mneyyy/dsh-go/blob/v2.3.3/app/assets/companion/stage.js#L1837-L1853)。
- `wave` 不在内置 `ACTIONS` 里；房间首次见面/部分问候会发送 `action: wave`。**若要让问候挥手可见，需要在 `character.json.actions.wave` 或模型 `.motion3.json` 里提供 `wave`**。
- `character.json.actions` 可覆盖/补充内置动作，格式为 `{ "ms": 毫秒, "tracks": { "Param...": [[t0, 值], ...] } }` 或 `{ "motion": "模型动作名" }`；`emotions` 可写 `{ "expression": "表情名", "face": {...}, "gaze": [x,y] }`。见 [companion.md §5](https://github.com/ccch1mneyyy/dsh-go/blob/v2.3.3/docs/design/companion.md)、[docs/live2d §2.3](https://github.com/ccch1mneyyy/dsh-go/blob/v2.3.3/docs/live2d/README.md)。

### 4.2 房间里的自动 vs 模型动作 vs 不能自动映射

| 设计态 | 房间是否自动 | 实现方式 |
|---|---|---|
| 待机（眨眼/呼吸/轻晃） | 是 | 标准参数 + 舞台待机小动作；无需自定义动作 |
| 思考 | 部分自动 | 房间 `mood=thinking` 自动加头微倾/眉毛；真正托腮需要模型自己的动作/表情，由 AI 标记或“动作和表情”试播触发 |
| 工作 | 否 | 必须做模型动作/表情（如 `work`）+ 触发（AI 标记/按钮试播/`character.json.actions` 覆盖内置名）；不会因为宿主 agent 正在用工具而自动播 |
| 完成任务 | 否（按任务状态） | 可做 `happy`/`celebrate` 情绪或动作；AI 回复会触发 `happy`，但没有任务完成就自动庆祝的官方映射 |
| 遇到困难 | 否 | 可做 `confused` 情绪/动作；房间不会因工具失败自动播放 |
| 空闲（听音乐/打瞌睡） | 部分自动 | 3 分钟无触摸自动 `sleeping`（夜间 90 秒）；`yawn`/`stretch` 是舞台待机小动作；戴耳机听音乐需模型自己的动作/表情/道具层，非自动 |
| 多 Agent 协作 | 否 | 做模型动作/表情，由 AI 标记/试播触发；房间没有“工具调用/子代理/蜂群”自动映射 |
| 尾巴摆动 | 条件自动 | 只有模型有尾巴参数或 `character.json.tail` 时才有；小男孩可不做尾巴 |
| 表情：happy/shy/sad/angry/surprised/confused/smug/sleepy/worried/dizzy | 由 AI 回复、触摸、问候或试播触发 | 默认情绪表用标准脸参数；模型可提供更丰富的表情，但需在 `character.json.emotions` 映射或按模型表情名触发 |

**唯一存在的“桌宠状态→伙伴情绪/动作”自动表**在悬浮伙伴 `FLOAT` 分支，不在伙伴小屋。它固定为：`idle→calm/—`、`thinking→confused/tilt`、`working/juggling/sweeping/carrying→calm/nodSmall`、`attention→happy/nod`、`notification→worried/lookUp`、`error→sad/shake`、`sleeping→sleepy/yawn`、`waking→calm/stretch`。而且只有 `character.json`/adapter 明确写出的情绪、动作名才会生效，否则回退 calm/无动作。见 [float.js#L83-L107](https://github.com/ccch1mneyyy/dsh-go/blob/v2.3.3/app/assets/companion/float.js#L83-L107)。**不要把它写成房间的自动行为。**

### 4.3 模型必须/建议提供的层与结构（给小鲸童）

- 一个真正的 `.moc3` + `.model3.json` + 贴图 + 必要 `.exp3.json`/`.motion3.json`；不提交运行库、不提交脚本/HTML/可执行文件。
- 建议至少提供 §2 的 18 个标准参数（可带正确范围），并在 model3 的 `Groups` 里设置 **EyeBlink**（两眼开闭）和 **LipSync**（`ParamMouthOpenY`）。缺少某参数只会让对应行为失效，但会降低“完整伙伴”的完成度。
- 需要头部/身体变形器和眼睛/嘴的变形；推荐层：后发、身体（连帽衫/短裤/袜/鞋/鲸徽）、脸、左右眼、嘴、前发/呆毛；手臂/耳机/平板作为可隐藏层或额外表情/动作资源。唇、眼睑、表情部件分层，避免把整套表情烘焙成单张图。
- `character.json` 建议包含 `schema:1`、`name`、`model`、`author`、`license`、`source`、`framing`、`mark`、`zones`；如要内置表情/动作，再写 `emotions`/`actions`。没有尾巴就不要写 `tail`，也不要留一个会触发尾巴的 `zones`。
- 模型最好把标准表情的 `face` 参数都做成真实变形；`character.json` 可为 `calm/happy/shy/sad/angry/surprised/confused/smug/sleepy/worried/dizzy` 映射到 `.exp3.json` 或额外面部参数，但不要写未验证/未加载成功的资源。
- 试播/验证必须逐项走“动作和表情”、AI 标记、触摸和自动待机；不要只凭模型加载成功就断言动作/表情有效。

## 5. 切回鲸鱼娘与“替换”语义

- 上传/导入新伙伴时，旧伙伴进 `shelf`，新伙伴成为当前；默认鲸鱼娘仍在“更多 → 伙伴”列表中，可点“请她进小屋”切回。**“替换”在这里是切换当前伙伴，不是删除默认角色。**
- 若当前伙伴被“移除素材”，只删该角色文件；聊天记录、记忆、提醒保留（[companion_page.dart#L4274-L4305](https://github.com/ccch1mneyyy/dsh-go/blob/v2.3.3/app/lib/ui/companion/companion_page.dart#L4274-L4305)、[companion_pack.dart](https://github.com/ccch1mneyyy/dsh-go/blob/v2.3.3/app/lib/companion/companion_pack.dart)）。
- 如果鲸娘素材曾被移除，且 App 自带包仍存在，初始页会显示“接她回家”；在本机默认状态中鲸娘已安装。若没有自带包，需要重新提供官方/原素材包。源码只负责本地货架，不保证从网络自动下载。
- 导入/切换完成后，必须实际验证：新伙伴显示；切回鲸娘可见；再切回小鲸童；移除小鲸童只删角色素材且默认鲸娘仍可切回。

## 6. 工具与许可核对

| 工具/资源 | 用途 | 许可/边界 |
|---|---|---|
| DSH Go + 内置 Cubism Core 6.0.1 / Framework 5-r.5 | 导入和显示 Live2D | 运行库由 App 自带，**不随角色包分发**；作者包只放 `character/`；不得替换 runtime |
| Mochi Maker `0.1.1`（含 Mochi2D `0.24.1`） | 我们实测用于生成 moc3 的开源编辑器/CLI | Mochi Maker 为 **MIT**，Mochi2D 为 MIT；仅在本机测试使用，不在最终角色包中；若把工具/源码本身重新分发，需附其 MIT 许可与第三方声明。没有使用其 `samples/mochi` 作为最终模型。 |
| Umamo | 备选 moc3 编辑器 | **GPL-3.0**；本项目未使用；若使用/修改/分发工具本体需评估 GPL 义务 |
| Cubism SDK for Web 5-r.5 下载（`CubismSdkForWeb-5-r.5.zip`） | 仅用于本机把 Mochi Maker 导出的 moc3 交给 Core 6.0.1 做加载测试 | Live2D 专有许可；**不要把 SDK/Core 提交到仓库或打入角色包**；正式运行依赖 DSH Go 自带运行库 |
| Cubism Editor | 传统 Live2D 建模 | 本机未安装，未使用；Oreki-Desktop 也未找到；若安装由使用者接受 Live2D EULA |
| Node/npm 与临时依赖 | 运行 Mochi Maker CLI | 仅测试机临时安装，不进入仓库/角色包；最终模型不含其代码 |
| 像素桌宠包与设计源稿 | 附属成果 | 像素包 CC-BY-4.0（作者听雨）；设计 SVG 源稿 CC0-1.0；与 Live2D 交付分节标注，不混用 |

- 本项目未安装软件到 DSH Go、未修改客户端、未使用默认鲸娘的 moc3 或 Live2D 样例改皮、未调用付费图像生成接口。模型/角色素材的来源和作者需在最终 README/Release 中说明。
- Live2D 的 **Expandable Application** 条款仍按仓库文档属于待确认事项；私有仓库暂不公开。若日后公开仓库/工坊上架，需要再确认分发条款（[docs/live2d §7](https://github.com/ccch1mneyyy/dsh-go/blob/v2.3.3/docs/live2d/README.md)）。
- 不要提交 API Key、SSH 凭据、私人会话日志、设备标识、运行库文件。

## 7. 实机验收清单（待执行，不得预先写成通过）

以下每一项都要在 Oreki-Desktop 或手机上用真实 DSH Go 伙伴小屋做，记录 App 版本、主机、模型 hash；截至本文件尚未执行。

1. **打包静态检查**：`character/` 目录只含 `character.json`、`.model3.json`、`.moc3`、贴图、表情/动作；无 runtime、无脚本；模型由 Core 6.0.1 `Moc.fromArrayBuffer`/`Model.fromMoc` 成功加载（本机工具链已验证测试 moc3，但未验证成品）。
2. **导入**：更多 → 伙伴 → 添加伙伴 → 导入素材包；选择包；无 `companionPackNoModel` 等错误；出现“小鲸童 Deepy Boy”并成为当前角色。
3. **自动驱动**：默认姿态正确、背景透明；眨眼、呼吸；指针移动眼球/头部跟随；头部/身体角度有变化；`ParamBreath` 等不是空参数。
4. **房间 mood**：等待/思考时头微倾、眉毛变化；回复时说话口型；聚焦/voice 时 gaze；3 分钟（夜间 90 秒）自动入睡，触摸唤醒；清晨 `stretch/yawn`（如可模拟）。
5. **触摸**：点 head/face/body/legs 分别触发默认反应；1.1 秒三连戳；在头部拖动摸头；按住 650ms 抱抱；双指缩放；倾斜/摇晃（若设备支持）。分区不能把空白/整图当命中。
6. **动作和表情**：打开“动作和表情”，每条 `.exp3.json`/`.motion3.json` 可试播；AI 回复中的 `[表情:...]`/`[动作:...]` 可触发；至少确认 `wave`（问候）与设计态动作（如工作/协作）是否真实可见。
7. **自动/非自动边界**：确认房间不会把 `working/celebrate/confused/coordinate` 等当作系统状态自动播放；它们若以模型动作/表情实现，必须通过 AI 标记或试播触发。不要把这写成自动联动。
8. **切换回鲸娘**：更多 → 伙伴 → 鲸鱼娘 → 请她进小屋；确认鲸娘显示；再切回小鲸童；移除小鲸童后鲸娘仍可切回；聊天/记忆保留。
9. **性能**：首次加载时间、帧率/降质（`quality` 不应长期掉到 0.5）、内存；WebView/GPU 正常；无崩溃。回放/日志只用于脱敏诊断，不上传敏感内容。
10. **记录**：将上述结果写进 `VERIFICATION`/最终报告；未执行的项目明确标“未实测”，不追溯为通过。

## 8. 权威来源（均基于 v2.3.3，v2.3.0 相关文件同内容）

- 舞台与指令：[app/assets/companion/stage.js](https://github.com/ccch1mneyyy/dsh-go/blob/v2.3.3/app/assets/companion/stage.js)（`STANDARD` 第 192–235 行；每帧驱动第 1045–1219 行；触摸第 1610–1835 行；commands 第 1837–1940 行；ready 第 2690–2712 行）。
- 悬浮态状态映射：[app/assets/companion/float.js](https://github.com/ccch1mneyyy/dsh-go/blob/v2.3.3/app/assets/companion/float.js)（第 83–107 行）。
- 房间页面指令与表情处理：[app/lib/ui/companion/companion_page.dart](https://github.com/ccch1mneyyy/dsh-go/blob/v2.3.3/app/lib/ui/companion/companion_page.dart)。
- 伙伴包导入/货架/切换：[app/lib/companion/companion_pack.dart](https://github.com/ccch1mneyyy/dsh-go/blob/v2.3.3/app/lib/companion/companion_pack.dart)、[app/lib/companion/companion_roster.dart](https://github.com/ccch1mneyyy/dsh-go/blob/v2.3.3/app/lib/companion/companion_roster.dart)。
- 官方 Live2D 指南：[docs/live2d/README.md](https://github.com/ccch1mneyyy/dsh-go/blob/v2.3.3/docs/live2d/README.md)；用户指南：[docs/guide/zh/19-companion.md](https://github.com/ccch1mneyyy/dsh-go/blob/v2.3.3/docs/guide/zh/19-companion.md)。
- 机制/工具链详情与实测：[official-dsh-go-notes.md](official-dsh-go-notes.md) §2–§3.5；官方 SDK 来源和哈希见 [live2d-core-sources-v1.json](https://github.com/ccch1mneyyy/dsh-go/blob/v2.3.3/tooling/companion/fixtures/live2d-core-sources-v1.json)。
