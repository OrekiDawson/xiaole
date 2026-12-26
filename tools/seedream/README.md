# 小乐的图生图工具

当前制作入口为统一 Rust CLI。通过 Git 同步仓库后，Windows 使用 [xiaole-image.exe](../image-cli/bin/x86_64-pc-windows-msvc/xiaole-image.exe)，Linux 使用 [xiaole-image](../image-cli/bin/x86_64-unknown-linux-gnu/xiaole-image)。运行 `--help` 查看命令、渠道配置和双平台示例；开画前用 `--print-prompt` 离线核对。两平台使用 GitHub Actions 发布的同一批次文件，运行无需本地 Rust 环境。现行配置见[提示词与中文帮助](#统一-rust-工具的提示词与中文帮助)。

## 旧 Python 入口记录

下文的 Python 命令和验收记录保留供历史画稿追溯。新任务使用上面的 Rust 工具。

Windows 与 Linux 的 Codex 都可以使用本机已授权的火山方舟 SDK 调用 Seedream 5.5（`doubao-seedream-5-5-261028`），或用已配置的 KimiArena 做 GPT Image 精调。复用已有 Python 环境中的 `arkruntime` 和 `httpx`。Windows 使用现有用户环境变量，Linux 在已加载 `.bashrc` 的交互式 Bash 中运行，脚本从进程环境继承凭据。凭据留在各自设备，由工具直接读取。

### 角色编辑

从[绘本水粉提示词模板](gouache-storybook-prompt.txt)开始，填写动作、道具、接触点、机位、光线和本轮改动范围。对照[正式风格参考集](../../docs/参考资料/水粉绘本画风参考.md)选择切题的场景参考。现有工具可用 `pose=` 传入兼作构图与笔触参考的一张图，并在提示词里说明用途；含角色的请求仍由工具载入唯一身份基准。摇摇车另带正式结构图，优先保留结构与身份所需的参考位置。

- 每次有小乐出现都使用 `--scope character`。脚本会从正式仓库取 `HEAD-ARK55-01` 高清 PNG、核对 SHA-256，并把原画放在输入图 1。缺原画或校验不符时停止；上一轮出图不能替代身份基准。
- 保留模板中的学习用品限制段，角色、场景和独立道具模式均适用，实际看图按[全项目学习用具规则](../../docs/学习与校园.md#学习用具与画面边界)复核。
- 提示词文件须分别写明 `改动：…` 和 `保留：…`。保留正式头部、体态和绘本气质；实际 11 岁、赤足 145 cm、面部视觉约 7～8 岁、服装审美约 5～7 岁且符合 145 cm 体型。年龄设定是对原画的说明，不要求模型重新设计外观。
- 可重复使用 `--reference 用途=路径`：`edit` 是局部编辑目标（最多一张），`prop` 是道具结构图，`device` 是已获授权的设备图，`pose` 是姿态与构图图。工具最多接收四张图，角色模式的四张包括原画。角色身份用图 1，道具结构用对应的道具图；只有已授权的参考图可送至方舟。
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

正式仓库的 `tools/seedream/ark_image.py` 直接运行会输出到仓库忽略的 `tmp/seedream/`；桌面工作副本仍输出到 `xiaojingtong-natural-pet/concepts/ark/`。每张 PNG 配一份同名 JSON，记录模型与 SDK 版本、发送的提示词、实际尺寸配置、有序参考图角色与 SHA-256、输出尺寸和校验值；不保存凭据、图像 Base64、绝对参考路径或完整服务响应。审阅通过后，将合格的 PNG、JSON 和必要参考图登记并推到 GitHub 主分支。

成图只证明参考编辑请求成功。角色一致性、童趣、道具真实性及动作自然度仍需实际看图；整图不是 Live2D 分层，相关交付和发布按现有任务书另行验收。

### 正式仓库归档

- 脚本：`tools/seedream/ark_image.py`（合并 KimiArena GPT Image 支持后的 SHA-256 `b643c112f1af2d290caaffa9e58ba8e2ae936ac669286b7a8570749c1493a3b8`）。
- 离线测试：`tests/seedream/test_ark_image.py`。
- 六项 Seedream 离线测试已通过；正式 `HEAD-ARK55-01` 高清原 PNG、D2 压缩校样、R2 结构图三图离线预检通过；`arkruntime` 0.30.0 的参数签名核对通过。本节记录当时的离线预检范围。实际出图记录见各作品的 PNG 与同名 JSON。

### KimiArena GPT Image 精修

原有方舟命令不变。精修使用 --provider kimiarena，固定走已通过**单次实际多参考编辑验证**的 `gpt-image-2` 与现有渠道的 `/images/edits`。加 `edit=` 指定编辑对象；有小乐时自动校验并加入正式原画，还须加 `prop=` 道具设计图。提示词分别写「改动」与「保留」，不重新设计角色。

默认只做离线检查。本机已配置 `KIMIARENA_API_KEY` 时，实际请求加 `--execute --use-kimiarena-env`。由现有 KimiArena 渠道注入凭据的进程可加 `--execute --use-active-kimiarena-channel`。两种方式均沿用现有的 KimiArena 编辑地址。若提交后失败，留存本地 `.attempt` 防同名重发；先核对本次请求是否出图或计量，再决定下一步。

离线测试在 `tests/seedream/test_kimiarena.py`（4 项，需安装 httpx；修复路径与新版原画文件名断言后实跑 PASS）；电脑Codex另完成一次实际 `POST /images/edits` 验收（`gpt-image-2`、`n=1`、`quality=low`、`size=auto`，同时带 HEAD-ARK55-01、R2 与 D2-02），HTTP 200 返回 1215×1295 PNG，原始 PNG/JSON/说明归档于 [局部编辑接口样张](../../技术资料/制作验证/摇摇车局部编辑接口样张/局部编辑接口样张.md)。该样张仅证明接口可用，机械未通过、不是定稿或发行素材；没有再次发真实请求。

## 统一 Rust 工具的网络策略

Seedream 使用自己的 HTTP 客户端，默认强制直连，不继承全局代理环境。GPT Image 使用另一个 HTTP 客户端，默认经本机已经配置的代理。API 请求、参考图随请求上传和结果下载都使用该渠道的同一客户端。工具不保存代理地址或凭据。排障时可用 `--network direct` 明确直连，或用 `--network proxy` 明确使用本机代理。没有可用代理时，代理模式在发送请求前提示检查配置。

## 统一 Rust 工具的提示词与中文帮助

同步仓库后运行 `xiaole-image --help` 查看完整简体中文说明、参数和两平台示例。`-h` 与无参数运行显示同一说明，Windows 也接受 `/h`。`generate`、`edit`、`refine` 和 `batch` 各有独立帮助。帮助无需读取仓库或凭据。离线预检为默认行为，`--print-prompt` 输出预检后实际交给渠道的完整提示词，`--execute` 才发起计费请求，二者互斥。

提示词正文写具体构图、动作、情绪、用色和本轮需要修改或保留的内容。Rust 按显式条件组合仓库内 [UTF-8 模板](../image-cli/prompts/)，不从正文关键词推断参数。角色任务及含编辑目标的任务需要写出非空的「改动」和「保留」。未指定的非必要条件留给任务正文；模板文件改字无需重新编译。

| 条件 | CLI 选项 | 批量 JSON 字段 | 取值与组合 |
| --- | --- | --- | --- |
| 范围与模式 | `--scope` 和子命令 | `scope`、`action` | `character` 加入并校验 HEAD-ARK55-01，`assets` 用于独立素材。子命令 `generate`、`edit`、`refine`。 |
| 场景及视觉身高 | `--scene`、`--visual-height` | `scene`、`visual_height` | 角色必选 `children`（约 140 厘米）或 `ordinary`（145～150 厘米）。可显式指定正整数厘米值，替换默认观感。实际仍为 11 岁、标准赤足 145 厘米，沿用正式角色和面容。独立素材省略两项。场景由 Agent 按[任务书](../../任务书.md#两种场景同一个小乐)选定。 |
| 创作类型 | `--creation` | `creation` | 角色可选 `illustration`、`pose-reference`、`wardrobe-reference`；独立素材可选 `asset`、`prop-sheet`、`background-plate`。省略时只保留范围规则。 |
| 季节、地点、时段 | `--season`、`--location`、`--time-of-day` | `season`、`location`、`time_of_day` | 四季可选 `spring/summer/autumn/winter`，地点填具体地点，时段可选 `morning/day/evening/night`。季节和时段影响光线，季节也影响环境及服装适宜性，已选衣柜款和本轮明确要求优先。 |
| 正式服装 | `--wardrobe-id` | `wardrobe_id` | 稳定款式编号直接查[资产清单](../../美术资产清单.json)中标为已制作验收的正式服装参考。[衣柜映射](../image-cli/wardrobe.json)补充正式编号与既有款式图资产号不同的情况。自动核对参考图哈希。单次无编号可显式提交 `wardrobe=`，二者择一；无编号或参考时按任务正文所指复用合规格服装。新服装先登记，用 `wardrobe-reference` 制作。 |
| 人物活动 | `--activity` 可重复 | `activities` 数组 | `study/toy-play/gymnastics/military-training/military-break/watch-photo/watch-call/watch-pair`。体操用 `pose=` 指定标准示范截图并在正文写明拍位；正式军训与自由休息择一。手表通话与碰一碰使用儿童场景。 |
| 表情、景别 | `--expression`、`--shot` | `expression`、`shot` | 表情 `neutral/focused/serious/joyful/curious/tired`，景别 `close-up/medium/full-body/wide`。具体眼神、口型、机位仍在正文写。正式军训禁笑，不能同时选 `joyful`。 |
| 配饰、固定人物 | `--accessory`、`--fixed-character` 可重复，`--cast` | `accessories`、`fixed_characters` 数组，`cast` | 配饰为 `watch-worn/watch-removed/red-scarf`。使用手表时不能同时取下。配角可选 `fixed/extras/mixed`，可列固定人物名称并用 `cast=` 补充正式参考。 |
| 背景和编辑范围 | `--background`、`--edit-mode` | `background`、`edit_mode` | 背景可选 `environment/paper/transparent`。透明选项只影响提示词，成图仍需检查 alpha。编辑默认 `local`，也可显式选 `global-adjustment` 统一处理明确要求的全幅色光或笔触。未经指定的内容保留。 |

通用活动模板按实际参与人物编写，独立素材范围也可描述不含小乐的配角活动。小乐约五岁儿童的娱乐兴趣随正式角色条件注入，其他人物按自己的年龄和设定表现。

参考图最多四张，含身份和自动加载的衣柜图。Seedream 原画在前，GPT Image 的编辑目标在前。角色的 GPT Image 编辑仍需一份具体的设计依据（`prop=` 或衣柜参考）。批量 JSON 是任务数组，表中字段写在每项顶层，路径相对清单目录。未知字段报错，防止参数拼写错误被忽略。

临时 CI 离线测试两种场景尺度、视觉身高覆盖、独立素材隔离、正式校服与体操条件、精修保留范围及冲突校验。在两个平台运行实际构建产物，导出完整提示词和中文帮助输出至 CI 日志，作为 PR 审查证据。

## 可配置的 OpenAI 兼容渠道

用 `--config` 指定本机 JSON，默认读取系统用户配置目录下的 `xiaole-image/providers.json`。配置记录 Provider 名称、API Base URL、凭据环境变量名、网络策略和各模型能力，凭据继续由本机环境提供。保留 `ark`（`seedream`）原生协议及默认直连；OpenAI 兼容渠道默认经本机代理。历史 `kimiarena` 仍可用已有渠道配置，新增渠道或同名自定义配置使用同一个 JSON 入口。

根级 `default_provider` 和 `default_model` 配置默认选择，每个 Provider 可分别定义具名模型及自己的 `default_model`。`--provider`、`--model` 和 `--network` 临时覆盖。模型声明 API 模型 ID 和支持的生成、编辑、参考图、尺寸及质量能力，详见内置帮助。能力不符在预检直接报错。配置更新无需重新编译。

结果下载继续使用对应渠道的网络客户端，向结果地址下载时不发送渠道 API Key。缓存键区分 Provider、服务端点、模型和实际参数。用本地模拟请求验证不同渠道和模型、参数校验、路由和缓存隔离，不使用真实额度。

## 本机缓存与请求核对

缓存位于系统用户缓存目录下的 `xiaole-image`，可用全局 `--cache-dir` 指定本机路径。缓存包含按内容校验的参考图、提示词、角色与衣柜索引及完整成图。它不保存 API Key、Token 或代理凭据。模板、适用规范、参考图内容或顺序、提示词、渠道、模型或生成参数变化会使用新键。使用相同输入且有完整有效成图时，`--execute` 默认复用成图并交付新输出名和同名 JSON。需要新候选时加 `--no-cache`，仍检查同键正在进行和待核实的请求。每个请求键独立占用，互异任务可并行，输出文件名也继续独立占用。

`xiaole-image cache status` 查看条目数及占用，`cache list` 列出条目，`cache clean` 清理可安全删除的缓存数据。清理保留原画、输出目录的 PNG 和 JSON、正在使用的条目和待核实计费状态。计量结果不明时，先凭本机请求记录及服务回执核对，再人工处理对应的待核实记录。

## 统一 Rust 工具的构建、验收与交付

### 两台设备的长期维护规则

台式机与笔记本上的 Codex 均可为统一工具的源码、缺陷修复和相关测试独立创建分支、提交改动及发起 PR。先更新工具文档和必要看板记录。按功能模块协调，每项修改由一人负责，提前对齐公共接口、参数结构、提示词模板和缓存格式。独立 PR 可并行开发、审查和测试。各负责人在合并前同步 `main`，解决冲突并核对兼容性，保持统一源码、入口、提示词规范和正式版本。

原画、人物、服装、玩具、场景、参考图等绘本素材经实看审阅后直接提交并推送 `main`。常规创作文档、任务书、专业规范和看板也直接提交 `main`。禁止素材 PR。工具 PR 只承载相关工具变更，不夹带无关绘本素材或创作文档。Kody 按需独立审查工具代码与证据，素材审阅由制作成员完成。创作提交照常进行，无需等待工具 PR 合并。

### 构建与候选提取

临时 GitHub Actions 负责 Rust 的依赖解析、编译和自动化测试。独立 PR 可单独构建测试，正式二进制由集成交付 PR 统一构建。使用 Windows MSVC `x86_64-pc-windows-msvc` 与 Linux GNU `x86_64-unknown-linux-gnu`。两平台 CI 通过后，将同批文件直接提交至当前集成交付 PR 分支的 `tools/image-cli/bin/` 对应平台目录。各设备用 `git fetch` 获取同一候选提交，从该提交提取本平台文件，在独立临时目录或干净工作树实跑，以免覆盖未提交的创作文件。保留候选 SHA、二进制 SHA-256 和实际运行证据。交付不使用 Actions Artifacts 或 Releases。

### Windows 原生终端验收

每次验收通过 `git fetch` 获取 CI 候选提交，提取其中的 `xiaole-image.exe`（`x86_64-pc-windows-msvc`），记录候选提交及二进制的 SHA-256。在实体 Windows 上分别打开原生 CMD（`cmd.exe`）和 PowerShell，以同一份可执行文件运行无参数、`--help`、`-h`、`/h`，以及 `generate`、`edit`、`refine`、`batch` 和 `cache` 的独立帮助。工具已有的其他子命令也分别验证，含 `cache status --help`、`cache list --help` 和 `cache clean --help`。

CMD 中直接传入 `/h`，确认收到完整的简体中文根帮助，和 `--help`、`-h`、无参数输出一致，无乱码或参数解析错误，退出码为 `0`。PowerShell 也核对同一组结果。帮助必须在没有仓库和渠道配置的测试目录中正常运行，且不读取凭据、不发起网络请求。查看两种终端实际显示的中文，再用按 UTF-8 解码的捕获输出核对完整性。每次执行后立即记录退出码，CMD 用 `echo %ERRORLEVEL%`，PowerShell 用 `$LASTEXITCODE`。

将两个终端的实际命令、中文输出和对应退出码连同候选提交及 Actions 链接留在 PR 验收证据中。自动化测试、PowerShell 或 Linux 运行结果均不能替代原生 CMD 的实测。

### 验收反馈与交付

反馈注明 Commit SHA、Actions Run、平台、工具版本、复现命令、经脱敏的输出或图片，以及预期与实际差异和具体修改建议。源码推断标为待验证建议。只做必要的服务调用，自动化测试使用本地模拟数据，真实 API Key 和代理凭据由本机运行环境提供。影响正式二进制的修复由 CI 构建新候选并复验。仅修改文档或工作流模板时，按实际影响验证。

双机实跑与适用的独立审查通过后，直接合并已验收的 Git 候选提交，沿用同一批二进制。移除临时工作流并保留 `tools/image-cli/workflow-template.yml`。清理仅为本工具编译设置的本地 Rust/Cargo 环境、组件及缓存，保留其他项目共用环境、正式二进制、创作工作和凭据。清理后复验正式工具的版本、帮助和离线预检。

## 统一 Rust 工具的维护验收范围

### 条件化提示词

Rust 负责参数校验、条件判断及模板组合；稳定提示词集中在可维护的外部 UTF-8 文本模板中，修改美术规则无需重新编译。保留旧脚本和水粉模板的全部有效约束，特别是其他参考图不得改变身份、年龄设定仅解释原画而不要求重新定龄或重画、独立素材不得设计小乐容貌。全局注入水粉画风、负面风格及学习用具与材料标识限制，具体内容以[美术规范](../../docs/美术规范.md)和[学习与校园](../../docs/学习与校园.md)为准。

使用明确的结构化字段和 `if` / `match` 分支。维护提示词组装时核对以下规则，具体 CLI 拼写以上方参数表和内置帮助为准。

| 条件 | 组装规则 |
| --- | --- |
| 角色/独立素材 | 角色锁定正式原画及中国男童身份、黑色短发、小呆毛、五官；独立素材不出现或设计小乐 |
| 场景分类 | 儿童场景约140 cm视觉观感；普通场景145～150 cm视觉观感 |
| 视觉身高 | 默认由场景决定，允许明确指定符合美术规范的表现尺度；实际11岁、赤足145 cm不变，不固定头身比或机械拉伸 |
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

先更新工具文档，再实施源码和模板变更。CI 离线覆盖条件组合、最终提示词、帮助入口、缓存命中与失效、并发保护及主动新候选；不为缓存测试重复消耗 API 额度。Codex 通过 git fetch 获取同一次 CI 提交的 Windows/Linux 实际构建产物运行验收，记录对应提交、命令、脱敏输出与 CI 链接；Kody 仅独立审查。CI 先提交候选二进制，验收后合并原提交，交付不使用 Actions Artifacts 或 Releases，移除临时工作流并保留模板。两台实体电脑验收通过后清理专用于本工具的 Rust/Cargo 编译环境和缓存，保留源码、锁文件、运行依赖及其他项目必要资产。仓库保留旧 Python 入口供历史画稿追溯，当前制作统一使用正式 Rust CLI。
