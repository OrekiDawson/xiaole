# 小乐（Xiaole）品牌迁移：仓库与技术兼容性记录（2026-12-25，含默认分支迁移 main）

> 任务 `t1nml2`，负责人听雨（dsh-2）。本记录只覆盖仓库更名与技术兼容，不替代角色规范、README 主笔或美术设计；历史版本、发布标题、旧包内名称均按原样保留。

## 一、已完成

- **GitHub 仓库更名**：`OrekiDawson/deepy-boy` → **`OrekiDawson/xiaole`**（私有仓库；更名时默认分支为 `master`，当日后续已原生重命名为 `main`，见第四节）。仓库描述改为：“小乐（Xiaole）——原创儿童绘本角色：童年、快乐、好奇心与陪伴。记录角色设定、绘本水粉美术与可复用动画资产。”
- **主分支与本地 remote**：更名时 `master` 为 `2371876b45d652344307d16226718f53e2c740a9`；当前主仓库 `origin` 为 `https://github.com/OrekiDawson/xiaole.git`。当时 `git fetch origin master`、`git push --dry-run origin master` 均通过；同仓链接的本地 worktree 共用此 remote 配置。本地工作目录名 `deepy-boy-companion` 未改，避免断开各工作树路径。
- **旧路径与下载入口**：
  - `gh api repos/OrekiDawson/deepy-boy --jq .full_name` 返回 `OrekiDawson/xiaole`；仓库级旧 slug 正常重定向。
  - 用旧 slug 执行 `gh release download v1.2.0-rc.1 -R OrekiDawson/deepy-boy -p xiaojingtong-live2d-1.2.0-rc.1.zip` 成功；下载得到 **722,337 B**，SHA-256 **973a4247223a6b6abd9fe97da08e2615de6f0bc6aed6f6392c839f9f0417c8c8**，与发布记录一致。
- **保留的历史与发行**：三个 Release（`v1.0.0`、`v1.1.0-rc.1`、`v1.2.0-rc.1`）及其标题、附件、digest、tag 对象均保留；默认分支与全部远端分支保留。远端 tag 仍为 `v1.0.0` → `ba5f73848fb24445319addb62a312a5ef31a5bcb`、`v1.1.0-rc.1` → `54c123505d4f13b0822a2012ba660c1e3a5d93ea`（其指向对象 `b3255b9572a27fe5135232d5b9032d75aa24985a`）、`v1.2.0-rc.1` → `5eea3b060313bf09ddce4968de709bde00d7fe71`（其指向提交 `fe053f3d8fb8ba560c3d932b670fd73176d28e07`）。未改写 Git 历史、标签、旧 Release 名或附件。

## 二、宿主兼容性（源码级，DSH Go v2.3.3 `da15c4d81b3c56b58c070838898fcb7a3df33d73`）

- DSH Go 上游 `app/`、`packages/`、`docs/` 内没有本项目的旧品牌名或旧仓库名命中；本次不需要修改 DSH Go 核心。
- **像素桌宠（`pack.json`）**：当前已发布 v1.0.0 的 `id` 为 `xiaojingtong`、`name` 为 `小鲸童 Deepy Boy`。宿主 `app/lib/pets/pet_library.dart` 以 `id` 建目录：同 `id` 的导入会替换现有宠物，不同 `id` 会成为独立宠物。因此旧包与旧 `id` 保持原字节；未来小乐新像素包应使用新的 `id`/`name` 作为独立新包，不覆盖已安装旧版。旧安装仍显示旧显示名，属于历史包的正常表现。
- **Live2D 伙伴包（`character/character.json`）**：已发布的 `v1.1.0-rc.1` 与 `v1.2.0-rc.1` 的 `name` / `source` 为旧名 / `https://github.com/OrekiDawson/deepy-boy`。宿主 `app/lib/companion/companion_pack.dart` 的 `CompanionCharacter.fromJson` 只把 `name`、`author`、`license`、`source`、`lines` 当显示元数据；角色身份键来自本地随机 `local:…`（`.companion-character.json`）或工坊回执，而不是 `name`、`source` 或文件名。不同角色装在 shelf 保留。因此新小乐 Live2D 包可换新的显示名与来源 URL，旧已安装角色与旧包不会被改坏或覆盖；旧 URL 的 GitHub 重定向亦兼容旧包内 `source`。
- 旧包中的 `deepy-boy.model3.json`、`deepy-boy.moc3`、`xiaojingtong` 目录和旧包文件名均是已发布内容的组成部分，**不改名**。`tools/pixel/build_pet.py`、`tests/live2d/pack_check.py`、`tests/live2d/motion_pack_check.cjs`、`source/live2d` 生成器等保留旧名，用于复现已冻结的 v1.x 历史包，不能通过改这些脚本生成“换名为小乐”的旧包。仓库当前没有 GitHub Actions、CI 或通用发布流水线；没有其他“构建配置”需要改名。
- 新版 Live2D / 像素包尚无最终品牌版素材，因此没有在本卡创建或发布任何 xiaole 包；新版生成时应另用新包标识/版本目录/文件名并保留旧包，不覆盖 `dist` 历史附件。

## 三、边界与未确认项

- `docs/` 现行规范与 `AGENTS.md` 的品牌迁移已由 `dsh-hpri0` 的分支 `docs/xiaole-brand`（`9096222`）完成，并于 2026-12-25 经 `--no-ff` 合入 master（合并提交 `4d29daf`；自动合并无冲突，根 README 未被该分支改动）。该分支更新了现行角色名、仓库 URL、ART-STYLE 独立视觉标志规则与 PLAYGROUND 小乐儿童乐园主题扩展；历史发布/验收/归档及时间线旧记录保留原名，AGENTS 仍为 52 行、未扩充。根 `README.md` 的品牌重组由 GPT 主笔 codex（`tiij0o`）继续，尚未合入；本卡不并行修改根 README 或文档正文。
- 旧显示名、旧角色 ID、旧文件名和旧 URL 的保留是**兼容策略**，不是继续使用旧品牌作现行名称；新版素材包、新安装名称及技术标识按 [宿主兼容性说明](../../research/xiaole-brand-host-compat.md) 的分阶段建议执行：像素新包用 `id: xiaole`、`name: 小乐 Xiaole`（旧 `user-xiaojingtong` 与旧包不动；标准选择器导入后会自动选中新宠物，旧宠物保留可切回），Live2D 新包改 `character.json` 的 `name`/`source` 为新仓库（本地导入后新包成为当前角色，旧角色留在 shelf），内部 `deepy-boy.*` 文件名先保留；待新版素材完成后再切换。
- 本卡做源码级核对；`dsh` 的 `thyn73` 研究 [xiaole-brand-host-compat.md](../../research/xiaole-brand-host-compat.md)（原研究提交 `fa49564`，后以 `cabe85b` 补充包级与运行态核对）已合入，双方结论一致；本次默认分支迁移只更新了该研究里“默认分支”的现况引用。仍未有真实新 xiaole 包，因此新包安装及新旧角色切换为 NOT RUN；当前主机可见伙伴状态为默认 `whale-girl`，未发现旧自定义伙伴安装记录。未改 DSH Go 核心，未启动独立应用，未重新设计角色或替换任何鲸鱼胸章。

## 四、默认分支迁移 master → main（2026-12-25 后续，用户明确）

- **GitHub 原生重命名**：用 REST `POST repos/OrekiDawson/xiaole/branches/master/rename` 将分支 `master` 改名为 `main`，再用 `PATCH repos/OrekiDawson/xiaole` 设 `default_branch=main`。原 `master` tip `68e4562046879fd75f75f4a4988773b06117b87a` 原样成为 `main` tip；`git ls-remote --heads origin master` 为空，`origin/main` 为 `68e4562…`；未强制推送、未改写历史，只做原生改名。
- **保留项**：3 个 Release 及标题、附件、digest 未改；全部 5 个 tag ref 行（3 个 tag 对象，其中 `v1.1.0-rc.1`、`v1.2.0-rc.1` 为 annotated）未改；旧仓库 slug 与旧下载入口仍由 GitHub 重定向。无 open PRs（无目标分支需改）；GitHub Actions 为 0、无 Pages/CI；私仓当前不支持 branch protection/rulesets API（HTTP 403），分支对象显示 `protected=false`，没有可迁移的保护规则。未发现构建、发布或 README/AGENTS 中的现行 master 配置，无需改。
- **本地同步**：`git fetch origin --prune` 后原 `origin/master` 被删除，`origin/main` 与 `origin/HEAD → main` 建立。原本地 `master` 重命名为 `main` 并设 upstream `origin/main`；原跟踪 `origin/master` 的本地分支 `art/phone-xiaojingtong-curious` 改跟踪 `origin/main`；全部 linked worktrees 共享 refs 与 remote 配置。迁移时主工作树由其他成员在 `art/desktop-kiddie-ride-live-sync` 上使用，未切分支、未覆盖其未跟踪的 `tmp-tm8-*.jpg`；使用临时 worktree 更新 docs/记录并推送 `main`。
- **文档与配置同步**：`docs/COLLABORATION-TRANSFER.md` 的现行默认分支改为 `main`；`research/xiaole-brand-host-compat.md` 默认分支现况与命名矩阵更新为 `main`；`docs/PROJECT-TIMELINE.md` 新增本次迁移条目。历史时间线、归档、验证记录、旧 Release 名和旧事件中的 `master` 保留为历史事实，不做机械替换。
- **其他设备需执行**：`git fetch origin --prune`；本地 `master` → `main`（`git branch -m master main`、`git branch --set-upstream-to=origin/main main`）；其他跟踪 `origin/master` 的分支改跟踪 `origin/main`；`git remote set-head origin -a`。蜂巢后续任务与分支以 `main` 为基准，不再从 `master` 开分支。
