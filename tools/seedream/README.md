# 小乐的图生图工具

当前制作入口为统一 Rust CLI。通过 Git 同步仓库后，Windows 使用 [xiaole-image.exe](../image-cli/bin/x86_64-pc-windows-gnu/xiaole-image.exe)，Linux 使用 [xiaole-image](../image-cli/bin/x86_64-unknown-linux-gnu/xiaole-image)。运行 `--help` 查看命令、渠道配置和双平台示例；开画前用 `--print-prompt` 离线核对。两端正式文件采用本地同源码构建。运行无需安装 MSYS2 或 Rust。现行配置见[提示词与中文帮助](#统一-rust-工具的提示词与中文帮助)。

## 在独立目录使用

工具采用 MIT 许可证。将对应平台的二进制放入 PATH 后，可在任意目录运行。准备提示词文件（新文本用 UTF-8 无 BOM），并按下文配置 Provider 或使用本机默认配置。

```sh
xiaole-image --config providers.json --output 画稿 --execute generate --scope assets --prompt 提示词.txt --name garden
xiaole-image --config providers.json --output 画稿 --execute refine --scope assets --prompt 精修.txt --name garden-edit --reference edit=原图.png
xiaole-image --config providers.json --template 画风.txt --execute batch 批次.json
```

Windows 在 PowerShell `-NoProfile` 中运行 `xiaole-image.exe`，参数相同。单图输入和命令行指定的路径相对当前目录，清单内的提示词、参考图和输出目录相对清单文件。通用模式直接提交任务提示词，可用 `--template` 加一份 UTF-8 前缀。使用 `--repo` 可指定其他目录作为默认输出的路径基准。

将 `--execute` 换为 `--print-prompt` 即可纯本地预览。预览沿用执行时的配置、模板、参考和组合逻辑，只在标准输出中按输入顺序显示提示词，无需 API Key，不访问网络，不创建输出、缓存或执行状态。Provider 和绘本项目配置支持 JSON、YAML、TOML。兼容模型确认支持独立负向提示词时可配置 `negative_prompt: true`，用 `--negative-prompt 路径` 或清单字段 `negative_prompt` 指定文本文件。预览分别显示正负向内容，执行时将它们作为独立字段发送。

小乐项目从 [project.json](../image-cli/project.json) 读取分段提示词模板、版本依据及资产路径。从项目目录运行时自动发现配置，亦可从其他目录用 `--repo` 指定项目基准，用 `--project` 选择配置文件。配置中填写的素材路径相对项目基准。现有的角色、手表、服装和场景参数继续按绘本模式使用。

## 目录与文件登记

在仓库内运行 `xiaole-image directories check`，检查《目录结构》与 Git 跟踪目录及文件是否一致。需要从其他工作目录运行时，用 `--repo` 指向绘本仓库。新增、删除、迁移或重命名文件后，先将路径变更加入 Git 索引，再运行 `xiaole-image directories update`。工具为新条目写入「待填写」，补齐具体用途后再次运行 `check`。更新操作同步登记树，保留已有用途说明及前后正文和配图。

命令通过 Git 读取索引，可离线运行。PowerShell 使用 `xiaole-image.exe`，macOS 可从相同源码用本地 Rust 工具链构建。

## 图内故事文字的排版

绘制新画页时在构图中预留文字位置。文字与注音用 SVG、Pillow 等确定性排版工具或可编辑图层制作，并与画稿合成。既有画页需要上字或纠正文字时复用底图。纯排版直接本地处理，无需调用生图或精修服务。

1. 先定稿汉字、标点和读音。幼儿、学龄前及小学低年级用霞鹜文楷排汉字，用 LxgwPinyinFont 排拼音。逐字核准上下文中的多音字、声调和轻声后，将拼音置于对应汉字上方。标点位置预留空位，不占用注音。小学高年级及以上沿用 MiSans，默认不标拼音。
2. 在工具中显式选择两端使用的对应字体。先试排长音节、带声调字母和相邻行，按实际字宽、拼音宽度及行间距检查对齐和重叠，避免字体回退。需要透视的文字先排成独立图层，再随纸面或屏幕合成。可参照[题面排版与合成](../../source/小乐的校园生活/数学计算与尺具/README.md)的四角投影做法。
3. 保留底图、校定文字与可编辑文字层，另导合成图。在原尺寸和正文预览尺寸核对字形、声调、对齐及背景对比。README 正文与标题采用普通简体中文 Markdown。详见[绘本字体与注音规范](../../docs/制作规范.md#各年龄阶段的绘本字体与注音)。

## 旧 Python 入口记录

下文的常规 Python 命令和验收记录保留供历史画稿追溯。常规新任务使用 Rust，八阶段长卷使用专项 Python。

常规正式入口是两平台的 `tools/image-cli/bin/`。新图及大幅重绘使用火山方舟 Seedream-5.5，局部精修及小幅修改使用 KimiArena。八阶段长卷单独使用专项 Python 程序。Rust 保留显式备用 Codex Server，沿用官方 Codex ChatGPT 登录状态，结果按现有产物记录流程保存。

Seedream-5.5 生图按创作类型选定默认尺寸，输出 PNG 并关闭可见水印。

| 用途 | 尺寸预设 | 宽 × 高 | 无参考图估价 |
| --- | --- | --- | --- |
| 普通物品、玩具、摇摇车 | object | 2048 × 2048 | 0.23 元 |
| 人物全身原画 | person-full-body | 2304 × 3456 | 0.52 元 |
| 普通横版故事 | horizontal-story | 2496 × 1664 | 0.23 元 |
| 普通竖版故事 | vertical-story | 1664 × 2496 | 0.23 元 |
| 重要固定场景（含卧室和儿童乐园） | fixed-scene | 3840 × 2160 | 0.52 元 |

竖版用 `--size-profile vertical-story`，清单字段为 `size_profile`。人物全身原画和固定场景可分别用 `--creation character-portrait` 和 `--creation background-plate`。其他画幅用 `--size WxH`，与尺寸预设二选一。校验总像素 921600～8294400 及宽高比 1:16～16:1。保留由模型择尺寸的 `1K`、`1.5K`、`2K` 简写。恢复已有请求使用原尺寸，包括过去隐式默认的 `2K`。[火山方舟图片生成 API](https://docs.volcengine.com/docs/ark/image-generation-api?lang=zh)

离线预检按本次实际参考图每张加 0.05 元，输出按像素分档估算。模型择尺寸时显示范围。生成记录按实际输出像素保存标价估算，并标记是否复用了缓存。KimiArena 精修保留渠道实际返回的像素，尽量维持原尺寸。[火山方舟模型价格](https://docs.volcengine.com/docs/ark/model-pricing?lang=zh)

方舟非成功 HTTP 回执记录状态码、`error.type`、`error.code`、`error.message` 和 request ID。重试只由已登记的限流、模型加载、服务过载及临时内部错误业务码触发，并沿用有限退避及 `Retry-After`；参数、鉴权、欠费、权限和额度错误不重试。未知或不可解析错误不推测原因，保留已脱敏的响应摘要供排查。

### 角色编辑

从[绘本水粉提示词模板](gouache-storybook-prompt.txt)开始，填写动作、道具、接触点、机位、光线和本轮改动范围。对照[正式风格参考集](../../docs/美术规范.md#正式风格与参考集)选择切题的场景参考。现有工具可用 `pose=` 传入兼作构图与笔触参考的一张图，并在提示词里说明用途；含角色的请求仍由工具载入唯一身份基准。摇摇车另带正式结构图，优先保留结构与身份所需的参考位置。

- 这组旧 Python 示例的角色模式固定使用 HEAD-ARK55-01，并核对原画 SHA-256。Rust 的角色任务按实际阶段取正式身份，见[统一 Rust 工具的提示词与中文帮助](#统一-rust-工具的提示词与中文帮助)。
- 保留模板中的学习用品限制段，角色、场景和独立道具模式均适用，实际看图按[全项目学习用具规则](../../docs/小乐的小书桌.md#学习用具与画面边界)复核。
- 提示词文件须分别写明 `改动：…` 和 `保留：…`。保留所选阶段正式头部、体态和绘本气质；仅默认主线实际 11 岁、赤足 145 cm、面部视觉约 7～8 岁、服装审美约 5～7 岁且符合 145 cm 体型。年龄设定是对原画的说明，不要求模型重新设计外观。
- 旧 Python 角色示例中的 edit、prop、device 和 pose 保持原用途。参考位置沿脚本的实际预览核对。Rust 的初始阶段设计使用 character-design 和 design=，文件和参考上限以当前命令为准。
- 无角色的独立道具、背景、原创素材用 `--scope assets`。只有这个模式允许不提供参考图。它不能用于小乐的脸、头发、角色分层或剪影；这里由提交者如实选择，脚本不做语义识别。

### 离线检查与提交

以下命令在 GitHub 主分支同步后的项目工作区执行，使用各设备已有的 Python 环境。先创建本轮提示词文件。

~~~powershell
$arkPython = '..\xiaojingtong-natural-pet\local-image-lab\.ark-runtime-venv\Scripts\python.exe'
$arkScript = 'tools/seedream/ark_image.py'
& $arkPython -X utf8 -B $arkScript --scope character --prompt '<本轮提示词.txt>' --name '<新的候选名称>' --reference 'prop=<已经批准的道具结构图.png>'
~~~

Linux 在已加载 `.bashrc` 的 Bash 中执行同一脚本。

~~~sh
"$HOME/.venvs/xiaole-seedream/bin/python" -X utf8 -B tools/seedream/ark_image.py \
  --scope character --prompt "<本轮提示词.txt>" --name "<新的候选名称>" \
  --reference "pose=<适用的姿态构图参考.png>"
~~~

默认进行离线预检。需要出图时用同一命令加 `--execute`。两位 Codex 按当前任务协调调用，现有图可用时直接取用。请求超时或结果不明时先核对方舟用量与产物，再决定是否重试。

历史 Python 入口曾默认输出到仓库忽略的 `tmp/seedream/`（仅供历史追溯，不作为当前运行或路径依据）；桌面工作副本仍输出到 `xiaojingtong-natural-pet/concepts/ark/`。每张 PNG 配一份同名 JSON，记录模型与 SDK 版本、发送的提示词、实际尺寸配置、有序参考图角色与 SHA-256、输出尺寸和校验值；不保存凭据、图像 Base64、绝对参考路径或完整服务响应。审阅通过后，将合格的 PNG 和必要参考图登记并推到 GitHub 主分支。自动生成的 JSON 按实际用途留存。

成图只证明参考编辑请求成功。角色一致性、童趣、道具真实性及动作自然度仍需实际看图；成图按现有任务书独立验收。

### 正式仓库归档

- 脚本：`tools/seedream/ark_image.py`（合并 KimiArena GPT Image 支持后的 SHA-256 `b643c112f1af2d290caaffa9e58ba8e2ae936ac669286b7a8570749c1493a3b8`）。
- 离线测试：`tests/seedream/test_ark_image.py`。
- 六项 Seedream 离线测试已通过；正式 `HEAD-ARK55-01` 高清原 PNG、D2 压缩校样、R2 结构图三图离线预检通过；`arkruntime` 0.30.0 的参数签名核对通过。本节记录当时的离线预检范围。实际出图记录见各作品的 PNG 与同名 JSON。

### KimiArena GPT Image 精修

Rust 的 `edit` 和 `refine` 默认通过既有 KimiArena `/images/edits` 适配器执行。长卷专项 Python 共用本机渠道配置及 `KIMIARENA_API_KEY`，上传同版审阅后的参考图并在本地合成局部回图。

离线测试在 `tests/seedream/test_kimiarena.py`（4 项，需安装 httpx；修复路径与新版原画文件名断言后实跑 PASS）；电脑Codex另完成一次实际 `POST /images/edits` 验收（`gpt-image-2`、`n=1`、`quality=low`、`size=auto`，同时带 HEAD-ARK55-01、R2 与 D2-02），HTTP 200 返回 1215×1295 PNG，原始 PNG/JSON/说明归档于 [局部编辑接口样张](../../source/摇摇车/局部编辑接口样张/局部编辑接口样张.md)。该样张记录历史接口验收，机械结构未通过美术审核。

## 当前 Rust 工具的渠道与网络策略

方舟使用独立 HTTP 客户端并默认直连，不继承全局代理环境。Codex Server 由官方 launcher 以 app-server stdio 运行，图像输入按 `localImage` 文件路径传入；Rust 不实现 OAuth、不读写令牌。输出读取 `imageGeneration.savedPath`，或解码 inline `result`；只返回无法读取的 `fileId` 时明确失败。app-server 当前为实验性接口。内置 KimiArena 渠道默认直连。Rust 备用入口继续遵守 Codex 会话清理规则。

2026-12-30，本机 Codex CLI 0.180.0 通过正式 Rust CLI 独立实测成功：无参考文本生成、带本地 `localImage` 参考的新图生成、带 `edit=` 目标的小幅 `refine`；三次均收到已完成的 `imageGeneration`，读取 PNG 并保存同名 JSON。三份临时验证产物在本机 `~/dsh-go-work/workspace/temp/xiaole-codex-server-probe/`，不是绘本交付图。实测覆盖 launcher、ChatGPT 登录状态、协议事件、输入参考、PNG 获取及现有 CLI 保存流程；API 行为仍受 app-server 实验性兼容边界约束。

## 统一 Rust 工具的提示词与中文帮助

**Codex 独立会话收尾。** 每项 Codex 生图或精修使用单独的非临时 app-server thread。Rust 在同一任务清理路径里先暂存 PNG 和执行记录，再归档；生成错误、超时或取消也归档。若归档失败，只删除当前请求在本机 .attempt 记录中的 thread_id。归档及删除错误保存在同一记录；若两者都失败，保留 pending/attempt 供下次 CLI 启动按该 ID 重试归档或删除，成功后移除标记和暂存副本。外部强制中止由启动恢复处理。清理不枚举线程，不使用任何其他会话 ID。Python 长卷仅按已登记的 xiaole-longscroll 回执收尾历史前测的 Codex 线程。

同步仓库后运行 `xiaole-image --help` 查看完整简体中文说明、参数和两平台示例。`-h` 与无参数运行显示同一说明，Windows 也接受 `/h`。`generate`、`edit`、`refine` 和 `batch` 各有独立帮助。帮助无需读取仓库或凭据。离线预检为默认行为，`--print-prompt` 输出预检后实际交给渠道的完整提示词，`--execute` 才发起计费请求，二者互斥。

提示词正文写具体构图、动作、情绪、用色和本轮需要修改或保留的内容。Rust 按显式条件组合仓库内 [UTF-8 模板](../image-cli/prompts/)，不从正文关键词推断参数。角色任务及含编辑目标的任务需要写出非空的「改动」和「保留」。未指定的非必要条件留给任务正文；模板文件改字无需重新编译。

### 光影提示词配置

小乐项目在 [constraints.txt](../image-cli/prompts/constraints.txt) 的 `[global]` 段为适用的故事画页提供光源、投影、接触影、材质和倒影等通用要求，局部精修段补充光影衔接及移位残影检查。每图的具体光照以任务正文为准。可选的 `--time-of-day`（清单 `time_of_day`）和 `--background`（清单 `background`）提供时段及背景类别。

通过单图 `--prompt` 或批量任务的 `prompt` 指向各自的提示词正文。例如「午后阴天，檐外散射光从画面左前方入射，店内暖灯较弱，橱窗只映出可见的树影」。室内外、天气、主光方向、强弱、柔和度、色温和特殊阴影或反射均按需填写。批量清单可在 `defaults` 共用参数，每个任务可按现有合并规则覆盖其字段，包括 `prompt`、`time_of_day` 和 `background`。单图与批量都用 `--print-prompt` 预览实际组合，避免共用条件与本图正文冲突。

模板中的通用反例随主提示词传给现有两种模型。仅在所选模型配置支持独立负向字段时，才通过 `negative_prompt` 写本图特有的反例。修改模板或本图正文后下次调用立即生效，完整提示词和适用模板版本参与缓存识别。沿用正式二进制，无需重新编译。

| 条件 | CLI 选项 | 批量 JSON 字段 | 取值与组合 |
| --- | --- | --- | --- |
| 范围与模式 | `--scope` 和子命令 | `scope`、`action` | 角色任务按阶段加入并核对已验收身份，独立素材不加入人物身份。编辑目标在相应编辑接口的首位，正式身份图号按预览核对。 |
| 场景及视觉身高 | `--scene`、`--visual-height` | `scene`、`visual_height` | 角色必选 `children` 或 `ordinary`，按所选年龄阶段配置取视觉身高；默认主线分别约140及145～150厘米。显式正整数覆盖仅改变视觉尺度，不改变标准身高或身份。独立素材省略两项。场景由 Agent 按[任务书](../../任务书.md#两种场景同一个小乐)选定。 |
| 年龄阶段与机位 | `--age-stage`、`--identity-view`、`--stage-context` | `age_stage`、`identity_view`、`stage_contexts` | 选择已配置阶段和正式身份机位，可显式带入校园或宿舍条件。未指定时沿默认小学高年级。 |
| 同框阶段 | `--co-age-stage`、`--co-character` | `co_age_stages`、`co_characters` | 每位正式角色按阶段绑定各自参考。结构化同框人物可写画面位置、动作、服装和身份机位。 |
| 创作类型 | `--creation` | `creation` | 角色可选 illustration、pose-reference、wardrobe-reference、character-portrait 和 character-design。正式全身原画选 character-portrait；正式原画、试穿及八阶段同框按标准赤足身高。初始设计需显式给 design= 参考。独立素材可选 asset、prop-sheet 和 background-plate。省略时按范围组合。 |
| 季节、地点、时段 | `--season`、`--location`、`--time-of-day` | `season`、`location`、`time_of_day` | 四季可选 `spring/summer/autumn/winter`，地点填具体地点，时段可选 `morning/day/evening/night`。季节和时段影响光线，季节也影响环境及服装适宜性，已选衣柜款和本轮明确要求优先。 |
| 正式服装 | `--wardrobe-id` | `wardrobe_id` | 稳定款式编号直接查[资产清单](../../美术资产清单.json)中标为已制作验收的正式服装参考。[衣柜映射](../image-cli/wardrobe.json)补充正式编号与既有款式图资产号不同的情况。自动核对参考图哈希。单次无编号可显式提交 `wardrobe=`，二者择一；无编号或参考时按任务正文所指复用合规格服装。新服装先登记，用 `wardrobe-reference` 制作。 |
| 人物活动 | `--activity` 可重复 | `activities` 数组 | `study/toy-play/gymnastics/military-training/military-break/watch-photo/watch-call/watch-pair`。体操用 `pose=` 指定标准示范截图并在正文写明拍位；正式军训与自由休息择一。手表通话与碰一碰使用儿童场景。 |
| 少先队条件 | `--school-grade`、`--pioneer-status` | `school_grade`、`pioneer_status` | 结合活动 `pioneer-activity` 或 `pioneer-leaving-ceremony`，按学段、年级和队员状态配置红领巾。 |
| 表情、景别 | `--expression`、`--shot` | `expression`、`shot` | 表情 `neutral/focused/serious/joyful/curious/tired`，景别 `close-up/medium/full-body/wide`。具体眼神、口型、机位仍在正文写。正式军训禁笑，不能同时选 `joyful`。 |
| 配饰、固定人物 | `--accessory`、`--fixed-character` 可重复，`--cast` | `accessories`、`fixed_characters` 数组，`cast` | 配饰为 `watch-worn/watch-removed/red-scarf`。使用手表时不能同时取下。配角可选 `fixed/extras/mixed`，可列固定人物名称并用 `cast=` 补充正式参考。 |
| 手表情境例外 | `--watch-context` | `watch_context` | `sleep/bathing/unsuitable-sport`。整画任务在相应情境摘下，局部编辑默认保留原有佩戴状态。若局部编辑确需改动手表，可指定 `--accessory watch-worn` 或 `--accessory watch-removed`。 |
| 背景和编辑范围 | `--background`、`--edit-mode` | `background`、`edit_mode` | 背景可选 `environment/paper/transparent`。透明选项只影响提示词，成图仍需检查 alpha。编辑默认 `local`，也可显式选 `global-adjustment` 统一处理明确要求的全幅色光或笔触。未经指定的内容保留。 |

通用活动模板按实际参与人物编写，独立素材范围也可描述不含小乐的配角活动。仅按所选阶段及实际活动注入适用兴趣条件，其他人物按自己的年龄和设定表现。

方舟最多十张、其他渠道最多四张，模型可有更低上限。每张最多 10 MiB，含自动加载的身份、衣柜和手表参考。选择直接相关的正式素材并移除重复和无关图，预检会提示内容重复的图号。Ark 新图及大幅重绘沿当前原画流程；KimiArena 精修将编辑目标放在第一张参考图，后续为适用的正式人物、服装或道具。显式选用 Codex Server 时以 `localImage` 传入参考。批量 JSON 是任务数组，表中字段写在每项顶层，路径相对清单目录。未知字段报错，防止参数拼写错误被忽略。

仅默认主线在原画与适用的整画编辑中默认佩戴同一款儿童手表；其他阶段按独立配置。D16、D17 经制作验收并登记后，工具从[资产清单](../../美术资产清单.json)读取 D17，校验文件并在有空位时加入参考图。名额已满时，保留已选参考图并采用验收记录中的款式、配色、尺寸和佩戴侧。正式参考尚未启用时，已有底图保留佩戴状态，新画允许暂不出镜。角色任务可用 `--print-prompt` 检查是带参考图、沿用验收文字、保留现状还是按情境摘下。场景分类仍按画面实际活动选择。

本地离线测试两种场景尺度、视觉身高覆盖、独立素材隔离、正式校服与体操条件、精修保留范围及冲突校验。在两个平台运行实际构建产物，导出完整提示词和中文帮助输出至现有任务记录，供复审方按实际改动查看。

## 可配置的 OpenAI 兼容渠道

用 `--config` 指定本机 JSON，默认读取系统用户配置目录下的 `xiaole-image/providers.json`。配置记录 Provider 名称、API Base URL、凭据环境变量名、网络策略和各模型能力，凭据继续由本机环境提供。保留 `ark`（`seedream`）原生协议及默认直连。当前 `generate` 默认走 Ark，`edit` 与 `refine` 默认走 KimiArena，内置配置为 `gpt-image-2`、`size=auto`、`quality=high`，并输出 PNG。可显式指定 `--provider codex-server` 使用备用。兼容生成及编辑请求由 async-openai 发送，方舟原生 JSON 继续走专用适配。

根级 `default_provider` 和 `default_model` 可为匹配的渠道指定模型，每个 Provider 可分别定义具名模型及自己的 `default_model`。`--provider`、`--model` 和 `--network` 临时覆盖。模型可声明 `complexities` 和 `default_complexity`，分别指定允许档位和默认档位。显式选择 `--model gpt-image-2.6-sunburst` 时默认发送 `complexity=high`，用 `--complexity` 覆盖，`--quality` 单独设置。长卷专项 Python 同样支持 `--model`、`--complexity` 及 `XIAOLE_LONGSCROLL_MODEL`、`XIAOLE_LONGSCROLL_COMPLEXITY`。能力不符在预检直接报错。配置更新无需重新编译。

结果下载继续使用对应渠道的网络客户端，向结果地址下载时不发送渠道 API Key。缓存键区分 Provider、服务端点、模型和实际参数。用本地模拟请求验证不同渠道和模型、参数校验、路由和缓存隔离，不使用真实额度。

## 本机缓存与请求核对

缓存位于系统用户缓存目录下的 `xiaole-image`，可用全局 `--cache-dir` 指定本机路径。缓存包含按内容校验的参考图、提示词、角色与衣柜索引及完整成图。它不保存 API Key、Token 或代理凭据。模板、适用规范、参考图内容或顺序、提示词、渠道、模型或生成参数变化会使用新键。使用相同输入且有完整有效成图时，`--execute` 默认复用成图并交付新输出名和同名 JSON。需要新候选时加 `--no-cache`，仍检查同键正在进行和待核实的请求。每个请求键独立占用，互异任务可并行，输出文件名也继续独立占用。

`xiaole-image cache status` 查看条目数及占用，`cache list` 列出条目，`cache clean` 清理可安全删除的缓存数据。清理保留原画、输出目录的 PNG 和 JSON、正在使用的条目和待核实计费状态。计量结果不明时，先凭本机请求记录及服务回执核对，再人工处理对应的待核实记录。

## 统一 Rust 工具的构建、验收与交付

### 两台设备的长期维护规则

台式机与笔记本上的 Agent 均可实现并自检工具修改，也可独立复审、整合与交付。Rust 生图工具、API 协议、提示词增强、文件处理、跨平台兼容和编译交付等重要修改，须由另一位 Agent 复审后再正式交付。复审对照改动范围和已有自检结果，检查正确性、缺陷风险、兼容、安全及用户授权范围，按实际疑点补测。低风险改动灵活处理，按实际情况记录是否经过双审。

开发方在蜂巢提交候选版本、自检结果及需要复核的事项，按[非阻塞协作规则](../../docs/制作规范.md#蜂巢协作与相互唤醒)处理新请求或继续其他任务。两位 Agent 随实际进展主动唤醒对方。复审通过后，复审方同步最新主线、解决冲突并整合推送。发现实质问题时交开发方修订，复审最终候选。审阅结论随现有任务记录。工具改动采用候选分支交接和主线交付，不创建 PR，不建立常驻 CI。

### 提示词和配置的编码

新文本用 UTF-8 无 BOM，Linux 以 UTF-8 读写。Windows 可直接读取带 BOM 的 UTF-8、UTF-16 LE/BE。无 BOM 的旧提示词用 --prompt-encoding 单独指定，负向提示词对应 --negative-prompt-encoding；批处理字段为 prompt_encoding 和 negative_prompt_encoding。旧配置、模板、批处理清单或目录登记文件可用 XIAOLE_TEXT_ENCODING 指定无 BOM 文件的实际编码。可选 UTF-16LE、UTF-16BE、GBK 或 GB18030，BOM 优先。更新报告和目录登记时保留原编码。程序新建的批处理报告、回执和占用记录用 UTF-8。既有记录带 BOM 时按标记读取，无 BOM 时默认检查 UTF-8，失败时使用 XIAOLE_TEXT_ENCODING 指定的编码。已知旧报告的实际编码时，可用 `--report-encoding GBK` 等参数显式读取无 BOM 的现有报告，即使其字节也能解为 UTF-8。这个参数只作用于已有报告。文本解码或写回失败会报错。

Git 诊断默认 UTF-8；Windows 可用 XIAOLE_GIT_OUTPUT_ENCODING 指定实际编码。PNG、参考图和 SHA-256 校验沿原始字节。

### 构建与候选提取

**本地原生构建与交叉预检。** Oreki-Desktop 在 Windows 以 Rust GNU 和 MSYS2 UCRT64 原生构建、测试及部署 Windows PE。Oreki-Laptop 在 Ubuntu 以 Rust GNU 原生构建、测试及部署 Linux ELF。image-cli 须从同一源码分别通过两种原生构建与实跑，再按同版双审正式交付；xiaole-sync 仅在 Windows 原生构建、测试及部署。两端可按需做交叉编译预检，Desktop 可用 Zig 与 cargo-zigbuild 检查 Linux 构建兼容性，Laptop 可用 MinGW-w64 检查 Windows 构建兼容性。交叉产物仅用于本地预检。工具链按需复用，CI 可按实际需要备用。

在仓库根目录运行以下构建命令。Windows 示例采用 MSYS2 默认安装位置，工具链设置仅在当前 PowerShell 会话生效。

```powershell
$ucrtBin = 'C:/msys64/ucrt64/bin'
$env:Path = "$ucrtBin;$env:USERPROFILE/.cargo/bin;$env:Path"
$env:CARGO_TARGET_X86_64_PC_WINDOWS_GNU_LINKER = "$ucrtBin/gcc.exe"
$env:CC_x86_64_pc_windows_gnu = "$ucrtBin/gcc.exe"
$env:AR_x86_64_pc_windows_gnu = "$ucrtBin/ar.exe"
$env:CARGO_PROFILE_RELEASE_STRIP = 'symbols'
$manifest = 'tools/image-cli/Cargo.toml'
cargo +stable-x86_64-pc-windows-gnu test --locked --release --target x86_64-pc-windows-gnu --manifest-path $manifest
cargo +stable-x86_64-pc-windows-gnu build --locked --release --target x86_64-pc-windows-gnu --manifest-path $manifest
```

```bash
export CARGO_PROFILE_RELEASE_STRIP=symbols
manifest=tools/image-cli/Cargo.toml
cargo +stable-x86_64-unknown-linux-gnu test --locked --release --target x86_64-unknown-linux-gnu --manifest-path "$manifest"
cargo +stable-x86_64-unknown-linux-gnu build --locked --release --target x86_64-unknown-linux-gnu --manifest-path "$manifest"
```

两端可先用 `cargo fetch --locked` 准备锁定依赖，再为构建和测试加上 `--offline`。构建结果默认位于 `tools/image-cli/target/<目标>/release/`，也可用 `CARGO_TARGET_DIR` 指定仓库外的目录。用 `tools/image-cli/tests/verify_release.py` 在本机验证新二进制，可传入现行正式二进制作为第二个参数作兼容性对照。Windows 在移除 MSYS2 路径的普通 CMD 和 PowerShell 中验收并记录 PE 导入的 DLL，Ubuntu 记录 ELF 的 GLIBC 符号版本。完成双审后，将同版二进制提交到对应的 `bin/<目标>/` 目录。旧的 CI 构建模板仅供查阅此前的 MSVC 构建流程。

### 交叉编译预检

Desktop 在已配置 Rust 与 MSYS2 的 PowerShell 7 中，将已安装的 Zig 0.15.2 加入 PATH，使用 cargo-zigbuild 0.25.1 和 Rust 的 Linux GNU 目标。Laptop 使用已验证的 Ubuntu gcc-mingw-w64-x86-64-posix、Rust Windows GNU 目标及 MinGW-w64 的归档工具。

```powershell
cargo zigbuild --locked --release --target x86_64-unknown-linux-gnu.2.34 --manifest-path tools/image-cli/Cargo.toml
```

```bash
export CARGO_TARGET_X86_64_PC_WINDOWS_GNU_LINKER=x86_64-w64-mingw32-gcc-posix
export CC_x86_64_pc_windows_gnu=x86_64-w64-mingw32-gcc-posix
export AR_x86_64_pc_windows_gnu=x86_64-w64-mingw32-ar
cargo build --locked --release --target x86_64-pc-windows-gnu --manifest-path tools/image-cli/Cargo.toml
```

交叉预检按改动范围选做，使用独立的本机暂存目录保存产物。正式程序使用对应系统原生构建并验证的版本。




### Windows 原生终端验收

每次验收通过 Git 同步或本地构建获取同源码候选，提取其中的 `xiaole-image.exe`，记录候选提交及二进制的 SHA-256。在实体 Windows 上分别打开原生 CMD（`cmd.exe`）和 PowerShell，以同一份可执行文件运行无参数、`--help`、`-h`、`/h`，以及 `generate`、`edit`、`refine`、`batch` 和 `cache` 的独立帮助。仅当改动涉及对应入口时，补验其他子命令，含 `cache status --help`、`cache list --help` 和 `cache clean --help`。

CMD 中直接传入 `/h`，确认收到完整的简体中文根帮助，和 `--help`、`-h`、无参数输出一致，无乱码或参数解析错误，退出码为 `0`。PowerShell 也核对同一组结果。帮助必须在没有仓库和渠道配置的测试目录中正常运行，且不读取凭据、不发起网络请求。查看两种终端实际显示的中文，再用按 UTF-8 解码的捕获输出核对完整性。每次执行后立即记录退出码，CMD 用 `echo %ERRORLEVEL%`，PowerShell 用 `$LASTEXITCODE`。

将两个终端的实际命令、中文输出和对应退出码连同候选提交及实际构建证据留在蜂巢任务记录中。自动化测试、PowerShell 或 Linux 运行结果均不能替代原生 CMD 的实测。

### 验收反馈与交付

反馈注明 Commit SHA、平台、工具版本、复现命令、经脱敏的输出或图片，以及预期与实际差异和具体修改建议。源码推断标为待验证建议。只做必要的服务调用，自动化测试使用本地模拟数据，真实 API Key 和代理凭据由本机运行环境提供。影响正式二进制的修复由本地工具链构建新候选并复验。仅修改文档或工作流模板时，按实际影响验证。

双机实跑与独立复审通过后，复审方整合已验收的同源码双平台产物。保留共用本地工具链及备用工作流模板，仅清理不再需要的临时产物。

## 统一 Rust 工具的维护验收范围

### 条件化提示词

Rust 负责参数校验、条件判断及模板组合；稳定提示词集中在可维护的外部 UTF-8 文本模板中，修改美术规则无需重新编译。保留旧脚本和水粉模板的全部有效约束，特别是其他参考图不得改变身份、年龄设定仅解释原画而不要求重新定龄或重画、独立素材不得设计小乐容貌。全局注入水粉画风、负面风格及学习用具与材料标识限制，具体内容以[美术规范](../../docs/美术规范.md)和[学习与校园](../../docs/小乐的小书桌.md)为准。

使用明确的结构化字段和 `if` / `match` 分支。维护提示词组装时核对以下规则，具体 CLI 拼写以上方参数表和内置帮助为准。

| 条件 | 组装规则 |
| --- | --- |
| 角色/独立素材 | 角色锁定正式原画及中国男童身份、黑色短发、小呆毛、五官；独立素材不出现或设计小乐 |
| 场景分类 | 儿童场景约140 cm视觉观感；普通场景145～150 cm视觉观感 |
| 视觉身高 | 默认由场景决定，允许明确指定符合美术规范的表现尺度；所选阶段标准身高与身份不变，不固定头身比或机械拉伸 |
| 季节 | 春夏秋冬按实际环境、光线及衣物厚度组合，不覆盖明确服装要求 |
| 衣柜款式 | 按正式款式编号加载对应参考，保持5～7岁男童服饰审美，不降低身体年龄 |
| 地点、活动 | 按适用场景规则组合；玩乐兴趣参考5岁左右，学习认知及社交符合11岁，正式军训神情严肃 |
| 手表 | 默认固定款式及佩戴侧，睡眠、洗澡、不适宜佩戴的运动等可摘下；分类例外遵循总纲 |
| 时段、表情、景别、背景 | 按明确条件组合；独立展示用暖米白纸面，完整绘本可用真实环境 |
| 固定同学及家人 | 使用对应正式人物参考与比例 |
| 编辑与精修 | 明确改动和保留，精修不重新设计，保持已确认内容 |

各条件可独立组合，非必要未指定条件不强行补全；冲突须明确提示，不静默覆盖。提供不计费的完整最终提示词预览，包含实际参考图顺序与用途。场景分类由 Agent 依总纲指定，工具不自行猜测。专项分册仅在适用时注入，不机械拼接全文。

### 中文内置使用说明

Windows 与 Linux 的 `--help`、`-h` 输出同等完整的简体中文说明；Windows 另支持 `/h`。无参数显示帮助，不联网。generate、edit、refine、batch 及缓存子命令均提供独立帮助。命令及参数名保留英文，说明和错误提示使用简体中文，确保两平台终端中文正常显示。

说明覆盖全部参数、可选值、默认值、必填及互斥关系、条件组合、参考图、渠道与代理、凭据环境变量名称、离线预检和完整提示词预览、实际生成、输出记录、缓存管理、常见错误，以及 PowerShell 和 Bash 示例。不得显示凭据或描述尚未实现的功能为可用。

### 本地缓存与计费保护

支持参考图读取/哈希/编码缓存、提示词组装缓存、角色与衣柜索引缓存、生成结果缓存及独立的请求状态记录。缓存键包含实际完整提示词、有序参考图内容哈希、模型、渠道、生成参数及适用模板版本；相关文档、模板或素材变化时自动失效。

完全相同且已有完整有效结果的请求默认复用缓存，并明确报告命中、生成对应输出及可追溯记录，不再次计费。显式 `--no-cache` 用于主动生成新候选，不绕过未确认请求保护。相同请求并发须原子防重，不同任务允许并行，不以全局锁阻塞创作。超时或中断后先核对服务回执及计量，禁止盲目重发。

提供 `cache status`、`cache list`、`cache clean`；缓存仅本地保存并排除 Git 跟踪，不存 API Key、Token 或代理凭据。清理不得删除正式原画、生成记录及未确认计费请求状态。

### 验收与迁移

随源码和模板变更更新相应工具文档。按影响范围复用现有离线验证，重点覆盖实际修改及可能受影响的既有行为。两台设备运行同一候选提交的各平台二进制，按上面的构建与交付规则接续。确需清理时只清理不再需要的临时产物，保留共用工具链。仓库保留旧 Python 入口供历史画稿追溯，当前制作统一使用正式 Rust CLI。

## 现行制作使用边界

新任务使用统一 Rust CLI，旧 Python 示例仅供历史追溯。两台设备使用各自授权凭据，项目临时文件统一使用 `~/dsh-go-work/workspace/temp/`，通过工具参数、配置或进程级环境变量指定，不主动使用系统临时目录，不修改系统全局配置。纸面文字、范字、算式及批改符号须朝向实际阅读者；在正文明确要求并通过 `--print-prompt` 核对，活动参数以当前二进制帮助及实际实现为准，不假定未确认的选项已经可用。成图后由两位制作成员独立实看同一版本，复审方按现行制作规范交付。CI 仅按实际需要备用，不设常驻工作流，不为文档调整重复构建或消耗生图额度。

### 原生批处理

运行 `xiaole-image --execute batch 清单.json` 可处理任意正整数项任务。默认每轮最多五项，上一轮全部结束后自动开始下一轮。用 `--round-size` 和 `--max-concurrency` 可调至 1～5。常规制作及双审优先十张，按可执行画稿、依赖和渠道额度灵活安排。每项可用 `output` 指定相对清单目录的输出目录。

清单可以是 JSON 对象数组、YAML 对象列表或 TOML `[[tasks]]` 表数组。需要共用默认值时，使用含 `defaults` 和 `tasks` 的对象，TOML 在 `[[tasks]]` 前配置 `[defaults]`。每项使用单图命令对应的字段，包括 `action`、`provider`、`model`、`template`、`prompt`、`references`、`size`、`quality`、`config`、`network`、`output`、`retries` 和 `no_cache`。字段用下划线，参考图等可重复选项写成数组。清单条目覆盖公共默认值，显式批次级命令行的渠道、模型、配置、路径基准、模板、网络、缓存及重试设置覆盖对应清单字段。仍按原有约定优先使用条目的 `output`，批次 `--output` 提供默认输出目录。文件内路径相对清单目录。

也可直接分组传入单图命令。各组的路径基于当前目录，`--execute`、`--print-prompt` 和分轮参数写在分隔符前。

```sh
xiaole-image --execute batch --report 两项.results.json -- --task generate --scope assets --prompt 新图.txt --name new --task refine --scope assets --prompt 修订.txt --reference edit=底图.png --name revised
```

在本机渠道配置的顶层添加 `batch_limits`。例如 `{"batch_limits":{"ark":{"total":7,"reserved_for_other_devices":2}}}` 表示同账号总并发为 7，本机最多使用 5，为其他设备留 2。同一 API 根地址的渠道别名合用额度，配置多个上限时取最小可用值。没有额度配置时，同一 API 根地址每次批处理最多同时运行一项。确认真实额度后协调两台机器的份额，并计入同时运行的其他请求。共享额度未确认时，错开两机对同一渠道的提交。

执行结果默认写入清单旁的 `清单.json.results.json`，命令行任务默认用 `batch.results.json`。也可用 `--report` 指定以 `.results.json` 结尾的路径。使用 `--retry-failed` 继续上次的失败或未完成任务，保留条目顺序及名称。每项报告保留状态、原因和实际重试记录。既有成品按原请求身份、路径及 PNG 和生成记录核验，规范文本的更新若未改变实际请求，可继续使用已交付的结果。

单图及批处理默认最多额外重试三次，用 `--retries 0` 可关闭。每项独立异步退避，等待期间归还请求并发许可，恢复时重新获取本机额度及对应 Provider 的额度。拿到请求许可后才登记可能计费的尝试。已确认未受理的提交可重试。参考图随生图请求一起提交，连接建立后发生超时或传输中断，且渠道无法查询或确认是否已受理时，保留待核实记录。使用原参数及输出路径恢复同一次尝试。若此时已同步新规范或修改模板，应在临时工作区使用当时的模板与版本依据，指定原清单和路径恢复已计费结果。已返回下载地址的请求只续下载，已收到本次付费结果的请求只补齐 PNG 和生成记录。下载地址失效时先核对服务回执。

在本机渠道配置的顶层可添加 `reliability`，以渠道名称为键。下例为方舟默认策略。兼容渠道默认每次请求及传输最长 175 秒，单任务最长 715 秒。

```json
{
  "reliability": {
    "ark": {
      "connect_timeout_seconds": 20,
      "request_timeout_seconds": 120,
      "io_timeout_seconds": 120,
      "task_timeout_seconds": 495,
      "breaker_failures": 5,
      "breaker_cooldown_seconds": 30,
      "breaker_probes": 1
    }
  }
}
```

传输超时限制请求上传和响应读取，单次操作采用请求、传输和任务剩余时间三者中的较小值。按实际生成耗时设置上限。总超时包含退避时间，`Retry-After` 超出剩余时间时，本项结束。熔断只在当前进程内生效。同一生成端点或下载主机进入冷却后，本次调用会报告可恢复失败，其他端点继续执行。冷却到期且仍有任务时，允许配置数量的探测请求。


## 故事素材反向提取

故事、服装、玩具、设备或环境中已确认设计的小幅衍生与画稿局修默认用 Rust 调用 KimiArena。固定场景的新机位使用 KimiArena，实送已审基准、同版平面和相关正式设备。实际输入已确认原图。正式交付给出可定位的成图；源文件和回执在确有续作、排查或计费需要时保留。确定性裁剪、导出和 SVG 使用相应本地工具。

## 跨年龄适配要求

默认主线及独立素材的旧命令沿原提示词和缓存格式。已付款或保存的历史任务重跑时使用原配置、参考与输出目录。显式阶段、同框角色、分阶段场景及少先队条件在通用模板之上使用阶段模板。学龄前正式参考在资产清单验收后可直接加载；尚无正式身份的阶段须显式选择初始角色设计并提供设计参考。八阶段模板已在 ../image-cli/prompts/age-stages/，标准及视觉身高以[角色设定](../../docs/认识小乐.md#跨年龄成长设定)为准。

- 外部 JSON/YAML/TOML 项目配置定义阶段、模板、身份参考及启用状态、标准赤足身高、ordinary/children 视觉身高（单值或完整范围，不随机取值）、服装、手表、活动及适用条件。建议 CLI --age-stage、清单 age_stage；未指定默认主线，显式未知阶段、缺模板、失效路径或必要参考不足明确报错，不回退。--visual-height 仅覆盖视觉尺度。独立素材不注入角色条件。各批次条目独立，可混合阶段与场景。
- 条件层：通用画风/人体/光影、阶段身份、正式参考、场景尺度、服装鞋履、随身物品、环境时间、活动认知、构图动作、改动保留及适用负向限制。通过显式配置适用范围及覆盖关系避免重复与冲突，不关键词猜测、不复杂语义分析。校园宿舍等仅适用场景注入；其他阶段不反复提主线年龄或注入其儿童手表、低龄服装、学习限制。模板 UTF-8 外置，下一次调用即时生效；允许 Provider 专属适配而不分裂身份。
- 红领巾沿同一个跨年龄条件组合处理。以人物实际年级、入队或离队状态、活动是否适用为条件选择小号或大号；场景或身份不适用时省略佩戴提示。先在离线预览覆盖幼儿园、低年级入队前后、高年级、初一、初二离队前及仪式、离队后、初三以后和居家收藏。多人场景以各自状态计算。设定见[成长阶段的红领巾](../../docs/小乐的小书桌.md#成长阶段的红领巾)。

- 参考索引复用资产清单，区分未建立、待双审、正式启用。普通故事只自动加载对应正式身份；初始角色设计可显式跨阶段参考。区分当前身份、跨年龄身份、画风、服装、动作、道具、环境、编辑目标；其他用途不得覆盖当前身份，必要参考超过模型上限报错。普通精修及衍生锁定阶段，显式成长设计才改变。精修核对成图哈希对应的回执、已登记正式身份及资产清单的 age_stages。跨阶段正式故事入库时同步登记 age_stages，PNG 移动或改名仍可核对。支持多年龄人物、历史照片及回忆独立绑定身份、位置、身高、参考与动作；实时镜面/自拍保持当前身份。单人物调用保持简洁。
- 结构化冲突校验：阶段与身份、学段、适用尺码/物品、多人绑定、独立素材误注入。成年参与儿童向活动不是冲突。美术判断由 Agent 与双审承担，不为每个生理特征新增参数。保持 MIT 通用性，项目规则外置，不引入数据库、后台服务或新调度器。
- 生成记录及缓存键含阶段、标准/视觉身高、场景、实际有序参考用途与哈希、模板配置版本、完整提示词。历史已提交/计费/待核实请求按原配置及参考恢复，避免重复计费。保留单图、编辑、混合批次、并发、异步重试、超时、熔断、缓存及原有接口。
- 离线 --print-prompt 验证八阶段×两场景全部16组合、显式覆盖、混合批次、独立素材、年龄锁定、跨阶段设计、多人及历史照片、参考启用、条件隔离/去重/冲突、模板即时生效、历史恢复及旧命令兼容。真实付费验证结合实际成长任务。单机实现、另一机独立复审及继续创作；本地同源码双平台构建、实际二进制验收及同版双审后交付、不建临时工作树。更新项目配置、模板、相关规范及实际蜂巢卡，直接替换冲突旧条款。交付后回归创作，不无限扩充参数。
