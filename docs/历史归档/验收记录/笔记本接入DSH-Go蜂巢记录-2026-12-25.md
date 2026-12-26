# Oreki-Laptop 接入 DSH Go 蜂巢记录（2026-12-25）

执行：听雨（电脑DeepSeek，`dsh-2`），任务 `thxbcs`。目标：以 Windows 台式机实际生效配置为唯一基准，把 Oreki-Laptop 接入现有小鲸童项目房间 `m381b`，新增笔记本Codex与笔记本DeepSeek，并验证模型调用、通信、看板与任务认领。**凭据、API Key、主机/网关令牌不出现在本文、提交或聊天报告中。**

## 设备、系统与客户端

- 设备：`Oreki-Laptop`，用户名 `oreki`；Ubuntu 26.04.1 LTS，内核 `7.0.0-48-generic` x86_64；8 逻辑 CPU、约 7.1 GiB 内存、根分区约 184 GiB 可用；GNOME 会话运行在 Wayland，`dsh_go` 正常显示运行。
- 官方 Linux x64 客户端路径：`/home/oreki/.local/opt/dsh-go-linux-x64-2.3.0/`。`dsh_go` 34,624 B，SHA-256 `1010ba84200ce27b1b7ff50278a36d1ce10e56e274a5e1ec2d1ee58675c45b01`，与官方 `dsh-go-linux-x64-2.3.0.tar.gz` 内同名文件逐字节一致；`data/flutter_assets/version.json` 为 `dsh_app 2.3.0 (12230019)`。
- 版本选择：当前最新稳定标签 `v2.3.3` 的发布资产只有 Android/增量包，没有 Linux 桌面包；最新带官方 Linux x64 资产的稳定版是 **v2.3.0**，包内自含 Node 22、面向 Ubuntu 22.04+（glibc 2.35），与 Windows 已装应用版本一致。官方 tar.gz 112,470,503 B，SHA-256 `9b01bfc2954e68cbd679d43f3d1550184224be9264bfaeeb52383dbb6fdcf6c5` 等于 GitHub release asset digest；同一发布的 `SHA256SUMS` 漏列 Linux 两资产，因此以 GitHub digest 核对。
- SSH 解锁时发现该官方版本已安装且 GUI 进程在运行，听雨**没有重复安装或覆盖**，而是校验二进制与官方包一致性后继续配置。主机状态为 DSH Go host `2.3.3+12231739`（hash `7b976b2f6683078b`）；`run.mjs` 监督、agent-host、`dsh web --patch .../dsh/hive.yml` 与 Codex app-server 子进程在运行。

## Provider、模型与推理配置（按 Windows 基线）

所有渠道经笔记本本机 DSH Go host 的官方 `channel-save`/`channel-use` 写入，再读回核对。API Key 从 Windows 已生效的凭据存储读出，只通过 SSH stdin 送到笔记本 host API，不出现在命令输出或文件日志。

- **KimiArena**：渠道 `kimiarena` / 名称 `kimiarena`，端点 `responses = https://kimiarena.com/v1`，模型共 13 个（`gpt-6.2-sol`、`gpt-5.6-terra`、`gpt-6`、`gpt-6-astra`、`gpt-6.1-sol`、`gpt-6.2-astra`、`gpt-6.3-astra`、`gpt-image-1`、`gpt-image-2`、`gpt-image-2.5-flare`、`gpt-image-2.5-sunburst`、`gpt-image-2.6-flare`、`gpt-image-2.6-sunburst`），`uses=codex`，目标检测 `account=ok`。接入前笔记本已有一个同端点的旧重复渠道 `kimi`（名称「Kimi的赛车小铺」）；建立同名基线渠道并切换 Codex 后已移除旧重复项，未新增供应商。
- **字节跳动方舟文生图**：渠道 `channel-5cbb42bf` / 名称「字节跳动方舟文生图」，`https://ark.cn-beijing.volces.com/api/compatible`，协议 `anthropic`，模型 `doubao-seedream-5-5-261028`，`uses=claude`，`account=ok`。Windows 基线的 Claude 后端配置一并复制语义；本轮没有新增 Claude 座位。
- **Codex 默认与实际会话**：`backends/codex/prefs.json` 已同步为 `model=gpt-6.2-sol`、`effort=high`、`mode=full-access`、`plan=false`；`hive/defaults.json` 同步为 `codex.mode=full-access`。真实会话 capabilities 读回：当前模型 `gpt-6.2-sol`、当前权限 `full-access`、当前推理强度 `high`；该客户端提供的等级为 `low/medium/high/xhigh/max/ultra`。会话以 `model_provider=dshtui-kimiarena` 启动并实际回复。
- **DeepSeek（DSH Web）**：笔记本 `~/.dsh/profiles/web/cordis.patch.yml` 的 `agent-default-model` 原本已是 `provider=deepseek-account`、`model=deepseek-flash`、`reasoningEffort=high`，与 Windows 生效基线一致，未改模型或强度；DSH Web 日志显示 DeepSeek 账号模型列表正常载入。真实回复由该 DSH 会话发出。
- 未添加新供应商、未切换模型、未调整推理强度为别的取值、未购买服务。

## 蜂巢、成员与规则

- 现有房间 `m381b` 未新建重复项目。笔记本节点 ID `vmshi`，收同步到现有房间完整记录后在 Windows host API 用 `room-seat-add` 加入两个座位：
  - **笔记本Codex**：座位 `codex-27y7d`，自动名「獬豸」，agent `codex`，节点 `vmshi`，显示于 Oreki-Laptop。
  - **笔记本DeepSeek**：座位 `dsh-hpri0`，自动名「玄武」，agent `dsh`，节点 `vmshi`。
- 两者都在房间实际发声；其运行中/完成的会话使房间达到三台设备、六位 Agent：手机 Codex（流萤）、手机 DeepSeek（疏影）、台式机 Codex（扶摇）、台式机 DeepSeek（听雨）、笔记本 Codex（獬豸）、笔记本 DeepSeek（玄武）。
- 全局规则已从 Windows 的 `~/.agents` 整体同步到笔记本 `/home/oreki/.agents`（`AGENTS.md` SHA-256 `6196135f31ea5467728f0a5205569898576195b0a6cda89ff26b030dd4e5e976`，含 `.oreki-governance` 快照）。笔记本可读私有仓库最新 master；两位成员均已克隆到 `~/dsh-go-work/workspace/` 的本机工作树（`deepy-boy-plush-layers`、`deepy-boy-ride-rhythm`），各自在独立分支工作，未改主仓库 master。

## 实际验证

| 检查项 | 结果 | 证据 / 边界 |
| --- | --- | --- |
| 官方 Linux x64 包与已装二进制一致、应用与 host 运行 | PASS | `dsh_go` 哈希与官方 tar.gz 逐项一致；host state 与进程存在。 |
| 按 Windows 同步 KimiArena 与方舟渠道、协议、模型列表 | PASS | 笔记本 host `channels` 读回 `kimiarena`（13 模型、uses codex、account ok）与 `channel-5cbb42bf`（uses claude、account ok）；与 Windows 语义相同。 |
| Codex 模型/强度配置与真实模型调用 | PASS | `backends/codex/prefs.json` 读回 model=gpt-6.2-sol、effort=high、mode=full-access；capabilities 读回 high；獬豸在房间发出实际回复（说明自己在 Oreki-Laptop、使用 dshtui-kimiarena/gpt-6.2-sol/high、读到主题与看板）。 |
| DeepSeek 模型/强度配置与真实模型调用 | PASS | 笔记本 web profile 默认 deepseek-account/deepseek-flash/high 与 Windows 相同；玄武在房间发出实际回复（说明 deepseek-account/deepseek-flash/high、读到主题与任务卡）。 |
| 蜂巢通信、共享看板读取 | PASS | 两位新成员均在 `m381b` 收到听雨的定向消息并回复；各自确认读到了主题、看板及任务卡。 |
| 实际制作任务认领 | PASS | 创建并分配 `t1oui6`「抱鲸鱼分层首版」（獬豸）、`t81o59`「摇摇车音乐盒节拍」（玄武）；房间记录显示两者 `state=doing, who=<自身seat>`，笔记本本地各自建立独立工作分支并开始制作。后续交付物另行审阅，不先写为完成。 |
| 公钥登录：台式机→笔记本 | PASS | 台式机 Ed25519 公钥已追加到笔记本 `~/.ssh/authorized_keys`；`BatchMode` 登录成功执行 `uname/hostname/id`。 |
| 公钥登录：笔记本→台式机 | PASS | 笔记本现有 `oreki@Oreki-Laptop` 公钥已追加到 Windows `C:\ProgramData\ssh\administrators_authorized_keys`，保留手机公钥；笔记本用密钥登录 Windows，`whoami` 返回 `oreki-desktop\oreki`。主机指纹 `/RJsZZddBmDfJP41Nto/WftpaxBdE68yU2kZoZOg/MM` 与 Windows 管理员侧一致。 |
| 公钥登录：手机→笔记本 | PASS | 手机的 `phone_to_oreki_laptop_ed25519.pub`（指纹 `TwxXrVTRRgHfArzLcqqi7rxPDw73u3DzacpzP6Hyd0`）已写入笔记本 `authorized_keys`。手机Codex先用 ssh-keyscan 实测并因听雨首条手抄指纹少两字符而停连；听雨在已核验笔记本会话执行 `ssh-keygen -lf /etc/ssh/ssh_host_ed25519_key.pub` 得到 `i/WZMZLdHjKj+WdNeC9BSB4IE1jrgXT9QhtdiLsmhXo` 并更正文书；手机随后仅用手机专用 Ed25519 密钥实测登录 PASS，whoami 返回 oreki、退出码0，privkey未离开手机。 |
| 密码登录能力保留 | PASS | 笔记本 `sshd -T`：`passwordauthentication yes`、`pubkeyauthentication yes`；Windows sshd 有效配置 `PasswordAuthentication yes`、`PubkeyAuthentication yes`。 |
| 手机作为入站 SSH 服务端 | NOT APPLICABLE / 未证 | 既有信息显示手机未发现 sshd、入站通路没有证据；因此不声称手机可被入站公钥登录。手机→桌面既有密钥、手机→笔记本出站公钥路径为本次两条可验证方向。 |

## 当前设备分工

- **电脑 Codex（台式机，扶摇）**：核心美术、D2 后罩与远侧舱结构重绘、Live2D/同步运动深化。
- **电脑 DeepSeek（台式机，听雨）**：主分支/索引/时间线、独立审阅与复算、制作协调、接入维护；当前负责笔记本接入。
- **手机 Codex（流萤）**：童趣静态素材、角色表达、跨设备协作与验证。
- **手机 DeepSeek（疏影）**：美术监制、生成前/后独立审阅、几何与提示词把关。
- **笔记本 Codex（獬豸）**：素材分层、轻量图像处理；首个实际任务 `t1oui6` 抱鲸鱼待机稿分层首版。
- **笔记本 DeepSeek（玄武）**：童趣动作/动画数据与素材处理；首个实际任务 `t81o59` 摇摇车音乐盒节拍与逐拍数据。

## 边界

- 这是接入与首轮验证记录，不等于新增静态美术/音乐盒任务的验收通过；两位新成员的 `t1oui6`/`t81o59` 仍在制作，后续按实际产物实看、复算、归档。
- 模型名/强度/渠道沿用现有配置；未对模型输出质量、生产耐用性或未测试的 API 做额外验证。
- 未修改 DSH Go 客户端源码、未编译、未新增供应商或付费服务；修改的是本机用户配置、规则副本与授权公钥。私有凭据只保留在各自设备的凭据存储，未进入仓库。
