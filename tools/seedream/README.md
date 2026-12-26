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

## 统一 Rust 工具的构建、验收与交付

Codex 在 PR 修改源码。Rust 的依赖解析、编译和自动化测试全由临时 GitHub Actions 执行。Windows 使用 windows-latest 自带的 MSVC 构建 `x86_64-pc-windows-msvc`，Linux 使用 ubuntu-latest 构建 `x86_64-unknown-linux-gnu`。两位 Codex 下载同一 Actions Run 中各自平台的产物，在实体电脑上验证版本、离线预检与必要的渠道操作。Kody 在 PR 独立审阅源码及实测证据。

反馈注明 Commit SHA、Actions Run、平台、工具版本、复现命令、经脱敏的输出或图片，以及预期与实际差异和具体修改建议。源码推断标为待验证建议。只做必要的服务调用，自动化测试使用本地模拟数据，真实 API Key 和代理凭据由本机运行环境提供。修复后以新构建产物复验。

双方验收和独立审查通过后，CI 把对应产物提交至 tools 的平台目录。合并后从 main 清理临时工作流，保留 tools 内模板。以后按需恢复模板，普通素材及文档更改不触发编译。实际交付通过后清理两台实体电脑的 Rustup、Rust、Cargo、已安装的 Cargo 工具、Registry 和 Git 依赖缓存、相关 target 和临时构建文件。经核实仅为 Rust 编译安装且无其他用途的依赖可移除。保留源码、Cargo 配置与锁文件、模板、文档、正式二进制、未提交源码、创作素材、本机凭据及其他程序使用的运行时。清理后用仓库正式二进制重复必要验证。
