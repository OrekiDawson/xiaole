# 小乐品牌迁移：DSH Go 宿主角色与素材包兼容性说明

> 2026-12-25 历史宿主兼容性研究；当时仅核对兼容机制，未修改宿主核心、美术或已发布资产。
> 仓库改名与旧链接实测记录见 [仓库迁移记录](../../source/制作验证/小乐品牌迁移记录.md)；DSH Go 通用导入、pet/companion 机制以下方引用的官方文档和 v2.3.3 源码为准。本文件补充品牌迁移时角色显示名、角色 ID、素材包标识与历史版本的处理边界。

## 结论

- **已发布包与已安装角色保持原样**：旧 `xiaojingtong` 像素 id、旧显示名、旧 Live2D `deepy-boy.*` 文件名、旧 zip 名、旧 Release 标题与旧 tag 全部保留，不覆盖已安装角色，不改写历史。
- **新品牌版本使用新显示名和新包身份**：像素新包建议使用 `id: xiaole`、`name: 小乐 Xiaole`、新 zip 文件名；Live2D 新包改 `character.json` 的 `name` 和 `source`、使用新 zip 文件名，**内部模型文件名先保持 `deepy-boy.*`**，避免无意义改路径。
- **宿主不需要改核心**：DSH Go v2.3.3 的像素包以 `pack.json` 的 `id` 建目录、以 `user-<id>` 保存；Live2D 本地角色身份是安装时生成的不透明随机键，不来自 `character.json.name`、`source` 或文件名。旧包、旧 URL 与旧身份均能保留。
- **重要限制**：已有用户安装的旧像素宠物不会自动变成新显示名；需要安装新品牌包。标准宠物选择器导入新包后会自动选中新宠物，旧 id 的宠物仍保留在列表，可手动切回。Live2D 本地包再次导入会产生新的本地身份，新包成为当前角色，旧角色留在 shelf，不会自动改名或覆盖。

## 一、仓库与历史链接（已实测）

- GitHub 仓库已由 `OrekiDawson/deepy-boy` 重命名为 **`OrekiDawson/xiaole`**，仓库描述已改为小乐品牌表述。默认分支当时为 `master`，后于 2026-12-25 由 GitHub 原生重命名为 **`main`** 并设为默认分支（见[默认分支迁移记录](../../source/制作验证/小乐品牌迁移记录.md)）。
- `gh repo view OrekiDawson/deepy-boy --json name,url` 返回 `xiaole`；旧 slug 的普通页面、API、release 路径和 Git 操作由 GitHub 重定向。手机侧独立复核：旧 slug `git ls-remote` 可读到 HEAD；旧 slug 下载 `v1.2.0-rc.1` 的附件仍得到 722,337 B、SHA-256 `973a4247…7c8c8`，与发布记录一致。
- 3 个 Release、所有 tag、附件、默认分支和远端分支保留；历史 Release 标题及旧包内名称未改。**旧 URL 只作为兼容入口保留，现行文档和新发布使用新仓库名。**
- GitHub 官方说明：重命名后，除 GitHub Pages 站点 URL 外，Issue、Wiki、Star、Follower 及 `git clone/fetch/push` 等旧地址会自动重定向；建议所有本地克隆更新 remote。当前仓库无 GitHub Pages、无 `.github/workflows` CI，仓库迁移没有需要改写的构建/发布配置。
- 注意：以后不要重新创建名为 `deepy-boy` 的仓库，否则旧 slug 重定向会失效；旧仓库名只作为历史路径保留。

## 二、像素桌宠（pet）标识

当前已发布 v1.0.0 的 `pack.json`：

- `id`: `xiaojingtong`
- `name`: `小鲸童 Deepy Boy`
- `source`: “DSH Go 房间 m381b 原创 · 像素桌宠素材（tvmrv6）”
- 附件：`xiaojingtong.zip`（v1.0.0，历史版本，保留）

宿主规则（DSH Go v2.3.3，`app/lib/pets/pet_library.dart`、`pet_prefs.dart`）：

1. 导入目录按 `user-<id>` 生成；`id` 合法时就是 `user-xiaojingtong`。**同 id 再次导入会替换该宠物目录**，不同 id 会成为独立宠物（`app/lib/pets/pet_library.dart` 的 `userPetIdFor`、`install`、`_load`）。
2. 当前选中的宠物 id 存在 `pet.pack` 设置中（`pet_prefs.dart`），不是由显示名推导。
3. `pack.json.name` 是显示名；改显示名不会改变目录/选中 id，但旧安装不会自动刷新，仍需重新导入。
4. 标准宠物选择器在导入成功后调用 `_pick(pack.id)`，会立刻把新宠物设为当前；`pet_signals.dart` 的 `import()` 本身不写 `pet.pack`，选中由选择器完成。旧 id 的宠物仍是列表中独立的可选项（`app/lib/ui/pets/pet_picker.dart`）。

**建议**：

- 旧包完全不动；旧已安装 `user-xiaojingtong` 继续显示旧名，这是历史版本的正常表现。
- 小乐新像素包使用新 id **`xiaole`**、显示名 **`小乐 Xiaole`**、新 zip 文件名（例如 `xiaole.zip` 或带版本的 `xiaole-pet-<version>.zip`）。导入后得到独立宠物 `user-xiaole`，与旧宠物并存；标准选择器会自动选中新宠物，旧 `user-xiaojingtong` 不被覆盖、仍可切回。
- 不建议为了“原地换名”而修改旧 `xiaojingtong` 的 id 或手工重命名已安装目录；这会破坏包 id 与安装目录的一致性。若产品将来坚持原地替换，只能保留同 id 并改 `name` 后重新导入，代价是旧包在当前设备上被替换；历史 zip 仍可保留。当前品牌迁移优先保护已安装旧角色，采用新 id 更稳妥。

## 三、Live2D 伙伴（companion）标识

当前 v1.1.0-rc.1 / v1.2.0-rc.1 的 `character/character.json`：

- `name`: `小鲸童 Deepy Boy`
- `source`: `https://github.com/OrekiDawson/deepy-boy`
- `model`: `deepy-boy.model3.json`
- 附件：`xiaojingtong-live2d-1.1.0-rc.1.zip`、`xiaojingtong-live2d-1.2.0-rc.1.zip`（历史版本，保留）

宿主规则（DSH Go v2.3.3，`app/lib/companion/companion_pack.dart`、`companion_roster.dart`）：

1. `character.json` 的 `name`、`author`、`license`、`source`、`lines` 是显示/来源元数据，不用于身份键（`CompanionCharacter.fromJson`）。
2. 本地安装角色的身份键由安装时生成的不透明 `local:…` 键记录在包内 `.companion-character.json`；不是 `name`、`source` 或模型文件名。工坊安装则使用工坊回执 id。
3. 本地导入每次分配新键；安装后新包成为当前角色，不同键的旧角色会被放到 shelf 保留，不覆盖。旧模型文件与旧角色目录不会被新包改名。因此**用本地文件重新导入同一角色，也不会原位替换旧角色**，而是新增当前角色并把旧版本留在 shelf；这是本地导入与工坊同键替换的差别。
4. 仓库运行库、模型格式、参数/表情/动作映射仍按既有机读规则检查；改显示名不触及这些规则。

**建议**：

- 新 Live2D 小乐包在 `character.json` 中改 `name` 为 **`小乐 Xiaole`**、`source` 为 **`https://github.com/OrekiDawson/xiaole`**（如果发布在工坊，同时使用新的工坊条目 id；旧工坊 id 保持不变）。
- 新包使用新的 zip 文件名，例如 `xiaole-live2d-<version>.zip`；旧 `xiaojingtong-live2d-*.zip` 与旧 tag 保留，旧下载链接继续由 GitHub 重定向。
- 内部模型文件名 `deepy-boy.model3.json`、`deepy-boy.moc3`、纹理目录与表情/动作文件暂不改名。它们只是 `FileReferences` 的内部路径，不是品牌显示名或宿主身份；将来重建模型时再统一决定是否更换，并同步更新引用即可。
- 不手工改已安装包的 `.companion-character.json` 身份键；旧角色仍在伙伴列表中可切换。新包本地导入后成为当前角色，旧角色不会被改名或删除。
- `author`/`license` 的字段更新属于发布元数据决定（不触发宿主兼容问题）；若按品牌规则不再显示内部成员署名，可在新包制作时改为中性项目署名并保留必要许可信息，旧包元数据不改。

## 四、其他技术标识与构建资产

- 角色基准 `HEAD-ARK55-01`、资产 ID（如 `CH-PROP-ARK-55-01`、`BASE-*`）是历史与美术追溯标识，**不随品牌改名**；新素材使用新 ID/新文件名时保留旧 ID 记录。
- 历史包生成脚本、检查脚本、`source/live2d` 生成器保留旧路径/旧名，以复现已冻结的 v1.x 历史包；不要通过改旧脚本把历史包重命名为小乐。新版素材应另用新的包标识、版本目录和 zip 文件名。
- 本地工作目录 `deepy-boy-companion` 等路径不是用户可见品牌，也不进入宿主 id；为避免断工作树，可继续保留。
- 现行文档、README 和看板的品牌名更新由各自负责人统一处理；本文件不修改它们。历史发布标题仍为旧名，应作为历史记录保留，新发布使用 `小乐 Xiaole`。
- DSH Go 上游代码没有本项目的旧品牌/旧仓库硬编码，本次不需要也不应该修改 DSH Go 核心。仓库没有需要改名的 CI/Pages 配置。

## 五、建议的命名矩阵

| 层级 | 历史/已发布 | 新版建议 | 兼容处理 |
| --- | --- | --- | --- |
| GitHub 仓库 | `OrekiDawson/deepy-boy`（旧路径） | `OrekiDawson/xiaole` | 已重命名；旧 slug 重定向；不重建旧名仓库 |
| 默认分支 | `master`（旧） | `main`（2026-12-25 原生重命名为当前默认） | 不改写历史；旧 tags 照常保留 |
| 像素 `pack.json.id` | `xiaojingtong` | `xiaole` | 新 id 为独立宠物；旧 id 不动 |
| 像素显示名 | `小鲸童 Deepy Boy` | `小乐 Xiaole` | 旧安装不自动刷新；导入新包后自动选中，旧宠物保留 |
| 像素 zip | `xiaojingtong.zip` | `xiaole.zip` 或带版本新名 | 旧附件原样保留 |
| Live2D `character.json.name` | `小鲸童 Deepy Boy` | `小乐 Xiaole` | 仅显示元数据，身份不受影响 |
| Live2D `character.json.source` | 旧仓库 URL | 新仓库 URL | 旧 URL 由 GitHub 重定向 |
| Live2D zip | `xiaojingtong-live2d-*.zip` | `xiaole-live2d-*.zip` | 旧附件、旧 tag 保留 |
| Live2D 内部模型文件 | `deepy-boy.model3.json` / `.moc3` 等 | 暂保持旧名 | 只改 `name/source` 不影响加载；重建模型时再议 |
| 本地角色身份键 | `local:…`（安装时生成） | 不迁移、不重命名 | 旧角色留在 shelf，新角色另装 |
| 工坊条目 id（如启用） | 旧条目 id | 新品牌新条目 id | 旧条目保留；不要用旧 id 伪装新品牌 |
| 角色基准/资产 ID | `HEAD-ARK55-01` 等 | 保持 | 仅美术追溯使用，不随品牌改 |

建议顺序：先冻结旧 Release、旧 tag、旧 id 与旧包文件（已完成）；所有工作克隆改为新 remote；再用 `new id/name` 生成像素与 Live2D 新包（内部模型文件先不改名）；随后在受控设备上实装验证旧角色仍在、新角色可选、旧下载入口可用；最后在后续模型重建时再决定是否改内部文件名。新标志、胸章换代和正式批量动画不阻塞这条技术迁移顺序。

## 六、验收状态与剩余验证

- **PASS（已实测）**：旧仓库 slug 的 `gh` 页面查询、旧 slug 的 Git 读取、旧 slug Release 附件下载与 SHA-256 复核；当前包元数据与宿主 v2.3.3 源码规则核对。
- **PASS（包级）**：从旧 slug 下载并读取旧发行包。v1.0.0 `xiaojingtong.zip` 85,105 B，`pack.json` 仍为 `id: xiaojingtong`、`name: 小鲸童 Deepy Boy`；v1.2.0-rc.1 的 `character.json` 仍为旧 `name` / 旧 `source`；两份发行 ZIP 内都没有 `.companion-character.json`（本地身份只在安装时生成），符合源码规则。
- **运行态已核对的范围**：当前主机可见的伙伴状态（`/root/.dsh/companion/state.json`）为 `companionId: whale-girl`，没有旧 `xiaojingtong` 自定义伙伴的安装记录。DSH Go 的 Android 应用私有宠物/伙伴目录不在当前 Linux 文件系统内，无法在手机旁直接检查已装自定义宠物；本轮没有执行安装、卸载、切换或舞台运行测试。
- **NOT RUN（待真实新包）**：新 `xiaole` 像素包在 DSH Go 的新安装/自动选中/状态显示；新 Live2D 小乐包的安装、shelf 切换与舞台运行；工坊条目替换行为。旧已装自定义角色的真机运行态也 NOT RUN（本机可见状态只有默认 `whale-girl`，无可核对的旧自定义安装）。
- **边界**：本文件是源码级研究与迁移建议，不是 DSH Go 正式客户端验收；没有修改任何已安装角色、旧素材包、文档或仓库配置。新品牌包生成后，建议在手机/台式机 DSH Go 上以受控环境做一次“旧角色仍在、新角色可选择、旧 zip 仍可下载”的实测并记录。

## 参考

- [DSH Go v2.3.3 像素宠物库源码](https://github.com/ccch1mneyyy/dsh-go/blob/v2.3.3/app/lib/pets/pet_library.dart)、[宠物设置](https://github.com/ccch1mneyyy/dsh-go/blob/v2.3.3/app/lib/pets/pet_prefs.dart)、[导入信号](https://github.com/ccch1mneyyy/dsh-go/blob/v2.3.3/app/lib/pets/pet_signals.dart)、[宠物选择器](https://github.com/ccch1mneyyy/dsh-go/blob/v2.3.3/app/lib/ui/pets/pet_picker.dart)
- [DSH Go v2.3.3 伙伴包源码](https://github.com/ccch1mneyyy/dsh-go/blob/v2.3.3/app/lib/companion/companion_pack.dart)、[伙伴名册](https://github.com/ccch1mneyyy/dsh-go/blob/v2.3.3/app/lib/companion/companion_roster.dart)
- [DSH Go 桌宠规则](https://github.com/ccch1mneyyy/dsh-go/blob/v2.3.3/docs/pets/README.md)、[Live2D 规则](https://github.com/ccch1mneyyy/dsh-go/blob/v2.3.3/docs/live2d/README.md)
- [GitHub 官方：重命名仓库](https://docs.github.com/en/repositories/creating-and-managing-repositories/renaming-a-repository)
- 项目内：[dsh-2 仓库迁移记录](../../source/制作验证/小乐品牌迁移记录.md)

## 现行适用范围

上述源码规则及 PASS/NOT RUN 均对应当时的 v2.3.3 与实际测试范围。旧包内署名、名称、技术 ID 和发行附件原样保留；新文档使用小乐品牌。新版 Live2D 暂缓，历史迁移建议不自动成为安装、发布或宿主修改任务。现行协作及制作以任务书和制作规范为准，不要求重新验证旧重定向或重复安装。
