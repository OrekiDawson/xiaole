# 小鲸童 Seedream 图生图

仅在 Oreki-Desktop 用火山方舟 Python SDK 调用 Seedream 5.5（`doubao-seedream-5-5-261028`）。不调用 DSH Go 对话接口或退役的 Claude 渠道，不改现有原画。使用本机已有的独立 Python 环境（安装 `arkruntime` 和 `httpx`）。真正提交时只读取 Windows 用户环境或当前进程中的 `ARK_API_KEY`，缺失则停止。不要将凭据放进提示词、文件名或项目文件。

## 角色编辑

从[绘本水粉提示词模板](gouache-storybook-prompt.txt)开始，填写动作、道具、接触点、机位、光线和本轮改动范围。对照[正式风格参考集](../../assets/design/baselines/gouache-storybook/README.md)选择切题的场景参考。现有工具可用 `pose=` 传入兼作构图与笔触参考的一张图，并在提示词里说明用途；含角色的请求仍由工具载入唯一身份基准。摇摇车另带正式结构图，优先保留结构与身份所需的参考位置。

- 每次有小鲸童出现都使用 `--scope character`。脚本会从正式仓库取 `HEAD-ARK55-01` 高清 PNG、核对 SHA-256，并把原画放在输入图 1。缺原画或校验不符时停止；上一轮出图不能替代身份基准。
- 提示词文件须分别写明 `改动：…` 和 `保留：…`。保留正式头部、体态和绘本气质；实际约 10～11 岁、赤足 140 cm、面部视觉约 7～8 岁、服装审美约 5～7 岁且符合 140 cm 体型。年龄设定是对原画的说明，不要求模型重新设计外观。
- 可重复使用 `--reference 用途=路径`：`edit` 是局部编辑目标（最多一张），`prop` 是道具结构图，`device` 是已获授权的设备图，`pose` 是姿态与构图图。工具最多接收四张图，角色模式的四张包括原画。角色身份用图 1，道具结构用对应的道具图；只有已授权的参考图可送至方舟。
- 无角色的独立道具、背景、原创素材用 `--scope assets`。只有这个模式允许不提供参考图。它不能用于小鲸童的脸、头发、角色分层或剪影；这里由提交者如实选择，脚本不做语义识别。

## 离线检查与提交

以下命令以正式仓库根目录（Oreki-Desktop 的 `deepy-boy-companion`）为起点；Python 虚拟环境仍复用桌面现有位置。先创建本轮提示词文件；此前交付的提示词和图片保留原字节。

~~~powershell
$arkPython = '..\xiaojingtong-natural-pet\local-image-lab\.ark-runtime-venv\Scripts\python.exe'
$arkScript = 'tools/seedream/ark_image.py'
& $arkPython -X utf8 -B $arkScript --scope character --prompt '<本轮提示词.txt>' --name '<新的候选名称>' --reference 'prop=<已经批准的道具结构图.png>'
~~~

离线检查不读取凭据、不访问网络、不写图片。桌面负责人确认现有额度、输入和排队状态后，对同一命令加 `--execute` 才会提交一次请求。已有同名 PNG 或 JSON 时停止；网络超时或提交结果不明时先核对方舟用量和产物，不用换名直接重发。

正式仓库的 `tools/seedream/ark_image.py` 直接运行会输出到仓库忽略的 `tmp/seedream/`；桌面工作副本仍输出到 `xiaojingtong-natural-pet/concepts/ark/`。每张 PNG 配一份同名 JSON，记录模型与 SDK 版本、发送的提示词、实际尺寸配置、有序参考图角色与 SHA-256、输出尺寸和校验值；不保存凭据、图像 Base64、绝对参考路径或完整服务响应。审阅后由发布负责人将有价值且经授权留存的 PNG、JSON 和必要参考图归入正式资产登记，不将临时输出整目录提交。

成图只证明参考编辑请求成功。角色一致性、童趣、道具真实性及动作自然度仍需实际看图；整图不是 Live2D 分层，相关交付和发布按现有任务书另行验收。

## 正式仓库归档

- 脚本：`tools/seedream/ark_image.py`（合并 KimiArena GPT Image 支持后的 SHA-256 `759d8560d0923deb3f1a4ede5e7e0b3eae405679838444caac3e6d9c2987410d`）。
- 离线测试：`tests/seedream/test_ark_image.py`。
- 六项 Seedream 离线测试已通过；正式 `HEAD-ARK55-01` 高清原 PNG、D2 压缩校样、R2 结构图三图离线预检通过；`arkruntime` 0.30.0 的参数签名核对通过。**Seedream 多参考真实出图仍为 NOT RUN**，没有调用或产生费用。

## KimiArena GPT Image 精修

原有方舟命令不变。精修使用 --provider kimiarena，固定走已通过**单次实际多参考编辑验证**的 `gpt-image-2` 与现有渠道的 `/images/edits`。加 `edit=` 指定编辑对象；有小鲸童时自动校验并加入正式原画，还须加 `prop=` 道具设计图。提示词分别写「改动」与「保留」，不重新设计角色。

默认只离线检查。仅在确认本进程由现有 KimiArena 渠道启动时，才同时加 `--execute` 和 `--use-active-kimiarena-channel`。脚本复用进程已有渠道凭据，不读取凭据库、不改对话配置、不跳转、不自动重试、不换供应商。若提交后失败，留存本地 `.attempt` 防同名重发；先核对本次请求是否出图或计量，再决定下一步。

离线测试在 `tests/seedream/test_kimiarena.py`（4 项 PASS）；电脑Codex另完成一次实际 `POST /images/edits` 验收（`gpt-image-2`、`n=1`、`quality=low`、`size=auto`，同时带 HEAD-ARK55-01、R2 与 D2-02），HTTP 200 返回 1215×1295 PNG，原始 PNG/JSON/说明归档于 `assets/design/kiddie-ride/experiments/kimiarena-gpt-image-edit-probe/`。该样张仅证明接口可用，机械未通过、不是定稿或发行素材；没有再次发真实请求。
