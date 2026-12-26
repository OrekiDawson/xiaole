# 小乐的图生图工具

Windows 与 Linux 的 Codex 都可以使用本机已授权的火山方舟 SDK 调用 Seedream 5.5（`doubao-seedream-5-5-261028`），或用已配置的 KimiArena 做 GPT Image 精调。复用已有 Python 环境中的 `arkruntime` 和 `httpx`。Windows 使用现有用户环境变量，Linux 在已加载 `.bashrc` 的交互式 Bash 中运行，脚本从进程环境继承凭据。凭据留在各自设备，由工具直接读取。

## 角色编辑

从[绘本水粉提示词模板](gouache-storybook-prompt.txt)开始，填写动作、道具、接触点、机位、光线和本轮改动范围。对照[正式风格参考集](../../docs/参考资料/水粉绘本画风参考.md)选择切题的场景参考。现有工具可用 `pose=` 传入兼作构图与笔触参考的一张图，并在提示词里说明用途；含角色的请求仍由工具载入唯一身份基准。摇摇车另带正式结构图，优先保留结构与身份所需的参考位置。

- 每次有小鲸童出现都使用 `--scope character`。脚本会从正式仓库取 `HEAD-ARK55-01` 高清 PNG、核对 SHA-256，并把原画放在输入图 1。缺原画或校验不符时停止；上一轮出图不能替代身份基准。
- 保留模板中的学习用品限制段，角色、场景和独立道具模式均适用，实际看图按[全项目学习用具规则](../../docs/学习与校园.md#学习用具与画面边界)复核。
- 提示词文件须分别写明 `改动：…` 和 `保留：…`。保留正式头部、体态和绘本气质；实际 11 岁、赤足 145 cm、面部视觉约 7～8 岁、服装审美约 5～7 岁且符合 145 cm 体型。年龄设定是对原画的说明，不要求模型重新设计外观。
- 可重复使用 `--reference 用途=路径`：`edit` 是局部编辑目标（最多一张），`prop` 是道具结构图，`device` 是已获授权的设备图，`pose` 是姿态与构图图。工具最多接收四张图，角色模式的四张包括原画。角色身份用图 1，道具结构用对应的道具图；只有已授权的参考图可送至方舟。
- 无角色的独立道具、背景、原创素材用 `--scope assets`。只有这个模式允许不提供参考图。它不能用于小鲸童的脸、头发、角色分层或剪影；这里由提交者如实选择，脚本不做语义识别。

## 离线检查与提交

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

## 正式仓库归档

- 脚本：`tools/seedream/ark_image.py`（合并 KimiArena GPT Image 支持后的 SHA-256 `b643c112f1af2d290caaffa9e58ba8e2ae936ac669286b7a8570749c1493a3b8`）。
- 离线测试：`tests/seedream/test_ark_image.py`。
- 六项 Seedream 离线测试已通过；正式 `HEAD-ARK55-01` 高清原 PNG、D2 压缩校样、R2 结构图三图离线预检通过；`arkruntime` 0.30.0 的参数签名核对通过。本节记录当时的离线预检范围。实际出图记录见各作品的 PNG 与同名 JSON。

## KimiArena GPT Image 精修

原有方舟命令不变。精修使用 --provider kimiarena，固定走已通过**单次实际多参考编辑验证**的 `gpt-image-2` 与现有渠道的 `/images/edits`。加 `edit=` 指定编辑对象；有小鲸童时自动校验并加入正式原画，还须加 `prop=` 道具设计图。提示词分别写「改动」与「保留」，不重新设计角色。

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
| 正式服装 | `--wardrobe-id` | `wardrobe_id` | 稳定款式编号从 [可调用衣柜登记](../image-cli/wardrobe.json)映射至[资产清单](../../美术资产清单.json)的现行参考图，自动加载并校验哈希。未接入的款式不冒充已验收参考。单次无编号可显式提交 `wardrobe=`，二者择一；无编号或参考时按任务正文所指复用合规格服装。新服装先登记，用 `wardrobe-reference` 制作。 |
| 人物活动 | `--activity` 可重复 | `activities` 数组 | `study/toy-play/gymnastics/military-training/military-break/watch-photo/watch-call/watch-pair`。体操用 `pose=` 指定标准示范截图并在正文写明拍位；正式军训与自由休息择一。手表通话与碰一碰使用儿童场景。 |
| 表情、景别 | `--expression`、`--shot` | `expression`、`shot` | 表情 `neutral/focused/serious/joyful/curious/tired`，景别 `close-up/medium/full-body/wide`。具体眼神、口型、机位仍在正文写。正式军训禁笑，不能同时选 `joyful`。 |
| 配饰、固定人物 | `--accessory`、`--fixed-character` 可重复，`--cast` | `accessories`、`fixed_characters` 数组，`cast` | 配饰为 `watch-worn/watch-removed/red-scarf`。使用手表时不能同时取下。配角可选 `fixed/extras/mixed`，可列固定人物名称并用 `cast=` 补充正式参考。 |
| 背景和编辑范围 | `--background`、`--edit-mode` | `background`、`edit_mode` | 背景可选 `environment/paper/transparent`。透明选项只影响提示词，成图仍需检查 alpha。编辑默认 `local`，也可显式选 `global-adjustment` 统一处理明确要求的全幅色光或笔触。未经指定的内容保留。 |

参考图最多四张，含身份和自动加载的衣柜图。Seedream 原画在前，GPT Image 的编辑目标在前。角色的 GPT Image 编辑仍需一份具体的设计依据（`prop=` 或衣柜参考）。批量 JSON 是任务数组，表中字段写在每项顶层，路径相对清单目录。未知字段报错，防止参数拼写错误被忽略。

临时 CI 离线测试两种场景尺度、视觉身高覆盖、独立素材隔离、正式校服与体操条件、精修保留范围及冲突校验。在两个平台运行实际构建产物，导出完整提示词和中文帮助随构建产物上传，作为 PR 审查证据。

## 本机缓存与请求核对

缓存位于系统用户缓存目录下的 `xiaole-image`，可用全局 `--cache-dir` 指定本机路径。缓存包含按内容校验的参考图、提示词、角色与衣柜索引及完整成图。它不保存 API Key、Token 或代理凭据。模板、适用规范、参考图内容或顺序、提示词、渠道、模型或生成参数变化会使用新键。使用相同输入且有完整有效成图时，`--execute` 默认复用成图并交付新输出名和同名 JSON。需要新候选时加 `--no-cache`，仍检查同键正在进行和待核实的请求。每个请求键独立占用，互异任务可并行，输出文件名也继续独立占用。

`xiaole-image cache status` 查看条目数及占用，`cache list` 列出条目，`cache clean` 清理可安全删除的缓存数据。清理保留原画、输出目录的 PNG 和 JSON、正在使用的条目和待核实计费状态。计量结果不明时，先凭本机请求记录及服务回执核对，再人工处理对应的待核实记录。

## 统一 Rust 工具的构建、验收与交付

Codex 在 PR 修改源码。Rust 的依赖解析、编译和自动化测试全由临时 GitHub Actions 执行。Windows 使用 windows-latest 自带的 MSVC 构建 `x86_64-pc-windows-msvc`，Linux 使用 ubuntu-latest 构建 `x86_64-unknown-linux-gnu`。两位 Codex 下载同一 Actions Run 中各自平台的产物，在实体电脑上验证版本、离线预检与必要的渠道操作。Kody 在 PR 独立审阅源码及实测证据。

反馈注明 Commit SHA、Actions Run、平台、工具版本、复现命令、经脱敏的输出或图片，以及预期与实际差异和具体修改建议。源码推断标为待验证建议。只做必要的服务调用，自动化测试使用本地模拟数据，真实 API Key 和代理凭据由本机运行环境提供。修复后以新构建产物复验。

双方验收和独立审查通过后，CI 把对应产物提交至 tools 的平台目录。合并后从 main 清理临时工作流，保留 tools 内模板。以后按需恢复模板，普通素材及文档更改不触发编译。实际交付通过后清理两台实体电脑的 Rustup、Rust、Cargo、已安装的 Cargo 工具、Registry 和 Git 依赖缓存、相关 target 和临时构建文件。经核实仅为 Rust 编译安装且无其他用途的依赖可移除。保留源码、Cargo 配置与锁文件、模板、文档、正式二进制、未提交源码、创作素材、本机凭据及其他程序使用的运行时。清理后用仓库正式二进制重复必要验证。
