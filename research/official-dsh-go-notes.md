# DSH Go 官方机制调研：伙伴、Live2D、像素宠物与创意工坊

> 调研：疏影（dsh） · 日期：2026-12-24（UTC+8）
> 核对基线：本机 DSH Go App `2.3.3+12231739`（内置 DSH `0.3.0-rc.2`，本机诊断快照 2026-12-24 23:14）；官方仓库 tag `v2.3.3` = `da15c4d81b3c56b58c070838898fcb7a3df33d73`；创意工坊线上能力与目录于同日抓取。
> 本次只做资料核对，未修改客户端、配置或任何既有角色/Agent。

DSH Go 的 README 把自己称为 “A community client for DeepSeek Harness…”，是 DeepSeek Harness 的社区客户端；DSH Go 自己的官方发布渠道是 GitHub 仓库 `ccch1mneyyy/dsh-go` 与 `https://go.chimneys.ai`（见 [README](https://github.com/ccch1mneyyy/dsh-go/blob/v2.3.3/README.md) 与 [更新日志](https://github.com/ccch1mneyyy/dsh-go/blob/v2.3.3/docs/changelog.md)）。下文“官方”指该项目自己的仓库、文档、App 行为和线上工坊服务。

## 0. 结论速览

1. **有两条互相独立的导入通道，不能混用：**
   - **状态桌宠（像素宠物）**：导入 `pack.json`（schema 1）+ 若干 PNG 图集的 ZIP。可完整表达 11 个系统状态和 4 类互动反应，**这条通道能完整落地“小鲸童”的 7 组动作需求**。
   - **伙伴小屋（Live2D）**：导入含 `.model3.json` + `.moc3` 的 Live2D 模型 ZIP。渲染器固定为 Cubism Web Framework 5-r.5 + Core 6.0.1，**不是 GIF/SVG/PNG 序列的播放器**。
2. **只用现有 SVG 素材无法交付“完整伙伴”版本。** 官方没有任何把 SVG、GIF、图片或视频转成 Live2D `.moc3` 的导入/生成机制；AI 适配只对已有模型做参数映射，不会创建模型。要交付伙伴版，必须另有在 Cubism Editor 等工具里做好的、可合法分发的 `.moc3` 模型或 Cubism 工程。
3. **默认角色不会被覆盖。** 用户导入的桌宠 id 统一带 `user-` 前缀，不会覆盖内置 Deepy/鲸娘/小粉鱼；伙伴支持多角色货架，导入新伙伴时旧伙伴下架保留，可在“伙伴”列表里切换回来。满足“保留原有鲸鱼娘并随时切换”的要求，做法是**新增并选择**，不是替换。
4. **创意工坊已上线**（`uploads:true`、`companion:true`），有 `pet` / `companion` / `theme` 三类；浏览、安装、点赞免登录，投稿需登录 GitHub。发布不是本机导入的必要步骤；本机导入完全离线可用。
5. 整个流程**不需要改客户端源码**，也**不需要付费图像接口**；官方导入入口本身不提供任何图像生成功能。

---

## 1. 版本与来源核对

| 项 | 值 | 依据 |
|---|---|---|
| 本机 App | `2.3.3+12231739` · `2.3.3` · `12231739` | 本机诊断快照（设置/关于也可核对） |
| 本机引擎 | DSH `0.3.0-rc.2` · Node 24.22.3 · 运行时 `r17-dsh0.3.0-rc.2-node24.22.3-ubuntu24.04.5` | 本机诊断快照 |
| 源码基线 | tag `v2.3.3`，commit `da15c4d8…` | [releases/tag/v2.3.3](https://github.com/ccch1mneyyy/dsh-go/releases/tag/v2.3.3) |
| 桌宠作者指南 | 规则集 revision 3，schema 1 | [docs/pets/README.md](https://github.com/ccch1mneyyy/dsh-go/blob/v2.3.3/docs/pets/README.md) · [pet-pack.rules.json](https://github.com/ccch1mneyyy/dsh-go/blob/v2.3.3/app/tool/pet-pack.rules.json) |
| Live2D 适配指南 | Cubism Web Framework 5-r.5 + Core 6.0.1；moc3 枚举 1–6 | [docs/live2d/README.md](https://github.com/ccch1mneyyy/dsh-go/blob/v2.3.3/docs/live2d/README.md) |
| 设计规格 | 桌宠、伙伴、工坊 | [docs/design/pets.md](https://github.com/ccch1mneyyy/dsh-go/blob/v2.3.3/docs/design/pets.md) · [companion.md](https://github.com/ccch1mneyyy/dsh-go/blob/v2.3.3/docs/design/companion.md) · [workshop.md](https://github.com/ccch1mneyyy/dsh-go/blob/v2.3.3/docs/design/workshop.md) |
| 用户指南 | 宠物/工坊、伙伴小屋 | [zh/06-pets.md](https://github.com/ccch1mneyyy/dsh-go/blob/v2.3.3/docs/guide/zh/06-pets.md) · [zh/19-companion.md](https://github.com/ccch1mneyyy/dsh-go/blob/v2.3.3/docs/guide/zh/19-companion.md) |
| 线上工坊能力 | `uploads:true` · `companion:true` · kinds `pet/companion/theme` · `maxMocVersion:6` | [capabilities](https://go.chimneys.ai/api/workshop/v1/capabilities)（2026-12-24 抓取） |
| 线上工坊目录 | 131 条：companion 6、pet 120、theme 5 | [workshop.json](https://go.chimneys.ai/market/workshop.json)（抓取时 `generatedAt=2026-12-24T06:14:07Z`，数量会变） |

本机当前伙伴为默认 `whale-girl`（见本机伙伴状态），说明这台手机已有默认伙伴素材与运行库。

---

## 2. 状态桌宠（像素宠物）

### 2.1 入口与包结构

- 入口：**设置 → 宠物 → 选择器最后一格「导入」**，选择 ZIP。同 id 再导入覆盖同一条用户宠物；长按导入的宠物可删除，删的正好是当前选中那只时换回默认宠物。
- **不要从「伙伴小屋 → 导入素材包」导入像素桌宠 ZIP**：伙伴小屋只接受 Live2D `.model3.json` + `.moc3`，会报 `包里没找到 Live2D 模型（.model3.json）`（App 源码 `CompanionPackProblem.noModel` / `companionPackNoModel`）。这两个导入入口彼此独立；像素桌宠导入失败不影响原伙伴包，但界面可能保留该错误提示。
- 来源：[docs/pets/README.md §2/§6](https://github.com/ccch1mneyyy/dsh-go/blob/v2.3.3/docs/pets/README.md)、[docs/guide/zh/06-pets.md](https://github.com/ccch1mneyyy/dsh-go/blob/v2.3.3/docs/guide/zh/06-pets.md)。
- ZIP 结构：`pack.json` 放在**顶层**，或放在**唯一的一层文件夹**里；更深（如 `a/b/pack.json`）不识别。只保留 `pack.json` 和它引用的 PNG，其它文件被丢掉。
- 导入落盘为 `<应用支持目录>/pets/user-<id>/`；用户宠物 id 始终带 `user-` 前缀（源码 `userPetIdFor`），因此不会覆盖内置 `deepy-whale` / `whale-girl` / `pink-fish`。见 [pet_library.dart](https://github.com/ccch1mneyyy/dsh-go/blob/v2.3.3/app/lib/pets/pet_library.dart)。

最小可用示例（摘自作者指南 §2）：

```json
{
  "schema": 1,
  "id": "my-cat",
  "name": "我的猫",
  "author": "作者",
  "license": "CC0-1.0",
  "source": "https://example.com/my-cat",
  "pixelArt": true,
  "scale": 1,
  "canvas": { "w": 32, "h": 32 },
  "anchor": { "x": 16, "baseline": 28 },
  "contentBox": { "x": 4, "y": 8, "w": 24, "h": 20 },
  "animations": {
    "idle": {
      "sheet": "idle.png", "frameW": 24, "frameH": 20, "cols": 2,
      "box": { "x": 4, "y": 8, "w": 24, "h": 20 },
      "frames": [{ "i": 0, "ms": 400 }, { "i": 1, "ms": 400 }]
    }
  },
  "states": { "idle": ["idle"] },
  "reactions": { "tapLeft": "idle", "tapRight": "idle" }
}
```

只做 `idle` 也能跑；缺失的状态自动回落到 `states.idle[0]`。

### 2.2 状态名（官方唯一枚举）

状态名是 `pack.json` 里 `states` 的键，来自 Clawd on Desk 的命名；当前 App 的枚举见 [pet_state.dart#L14-L28](https://github.com/ccch1mneyyy/dsh-go/blob/v2.3.3/app/lib/pets/pet_state.dart#L14-L28)：

| 状态名 | 何时出现 | 类型 | 对应“小鲸童”需求 |
|---|---|---|---|
| `idle` | 范围内没有在跑的轮 | 持续 | 待机：眨眼、轻晃 |
| `thinking` | 等模型、推理、重试 | 持续 | 思考：歪头、托腮 |
| `working` | 工具运行 / 回复流式输出；按全局运行中对话数分 1 / 2 / 3+ 档 | 持续，可 `tiers` | 工作：操作电脑/平板 |
| `juggling` | 有子代理在跑；按子代理数分 1 / 2+ 档 | 持续，可 `tiers` | 多 Agent 协作：拿平板指挥 |
| `sweeping` | 正在压缩上下文 | 持续（`autoReturn` 300 秒兜底） | 可选：整理/收拾动作 |
| `notification` | 有待确认或待回答的事 | 持续到处理完 | 可选：举手等候 |
| `attention` | 一轮完成，且 1.5 秒内没有开始新一轮 | 一次性 | 完成任务：举双手欢呼 |
| `error` | 一轮失败（引擎重启/断线不算） | 一次性 | 遇到困难：挠头、困惑 |
| `carrying` | 源码在导入宠物包期间置位（导入结束复位） | 一次性，优先级 4 | 可留空回落；见下方差异说明 |
| `sleeping` | 空闲且 60 秒没触摸（`sleep.afterMs` 可调） | 持续 | 空闲：打瞌睡 |
| `waking` | 睡着时被触摸或来了事件 | 一次性（`wakeMs`） | 醒来（可选） |

**不是状态、不能当 `states` 键用的名字：**

- `roam`：不是 `PetStateName`（11 态枚举里没有），是空闲时的游走动画，配置在 `roam: {anim, faces}`。`faces` 取 `left`/`right`/`front`。注意 2.3.3 内置 `deepy-whale/pack.json` 的 `states` **也额外列出** `"roam": ["roam-hop"]`（官方允许未知键、但状态机不会把它当 mood 选中）；项目包若照内置包同写法写 `states.roam` 不会影响校验，README 应注明它是游走别名而非系统状态。
- 互动反应：`reactions` 的键为 `tapLeft` / `tapRight` / `tickle` / `drag`，可选 `annoyed`；值是该包里的动画名。动画名可以随意起（`typing`、`celebrate`…），状态和反应通过名字引用。
- `idlePool`：空闲小动作池（例如“戴上耳机听歌”），随机间隔默认平均 120 秒、45–300 秒；基础待机仍是 `states.idle[0]`。
- `bonus`：非 `idle` 状态的彩蛋（进入状态时按概率播一段）。
- `tiers`：`working` / `juggling` 的档位动画。

**优先级与一次性态**（[pet_mood.dart](https://github.com/ccch1mneyyy/dsh-go/blob/v2.3.3/app/lib/pets/pet_mood.dart)）：`error` 8 > `notification` 7 > `sweeping` 6 > `attention` 5 > `carrying`=`juggling` 4 > `working` 3 > `thinking` 2 > `idle`=`waking` 1 > `sleeping` 0。一次性态至少显示 `minDisplay`，到 `autoReturn` 后回到当前持续态；默认值：`attention` 5200 / `error` 4800 / `sweeping` 5600 / `notification` 3200 / `carrying` 3200 / `working` 1000 / `thinking` 1000（ms）；`autoReturn`：`attention` 5200 / `error` 4800 / `sweeping` 300000 / `carrying` 3200；`notification` 永远持续到处理完。

**官方文档与 2.3.3 源码的差异：** [docs/pets/README.md §5](https://github.com/ccch1mneyyy/dsh-go/blob/v2.3.3/docs/pets/README.md) 把 `carrying` 写成“预留，当前不会被触发”；但 2.3.3 的 [pet_signals.dart](https://github.com/ccch1mneyyy/dsh-go/blob/v2.3.3/app/lib/pets/pet_signals.dart) 在 `import()` 里会把它置为 true，导入结束（含失败）复位。实际在设置页导入时聊天页宠物不可见，用户通常看不到这个状态；制作时给个“拿东西”的动画或直接回落 `idle` 都可以，不必为它单独设计主视觉。

### 2.3 “小鲸童”建议的动画映射

| 需求 | 建议实现 |
|---|---|
| 待机（眨眼、轻晃） | `idle` 循环；可加 `idlePool`（如“听音乐”“左右张望”） |
| 思考（歪头、托腮） | `thinking` |
| 工作（操作电脑/平板） | `working`，用 `tiers` 做 1/2/3+ 对话数变化 |
| 完成任务（双手欢呼） | `attention` |
| 遇到困难（挠头、困惑） | `error` |
| 空闲（戴耳机听音乐、打瞌睡） | 打瞌睡用 `sleeping`；听音乐放 `idlePool` 或反应/彩蛋，**官方没有单独的“听音乐”状态名** |
| 多 Agent 协作（拿平板指挥） | `juggling`，用 `tiers` 做 1/2+ 子代理数变化 |
| 点按/挠痒/拖动 | `reactions.tapLeft` / `tapRight` / `tickle` / `drag` |
| 可选系统态 | `sweeping`（压缩）、`notification`（待确认）、`waking`（醒来）；`carrying` 可省略 |

### 2.4 推荐的包格式（像素桌宠）

- **一个 ZIP + `pack.json`（schema 1）+ 平铺 PNG 图集**。动画名自定义；`states` 必须是非空映射且包含非空 `idle`。
- 每段动画：`sheet`、`frameW`/`frameH`、`cols`、`box`、`frames: [{i, ms}]`。`frameW = trunc(box.w × scale)`、`frameH = trunc(box.h × scale)`（按 Float32 计算后截断），最省事的做法是 `box` 宽高和 `scale` 都用整数。
- 像素画推荐 `pixelArt: true`、`scale: 1`、1x 美术像素排整像素；App 按整数倍放大（每美术像素占整数物理像素）。非像素画（抗锯齿/亚像素）才用 `pixelArt: false`。宠物显示高度由 **App 的“设置 → 宠物 → 大小”** 决定：小 22dp / 标准 30dp / 大 40dp / 自定义 15–90dp（标准的 50%–300%）；App 按 `contentBox.h`（待机身体框）作为定档基准并计算缩放系数。`canvas` 和透明留白不决定显示高度；**不要靠放大 canvas 让宠物变大**，也不用把 `contentBox.h` 故意写得比实际身体小来伪装放大（会破坏气泡定位和默认命中区）。`pixelArt: true` 时缩放取整数物理像素，切换该标志会改变实际取整后的高度，必须真机对照。
- `baseline` 是脚线（身体最低不透明行下沿，不含阴影）；`anchor.x` 是身体中心/镜像轴；`contentBox` 是待机身体框，也是默认命中框。
- 建议补上 `roam`、`sleep`、`reactions`、`tiers`、`idlePool`，让空闲、游走、多 Agent 档位都真实生效。
- 图集里相同帧只存一格，用 `frames[].i` 复用；**最终图必须是 PNG**，APNG 会被拒。
- 上工坊时 `author`、`license`、`source` 必填；`id` 需符合 `^[a-z0-9]+(-[a-z0-9]+)*$` 且 ≤40 字符；许可只能从白名单选（见 §4）。
- 官方规则原文：[docs/pets/README.md](https://github.com/ccch1mneyyy/dsh-go/blob/v2.3.3/docs/pets/README.md) §1–§4；实现解析见 [pet_pack.dart](https://github.com/ccch1mneyyy/dsh-go/blob/v2.3.3/app/lib/pets/pet_pack.dart)。

### 2.5 硬性限制（本机导入 + 工坊）

| 项 | 本机导入 | 官方依据 |
|---|---|---|
| ZIP 大小 | ≤ 64 MiB；声明展开总量 ≤ 64 MiB；条目（含目录）≤ 256 | pet-pack.rules.json revision 3 |
| `pack.json` | ≤ 256 KiB；UTF-8 无 BOM；JSON 深度 ≤ 64（导入门更严：≤ 60）；拒重复键、非有限数、孤立代理字符 | 同上 |
| 图集数量 | ≤ 64 张 | 同上 |
| 单张图 | 压缩后 ≤ 8 MiB；每边 ≤ 4096 px；解码 RGBA `w×h×4` ≤ 16 MiB | 同上 |
| 图集合计 | ≤ 48 MiB | 同上 |
| PNG | 必须完整合法；CRC、IDAT、zlib 精确结束；无尾随数据；**拒绝 APNG**、未知关键块 | docs/pets §4.3 |
| 名称 | 平铺、无目录、`.png` 结尾、≤120 UTF-16 码元、不以 `.` 开头、不含 `/`、`\`、NUL；NFC + casefold 后不得重名 | docs/pets §1 |
| ZIP 条目 | 仅普通文件/目录；不加密；仅 store/deflate；拒绝符号链接与路径穿越；不使用不安全绝对路径 | docs/pets §1 |
| 数值 | `i`/`ms` 等必须整数（`i`≥0、`ms`≥1）；`scale` 1–4096；`frameW`/`frameH`/`cols` 1–4096；`canvas` 1–2³⁰ | pet-pack.rules.json · appImportCompatibility |
| 工坊上传 | 压缩包 ≤ 50 MiB；展开 ≤ 256 MiB；服务端 `petEntries` ≤ 256 | 线上 capabilities |

### 2.6 现有工具能做什么

- 官方技能 `pet-theme`（随 App 安装，脚本也是官方仓库 `app/tool/` 的副本）可以把素材目录转成上述 schema 1 包：
  - 输入：Clawd on Desk 主题（`theme.json` + assets）、GIF / APNG / WebP / PNG 图片（一个文件一个动画，按文件名中英文关键词认状态）、逐帧目录（`walk/01.png`、`hello_01.png` 等）、Aseprite JSON + 图集 PNG、单张图片（静态待机）。
  - 输出：`pack.json` + PNG 图集，并自动保持像素画锐利或为非像素画生成 144 画布。
  - 边界：**不直接接受 SVG 作为输入**（需要先用本机工具把 SVG 栅格化为 PNG 帧）；整张精灵表需先拆帧或导出 Aseprite JSON；一个目录只放一种素材。来源：[app/assets/skills/pet-theme/SKILL.md](https://github.com/ccch1mneyyy/dsh-go/blob/v2.3.3/app/assets/skills/pet-theme/SKILL.md)。
- Codex Pet 兼容导入：没有 `pack.json` 但有 `pet.json` 时自动转换，v1 图集 1536×1872（默认 8×9 格，每格 192×208），v2 图集 1536×2288（固定 8×11 格）；只支持 PNG 或静态 WebP。状态映射为 `thinking→waiting`、`working/juggling/sweeping/carrying→running`、`notification→waiting`、`attention→review`、`error→failed`、`sleeping→idle` 首帧、`waking→jumping`、`roam→running-right`、`tapLeft/tapRight→waving`、`tickle→jumping`、`drag→running-right`，会弹出降级提示。来源：[docs/pets/README.md §7](https://github.com/ccch1mneyyy/dsh-go/blob/v2.3.3/docs/pets/README.md)。这是兼容通道，不是本项目首选；首选原生 schema 1。

---

## 3. 伙伴小屋（Live2D）

### 3.1 入口与多角色切换

- 进入：对话列表顶部的**切换模式 → 伙伴小屋**。首次进入/移除素材后是引入页；在 **更多 → 伙伴 → 添加伙伴** 中可选 **导入素材包** 或 **去创意工坊找一位**。来源：[docs/guide/zh/19-companion.md](https://github.com/ccch1mneyyy/dsh-go/blob/v2.3.3/docs/guide/zh/19-companion.md)、[companion_page.dart#L4274-L4305](https://github.com/ccch1mneyyy/dsh-go/blob/v2.3.3/app/lib/ui/companion/companion_page.dart#L4274-L4305)。
- 2.3.3 源码已支持**多伙伴货架**：当前小屋角色（`pack/`）与其它已安装角色（`shelf/`）分别保存；“伙伴”列表可点一位**请她进小屋**来切换，旧角色自动下架保留；移除只删选中角色文件，记忆和提醒保留。界面文案见 [app_zh.arb#L6400-L6405](https://github.com/ccch1mneyyy/dsh-go/blob/v2.3.3/app/lib/l10n/app_zh.arb#L6400-L6405)（“伙伴 / 正在小屋里 / 添加伙伴 / 请她进小屋 / 从手机上移除”）。
- 因此保留默认鲸娘的方式是：**不动默认角色，只新增并选择新伙伴**；切换后默认角色仍在列表中。
- 源码会区分“完整包”（`runtime/` + `character/`）与“只有角色”的包；作者发布应只提供 `character/`。2.3.3 本地安装若发现缺运行库，会先用 App 自带的素材补运行库再安装模型；官方指南的“必须先装过完整包”是较保守的描述。本机已有默认 `whale-girl`，不存在此问题。

### 3.2 包格式与限制

- **格式：Live2D Cubism 3+ 模型，强制 `.moc3`**；渲染器固定为 **Cubism Web Framework 5-r.5 + Core 6.0.1**，作者不能替换运行库，也不能自带脚本。来源：[docs/live2d/README.md §1](https://github.com/ccch1mneyyy/dsh-go/blob/v2.3.3/docs/live2d/README.md)。
- 推荐 ZIP（本地导入也接受“模型文件夹直接打 zip”）：

```
my-model.zip
├─ character/
│  ├─ character.json          # 强烈建议；本地缺省会自动生成
│  ├─ my.model3.json          # 必需
│  ├─ my.moc3
│  ├─ textures/ …
│  ├─ expressions/*.exp3.json # 可选
│  ├─ motions/*.motion3.json  # 可选
│  └─ adapter.json            # 可选，预置适配表
└─ runtime/                   # 仅官方完整包可带，摘要固定；作者包不要带
```

- 本地导入硬限制：解压后 **≤ 400 MB、≤ 4000 个文件**；`character/` 只收 `.json .moc3 .png .jpg .jpeg .webp .wav .mp3 .txt .md`；拒绝 `..`、绝对路径、反斜杠、NUL、符号链接和归一化后重名文件；文件名大小写/Unicode 归一冲突会被拒。来源：[companion_pack.dart](https://github.com/ccch1mneyyy/dsh-go/blob/v2.3.3/app/lib/companion/companion_pack.dart)·[docs/live2d §2.1](https://github.com/ccch1mneyyy/dsh-go/blob/v2.3.3/docs/live2d/README.md)。
- 模型兼容：只认 `.moc3`，moc 版本枚举 **1–6**；Cubism 2 的 `.moc` + `model.json` 明确不支持；更新的 moc 会报“版本太新”。`.cmo3`、`.psd`、`.clip` 等会被忽略。
- 图片能按扩展名收进来，但必须真的能解码；坏图会让舞台整体加载失败。
- 运行库（`runtime/`）存在时按 App 写死的摘要校验；作者只要提供 `character/`。创意工坊的伙伴包也不允许带运行库或 `index.json`。

### 3.3 `character.json` 与 `adapter.json`

`character.json` 放在 `character/` 根（即 ZIP 的 `character/character.json`）。本地均可省略，但强烈建议提供；上工坊时 `schema=1`、`name`、`model`、`author`、`license`、`source` 都是必需且会核对一致性。字段来源：[docs/live2d/README.md §2.3](https://github.com/ccch1mneyyy/dsh-go/blob/v2.3.3/docs/live2d/README.md)：

| 字段 | 含义 |
|---|---|
| `schema` | 固定 `1` |
| `model` | 相对 `character/` 的 `.model3.json` 路径；缺省取第一个 `.model3.json` |
| `name` / `author` / `license` / `source` | 显示与工坊元数据；本地可省，工坊必填 |
| `framing` | `{zoom, y}` 默认取景；`zoom` 建议 0.3–3 |
| `mark` | `[x, y]` 漫符出现位置（模型坐标） |
| `tail` | 尾巴参数 ID 数组（从根到尖） |
| `zones` | 触摸分区 `{id, from, to, xFrom?, xTo?}`；`id` ∈ `head/face/body/tail/legs`；坐标在模型矩阵之后、相机之前；`0 ≤ from < to ≤ 1` |
| `emotions` | 情绪 → `{expression, face, gaze}`，与内置情绪表合并 |
| `actions` | 动作名 → `{ms, tracks}` 曲线，与内置动作表合并 |

`adapter.json` 是**数据映射表**，由 App 的 AI 适配或作者预置写入，格式版本 `app-local-adapter-v1`：

```json
{
  "adapter": 1,
  "moc": "<moc3 文件的 SHA-256（小写十六进制）>",
  "params": { "ParamAngleX": { "id": "PARAM_ANGLE_X" } },
  "emotions": { "happy": { "face": { "ParamEyeSmile": 1 } } },
  "actions": { "wave": { "motion": "挥手" } },
  "zones": [{ "id": "head", "from": 0.02, "to": 0.19 }],
  "tail": ["PARAM_TAIL"],
  "notes": "一句话说明做了什么"
}
```

关键边界（[docs/live2d §4](https://github.com/ccch1mneyyy/dsh-go/blob/v2.3.3/docs/live2d/README.md)）：

- `params` 只能使用 18 个标准参数名：`ParamAngleX`、`ParamAngleY`、`ParamAngleZ`、`ParamBodyAngleX`、`ParamBodyAngleY`、`ParamBodyAngleZ`、`ParamBreath`、`ParamEyeLOpen`、`ParamEyeROpen`、`ParamEyeBallX`、`ParamEyeBallY`、`ParamEyeSmile`、`ParamMouthOpenY`、`ParamMouthForm`、`ParamBrowLY`、`ParamBrowRY`、`ParamBrowLAngle`、`ParamBrowRAngle`；`id` 必须是体检报告中存在、且不在保护名单里的参数；`scale` 非零、`|scale|≤1000`；`offset` 有限、`|offset|≤1000`。
- `emotions` 只接受 `calm/happy/shy/sad/angry/surprised/confused/smug/sleepy/worried`（10 个）；`face` 只能用上述标准参数并按语义域夹值；`ParamEyeLOpen/ROpen` 不接受（会被眨眼覆盖）；`expression`/`motion` 只能选 App **已验证效果**的资源（`verifiedEffects`，默认空，没有证据就不能写）。
- `actions` 为 12 个动作名：`nod`、`nodSmall`、`shake`、`tilt`、`tiltLeft`、`lookUp`、`recoil`、`duck`、`sway`、`stretch`、`yawn`、`wave`；`motion` 同样要已验证效果。
- `zones` 只能复制体检报告里已有几何；空数组会被拒；`tail` 必须存在且名字像尾巴或在尾巴名单里。
- `moc` 必须是 moc3 的 SHA-256；对不上会删掉整份适配表重新适配。
- **不写** `framing`、`pose`、`toggles`、代码、URL 或任何未知顶层字段；不控制服装、水印、署名、透明度、声音、事件；不能凭空造触摸区；没有截图/像素级验收。
- 当前 App **不保证自动多轮重试**：用户可在“适配这个模型”里写一句“哪里不对”手动再试，或“撤销适配”。（`companion-adapt` 技能默认只输出一个候选表；它不会下载或生成模型。）

### 3.4 伙伴的状态名、情绪、动作

**舞台内部 mood（`stage.js` 的 `life.mood`）**：`idle` / `listening` / `thinking` / `speaking` / `sleeping`。另有“小屋活动” `idle` / `snack` / `play` / `rest`（喂点心、玩泡泡、歇息，对应 `home.activity`）。来源：[stage.js](https://github.com/ccch1mneyyy/dsh-go/blob/v2.3.3/app/assets/companion/stage.js)（mood 定义、`known = ['idle','snack','play','rest']`）。

**内置情绪名（`DEFAULT_EMOTIONS`）**：`calm`、`happy`、`shy`、`sad`、`angry`、`surprised`、`confused`、`smug`、`sleepy`、`worried`、`dizzy`（`dizzy` 仅在舞台/模型内可用，适配契约的 10 个情绪不含它）。见 [stage.js#L113-L150](https://github.com/ccch1mneyyy/dsh-go/blob/v2.3.3/app/assets/companion/stage.js#L113-L150)。

**内置动作名**：`stage.js` 的 `ACTIONS` 有 11 个：`nod`、`nodSmall`、`shake`、`tilt`、`tiltLeft`、`lookUp`、`recoil`、`duck`、`sway`、`stretch`、`yawn`。契约和回复层另外还有 `wave`、`hop`、`tail`、`hum` 等；其中 `wave` 在默认 `whale-girl.character.json` 里作为模型动作定义（`character.json` 的 `actions`），`hop`/`tail` 等是舞台内置/交流命令。另见 [companion_adapt_contract.dart#L60-L80](https://github.com/ccch1mneyyy/dsh-go/blob/v2.3.3/app/lib/companion/companion_adapt_contract.dart#L60-L80) 与 [companion_reply.dart](https://github.com/ccch1mneyyy/dsh-go/blob/v2.3.3/app/lib/companion/companion_reply.dart)。中文别名包括“点头/摇头/歪头/抬头/低头/挥手/跳一下/摇尾巴”。

**桌宠状态 → 伙伴舞台的对应**（[docs/design/companion.md §5](https://github.com/ccch1mneyyy/dsh-go/blob/v2.3.3/docs/design/companion.md)）：

| 桌宠状态 | 伙伴情绪/动作 |
|---|---|
| `idle` | `calm` |
| `thinking` | `confused` / `tilt` |
| `working` / `juggling` / `sweeping` | `calm` / `nodSmall` |
| `attention` | `happy` / `nod` |
| `notification` | `worried` / `lookUp` |
| `error` | `sad` / `shake` |
| `sleeping` | `sleepy` / `yawn` |
| `waking` | `calm` / `stretch` |

**限制：** 伙伴没有“待机/思考/工作/完成/困难/空闲/协作”这些可自定义的新状态键。App 自动用的是上表的固定映射；模型自己的 `.exp3.json` / `.motion3.json` 会列在“动作和表情”里，由用户开关、改名，AI 回复时用 `[表情:名字]` / `[动作:名字]` 标记触发（每类最多教 AI 24 条，按列表顺序）。所以伙伴版想表现“拿平板指挥”等，主要靠**模型自带表情/动作 + 角色设定的 AI 标记**，而不是新增系统状态。

### 3.5 完整伙伴版的可行格式与不可行项

**可行（前提是已有合法 `.moc3`）：**

- 在 Cubism Editor 等工具里制作原创男孩模型（需包含 `ParamAngleX/Y/Z`、`ParamEyeLOpen`、`ParamMouthOpenY` 等核心参数；想被自动适配更好）。导出 `.moc3` + `.model3.json` + 贴图 + 表情/动作。
- 打包 `character/`，写 `character.json`（元数据、`model`、`framing`、`zones`、`tail`、`emotions`、`actions`）。可选 `adapter.json`。
- 想上工坊：`character.json` 元数据齐全且一致；只放 `character/`；再加 `character/preview.png`。
- 授权：模型素材必须原创或已获授权；Live2D 的 **Expandable Application** 条款（允许加载任意模型的应用）在仓库文档里仍被标为“待确认”，公开分发第三方/原创模型到工坊前需先确认 Live2D 条款。来源：[docs/live2d §7](https://github.com/ccch1mneyyy/dsh-go/blob/v2.3.3/docs/live2d/README.md)。

**不可行/会被拒：**

- 不能把 SVG、GIF、PNG 或视频作为伙伴导入；必须 `.moc3`。
- 官方没有从零生成 `.moc3`、把矢量/图片转 Live2D、或“AI 画一个 Live2D 模型”的机制；`companion-adapt` 只对已有模型做参数映射。
- 不能替换/修改 Cubism 运行库；不能在 `character/` 放脚本、HTML、可执行文件；不能放 `runtime/` 除非与 App 钉死的摘要完全一致（作者包应只放 `character/`）。
- 不支持 Cubism 2、moc 版本 >6、旧 `.moc` + `model.json`。
- 不能控制服装、水印、署名、透明度、声音/事件；不能凭空造触摸区；AI 适配不能添加未验证的表情/动作。
- 没有像素级自动验收；最终外观只能在真机看。

**补充（2026-12-24 外部检索，不属 DSH Go 官方机制）：** 社区存在可写 `.moc3` 的开源 Live2D 兼容工具，例如 [Mochi Maker](https://github.com/waifucave/Mochi-Maker)（MIT；CLI / agent API；README 声称可导出 moc3 版本 3–6，支持 PSD / OpenRaster / PNG 文件夹导入、自动建网格和绑定）与 [Umamo](https://github.com/umamoorg/umamo)（alpha；支持 moc3/cmo3 读写，暂无动画功能）。这可能为“从原创分层稿新做一个完整伙伴”提供路线，但**不是官方机制**：与 DSH Go 的 Cubism Core 6.0.1 兼容性、在 App 舞台的实际加载/动作、Live2D 授权条款都未在本项目验证。它不能把现有 7 张 SVG 或像素图集直接变成可用 moc3，也不能拿截图里默认 `鲸鱼娘` 的 moc3 或 Live2D 样例模型改皮代替原创。

**本机实测补充（2026-12-24 夜）：** 
- 在手机 Linux 环境（Node 24.22.3）克隆并构建了 Mochi Maker `0.1.1` CLI（`npm ci`、`npm run build` 成功）。
- 用 CLI `new` 建项目、`import` 单张透明 PNG、`validate --export`（通过）、`export --moc-version 6` 成功，产出 `model.moc3`（MOC3 头，moc 版本 6）、`model.model3.json`、贴图与 `model.cdi3.json`。该测试模型只有 1 个 mesh、0 个参数，**不是交付角色**，只用于验证导出链路。
- 从 DSH Go 仓库 fixture 给出的官方 SDK 地址下载了 `CubismSdkForWeb-5-r.5.zip`（SHA-256 `67064a7f…df06ba0`，与 `live2d-core-sources-v1.json` 记录一致），用其中 `live2dcubismcore.min.js`（Core 6.0.1，SHA-256 `8741f739…3ed5435`）加载 Mochi Maker 导出的 moc3：`Moc.fromArrayBuffer` 成功，`Model.fromMoc` 成功（0 参数、1 part、1 drawable）。这说明该工具**能够产出官方 Core 6.0.1 可加载的 moc3**，不再是“没有 moc3 工具”的阻塞。
- 仍未验证：是否能在 DSH Go 伙伴小屋 WebView（stage.js + Flutter 注入）里正常显示、参数/表情/动作是否生效、真机 GPU/帧率与内存。要把测试模型用于 App 需要先做分层、绑定标准参数与 `character/` 打包；当前原角色仍是 7 张扁平 SVG，不能直接绑定。

---

## 4. 创意工坊

### 4.1 线上能力（2026-12-24 抓取）

- 地址：[go.chimneys.ai](https://go.chimneys.ai)（工坊与下载站同域）。线上能力：[capabilities](https://go.chimneys.ai/api/workshop/v1/capabilities) 返回 `features.uploads=true`、`features.companion=true`；`kinds=["pet","companion","theme"]`；`licenses` 为 `CC0-1.0`、`CC-BY-4.0`、`CC-BY-SA-4.0`、`MIT`、`Apache-2.0`、`BSD-2-Clause`、`BSD-3-Clause`、`LicenseRef-Author-Permission`；`maxMocVersion=6`。
- 分类：`pet` = `ai/game/animal/anime/original/other`；`companion` = `dsh/fandom/original/other`；`theme` = `minimal/glass/retro/fandom/other`。
- 线上限制：`archiveBytes=50 MiB`、`expandedBytes=256 MiB`、`companionMemberBytes=32 MiB`、`companionEntries=1000`、`petEntries=256`。另有公开预览限制：PNG、≤512×512、≤262144 像素、≤2 MiB。
- 目录抓取时：131 条作品（companion 6、pet 120、theme 5），说明伙伴类已实际上架；个别文档仍写“伙伴工坊尚未上线”，以线上 capabilities/目录为准。
- 接口与校验规则：[services/share-worker/docs/workshop-api.md](https://github.com/ccch1mneyyy/dsh-go/blob/v2.3.3/services/share-worker/docs/workshop-api.md)、[docs/design/workshop.md](https://github.com/ccch1mneyyy/dsh-go/blob/v2.3.3/docs/design/workshop.md)。

### 4.2 使用与投稿

- 入口：主题设置的“主题创意工坊”、宠物设置、伙伴小屋的“创意工坊”。浏览、点赞、预览、安装免登录；**投稿、查看/撤回我的投稿、举报**需要 GitHub 登录（Device Flow，只读公开用户名与账号编号）。来源：[docs/guide/zh/06-pets.md](https://github.com/ccch1mneyyy/dsh-go/blob/v2.3.3/docs/guide/zh/06-pets.md)。
- 投稿：选本机主题包、自导宠物、当前伙伴，或“从文件选择”ZIP；填名称（其余可自动补全）、分类、标签；勾选“我确认自己有权分享这份内容”后提交；格式检查通过即上架。投稿状态枚举：`draft` / `pending` / `approved` / `rejected` / `withdrawn`。
- 字段：`id` 小写字母/数字/连字符、≤40、形如 `^[a-z0-9]+(-[a-z0-9]+)*$`；`version`、`minApp` 为 SemVer；中英标题都非空且 ≤120 字符；`author` ≤256；`license` 必须在上述白名单；`source` 必须 `https://` 链接、≤2048、不含空白和用户信息；`description` ≤512；`tags` ≤8 个、每个 ≤32 字符、不重复。
- 宠物预览：默认取 `states.idle[0]` 动画首帧 `frames[0].i` 编码 PNG（长边 >512 时旧工坊不支持缩小，可关掉预览仍投稿）；伙伴预览只认 ZIP 里精确的 `character/preview.png`，不猜图。
- 发布不是本地导入的前提：自用只需在 App 里选中 ZIP 导入即可，不必登录 GitHub。

### 4.3 本项目是否要上工坊

- 本任务目标是“导入 DSH Go 并验证”，**不上工坊也能完成**。
- 如果后续要上工坊：
  - 像素桌宠：许可建议按素材实际授权选（本工作区 SVG 素材标注 `CC0-1.0`）；`source` 需要真实可公开的 `https://` 地址（仓库、发布页或项目页），本地自用导入可以不填；分类可选 `original`。
  - 伙伴：只有拿到合法 `.moc3` 且 `character.json` 元数据齐全时才可能通过；还需处理 Live2D 条款确认。
  - 工坊伙伴包只收 `character/`，不得带 `runtime/` 或 `index.json`。

---

## 5. 对“小鲸童”项目的落地建议

1. **先交付可验证的像素桌宠包**：用官方 schema 1，PNG 图集（不从 SVG 直接导入；先把 SVG 帧栅格化），至少覆盖 `idle`、`thinking`、`working`、`juggling`、`attention`、`error`、`sleeping`，推荐再补 `sweeping`、`notification`、`waking`、`roam` 和 `reactions`。这已经能让它在 DSH Go 里的“待机/思考/工作/完成/困难/空闲/多 Agent 协作”全部有对应动画。
2. **保留默认角色**：不要把包 id 做成内置 id（用户 id 会被加上 `user-`，不会被覆盖）；安装后只是多了一只可选宠物；伙伴版则是在“伙伴”列表里新增并切换，默认鲸娘留在列表中可随时切回。
3. **完整伙伴版的真实门槛**：当前可用素材是 SVG，不能作为伙伴导入。若必须交付完整伙伴版，需要另行准备一个有授权的 Live2D `.moc3` 模型（Cubism 工程），并写 `character/character.json` + 可选 `adapter.json`；没有任何官方快捷路径可以从现有位图/矢量图生成它。**这一点应在整合/验收前明确，不要把 SVG 或 GIF 命名为“完整伙伴版”交付。**
4. **推荐验证步骤**：
   - 像素桌宠：设置 → 宠物 → 导入 ZIP → 选择新宠物；看待机、点按左右/连点/拖动；发消息看 `thinking`/`working`；开子代理看 `juggling`；完成看 `attention`；故意失败看 `error`；空闲 60 秒看 `sleeping`；调三档大小/自定义；开 App 外显示检查悬浮窗；确认默认三只仍在可切换。
   - 伙伴：更多 → 伙伴 → 添加伙伴 → 导入素材包；确认舞台加载、表情/动作、适配结果；在“伙伴”列表切回鲸娘再切回新伙伴；确认默认角色仍可“接她回家”。
5. **不改客户端、不碰 Agent 配置**：两条导入通道都是 App 自带功能，无需安装 Cordis 插件、修改 DSH Go 源码或改动现有 Agent 配置。

---

## 6. 不可行项汇总（给设计/验收的明确边界）

| 不可行/不支持 | 原因/替代 |
|---|---|
| 把 SVG/GIF/PNG 序列/图片当“完整伙伴”导入 | 伙伴只认 Live2D `.moc3`；没有官方转换；替代：像素宠物通道（需 PNG 图集） |
| 把像素桌宠 ZIP 放进「伙伴小屋 → 导入素材包」 | 该入口只收 Live2D `.model3.json` + `.moc3`，会报“包里没找到 Live2D 模型（.model3.json）”；像素桌宠必须走「设置 → 宠物 → 导入」 |
| 用 AI 生成一个 Live2D 模型 | 官方无此机制；AI 适配只映射已有模型参数 |
| 新增自定义宠物状态名（如 `music`、`coordinate`） | `states` 里未知键可以被写入但永远不会被系统选中；需使用 11 个官方状态名 + `idlePool`/`bonus`/`tiers`/`reactions` |
| 把 `roam` 当第 12 个系统状态 | `roam` 不是 `PetStateName`；是游走动画配置。内置包会在 `states` 里额外列 `roam` 作为别名（不参与状态机），但 README/验收不应把它算进 11 个系统状态 |
| 在像素宠物包中放入 APNG | 导入门明确拒收；改存平铺 PNG 帧 |
| 像素宠物包直接用 SVG 输入 | 官方 pet-theme 工具不直接读 SVG；先栅格化为 PNG 帧/目录 |
| 覆盖内置默认宠物/鲸娘 | 用户宠物 id 带 `user-` 前缀，内置资源不会被覆盖；只能新增并切换 |
| 改/替换 Live2D 运行库 | 摘要写死校验，作者包只放 `character/` |
| Cubism 2 `.moc`/`model.json`、moc 版本 >6 | App 明确拒绝；需用 Cubism Editor 重新导出兼容 moc3 |
| 在包中运行脚本/HTML/任意代码 | 只收数据文件；安全边界明确禁止 |
| 匿名投稿、用白名单外许可、填非 `https://` 来源 | 工坊规则要求；本地导入不受这些限制，但上工坊必填 |
| 通过 AI 适配创造新表情/动作/触摸区 | 只能使用已验证资源与已有几何；否则输出空表是正常结果 |
| 只靠几张图就声称“完整伙伴已验证” | 必须真机导入舞台检查；没有自动像素级验收 |

---

## 7. 可核验来源清单

**文档/规则**
- [docs/pets/README.md（像素宠物作者指南）](https://github.com/ccch1mneyyy/dsh-go/blob/v2.3.3/docs/pets/README.md)
- [docs/live2d/README.md（Live2D 适配指南）](https://github.com/ccch1mneyyy/dsh-go/blob/v2.3.3/docs/live2d/README.md)
- [app/tool/pet-pack.rules.json（规则集 revision 3）](https://github.com/ccch1mneyyy/dsh-go/blob/v2.3.3/app/tool/pet-pack.rules.json)
- [docs/design/pets.md](https://github.com/ccch1mneyyy/dsh-go/blob/v2.3.3/docs/design/pets.md) · [companion.md](https://github.com/ccch1mneyyy/dsh-go/blob/v2.3.3/docs/design/companion.md) · [workshop.md](https://github.com/ccch1mneyyy/dsh-go/blob/v2.3.3/docs/design/workshop.md)
- [docs/guide/zh/06-pets.md](https://github.com/ccch1mneyyy/dsh-go/blob/v2.3.3/docs/guide/zh/06-pets.md) · [docs/guide/zh/19-companion.md](https://github.com/ccch1mneyyy/dsh-go/blob/v2.3.3/docs/guide/zh/19-companion.md)
- [services/share-worker/docs/workshop-api.md](https://github.com/ccch1mneyyy/dsh-go/blob/v2.3.3/services/share-worker/docs/workshop-api.md)

**源码（行为以源码为准时的核对点）**
- [app/lib/pets/pet_state.dart（11 个状态枚举）](https://github.com/ccch1mneyyy/dsh-go/blob/v2.3.3/app/lib/pets/pet_state.dart)
- [app/lib/pets/pet_mood.dart（状态归约、优先级）](https://github.com/ccch1mneyyy/dsh-go/blob/v2.3.3/app/lib/pets/pet_mood.dart)
- [app/lib/pets/pet_library.dart（导入、user- id、删除）](https://github.com/ccch1mneyyy/dsh-go/blob/v2.3.3/app/lib/pets/pet_library.dart)
- [app/lib/pets/pet_signals.dart（carrying 置位）](https://github.com/ccch1mneyyy/dsh-go/blob/v2.3.3/app/lib/pets/pet_signals.dart)
- [app/lib/companion/companion_pack.dart（伙伴包安装/多角色货架）](https://github.com/ccch1mneyyy/dsh-go/blob/v2.3.3/app/lib/companion/companion_pack.dart)
- [app/lib/ui/companion/companion_page.dart（伙伴列表/添加伙伴/导入）](https://github.com/ccch1mneyyy/dsh-go/blob/v2.3.3/app/lib/ui/companion/companion_page.dart)
- [app/lib/companion/companion_adapt_contract.dart（18 参数/10 情绪/12 动作）](https://github.com/ccch1mneyyy/dsh-go/blob/v2.3.3/app/lib/companion/companion_adapt_contract.dart)
- [app/assets/companion/stage.js（舞台默认情绪/动作/状态）](https://github.com/ccch1mneyyy/dsh-go/blob/v2.3.3/app/assets/companion/stage.js)

**线上服务**
- [工坊能力接口](https://go.chimneys.ai/api/workshop/v1/capabilities)（抓取于 2026-12-24：uploads/companion 开启、限制值、maxMocVersion=6）
- [工坊公开目录](https://go.chimneys.ai/market/workshop.json)（抓取时 131 条，含 6 条 companion）
- [官方下载页](https://go.chimneys.ai/download)

**本机证据**
- 本机诊断快照（设置/版本与运行时）：`~/.dsh/dsh-app/diagnostics.md`，生成于 2026-12-24 23:14:18；App `2.3.3+12231739`、DSH `0.3.0-rc.2`。
- 本机伙伴状态：`~/.dsh/companion/state.json` 中 `companionId` 为 `whale-girl`（仅用于确认默认伙伴已存在）。

---

## 8. 文档滞后/待复核备注

- `carrying`：作者指南称当前不触发；2.3.3 `pet_signals.dart` 在导入宠物时确实置位（见 §2.2）。
- 伙伴工坊“尚未上线”：`docs/live2d/README.md §7/§8` 仍写未完成；线上 `capabilities.companion=true` 且目录已有 6 条伙伴作品（见 §4.1）。
- 宠物工坊展开预算：个别文档写 128 MiB；2.3.3 线上 capabilities 和 App 端 `workshopExpandedBytes` 都是 **256 MiB**（以线上为准）。
- `wave` 不在 `stage.js` 的 `ACTIONS` 中，但适配契约和默认 `whale-girl.character.json` 里有它；自定义模型的 `wave` 应在 `character.json` 的 `actions` 里自行定义（见 §3.4）。
- 多伙伴货架（“伙伴”列表切换）是 2.3.3 的界面行为；用户指南未逐项展开，源码和中文界面文案为准（见 §3.1）。

---

## 9. 附：DSH TUI 的 companion skin 不是 DSH Go 的导入机制

协作中曾发现 DSH **TUI**（终端界面）里有 `loadSpriteKit` / `resolveCompanionSkin` 的内部接口，容易和 DSH Go 的伙伴导入混淆。核对结果（2026-12-24）：

- 仓库为独立的 [ccch1mneyyy/dsh-TUI](https://github.com/ccch1mneyyy/dsh-TUI)，包 `@deepseek-harness-tui/dsh-tui` `0.21.3`，main 提交 `24de0b5bf3bea9ff5b0ed7a8f04e8a62350050ac`（2026-12-23）。它与 DSH Go 手机 App 是两套项目，皮肤/宠物不互通。
- 用户配置 `companion.skin` 只有三个值：`deepy`（默认）、`whaleGirl`、`whale`；未知 id 回退 `deepy`。见 [docs/configuration.md#L155](https://github.com/ccch1mneyyy/dsh-TUI/blob/24de0b5bf3bea9ff5b0ed7a8f04e8a62350050ac/docs/configuration.md#L155) 与 [docs/user-guide.md#L297-L300](https://github.com/ccch1mneyyy/dsh-TUI/blob/24de0b5bf3bea9ff5b0ed7a8f04e8a62350050ac/docs/user-guide.md#L297-L300)。
- 源码里的 `skins` 注册表**只装了三个内置皮肤**；`registerCompanionSkin(skin)` 虽然导出，但整个仓库没有调用点；文件注释明确写着“插件皮肤（纯数据帧表，分文档 §6）留到 Phase 7，注册表先把接缝定好”。见 [skins.tsx#L760-L781](https://github.com/ccch1mneyyy/dsh-TUI/blob/24de0b5bf3bea9ff5b0ed7a8f04e8a62350050ac/src/components/sidePanel/companion/skins.tsx#L760-L781)。
- `loadSpriteKit` / `loadWhaleGirlKit` 只读取包内置的 `assets/whaleGirl/img` + `timings.json`；没有从用户目录或工坊 ZIP 读取皮肤的路径，也没有面向作者的皮肤包格式文档。
- **结论：当前 DSH TUI 不存在面向用户或创意工坊的外部皮肤包导入/插件注册机制。** `resolveCompanionSkin` 只是内部解析函数，不能当作“官方导入格式”。本项目的完整伙伴版/像素桌宠版只能走本笔记 §2（DSH Go `pack.json` 宠物包）与 §3（DSH Go `character/` Live2D 模型包）两条通道。若未来 TUI 的插件皮肤 Phase 7 落地，需要另行调研，不能据此改变当前 DSH Go 交付格式。
