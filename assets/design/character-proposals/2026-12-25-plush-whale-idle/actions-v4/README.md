# 小鲸童抱鲸鱼 · 统一动作库

这个目录把抱鲸鱼动作的三个来源包合在一起：`actions-v2` 的基础六条、`actions-v3` 的四条安静陪伴，以及 `performance-v1` 的抚摸补底表演。统一库面向下一轮 Live2D 绑定和动作接入：**10 条动作**共用一套父级、锚点、眼层与补底接口，抚摸改用带手下补底的版本，挥手暂时只保留参数轨道。

它对应任务 `tzluht`「抱鲸动作库统一合流与索引」。**本库不是新的动画美术，不重绘角色；每个动作的完整预演仍在来源包。** 本库只合并动作数据、标注来源与渲染方式，再制作一条速览 GIF 和一张九宫格索引图。

## 交付

- [action-plan.json](action-plan.json)：十条动作的统一计划，含父级、区域、参数、眼层接口、抚摸补底、来源包与提交、每条动作的 `preview_file`、`preview_package`、`render_mode`。
- [library-showreel.gif](review/library-showreel.gif)：12 秒动作库速览。开头 1.2 秒是标题卡，之后按库顺序各取 9 条动作关键段落的 1.2 秒；GIF 会合并相同帧。
- [library-index.png](review/library-index.png)：九宫格索引图（984×1622），每格一条可预演动作、标题与来源包。
- [build_library.py](build_library.py) 与 [verify_library.py](verify_library.py)：合并/索引生成与独立验证脚本。
- [verification.json](review/verification.json) 与 `SHA256SUMS`：验证后生成。

## 十条动作

| 顺序 | 动作 | 来源包 | 渲染方式 | 预演 |
| --- | --- | --- | --- | --- |
| 1 | 安静呼吸 `idle_breath` | actions-v2 | mesh | [GIF](../actions-v2/review/idle-breath.gif) |
| 2 | 抚摸玩偶 `pet_whale` | performance-v1 | underlay | [GIF](../performance-v1/review/pet-whale.gif) |
| 3 | 低头微笑 `head_smile` | actions-v2 | mesh | [GIF](../actions-v2/review/head-smile.gif) |
| 4 | 轻轻抱紧 `hug_tight` | actions-v2 | mesh | [GIF](../actions-v2/review/hug-tight.gif) |
| 5 | 困倦打盹 `sleepy` | actions-v2 | mesh | [GIF](../actions-v2/review/sleepy.gif) |
| 6 | 抬头看你 `look_up` | actions-v3 | mesh | [GIF](../actions-v3/review/look-up.gif) |
| 7 | 好奇歪头 `curious_tilt` | actions-v3 | mesh | [GIF](../actions-v3/review/curious-tilt.gif) |
| 8 | 贴贴鲸鱼 `nuzzle_whale` | actions-v3 | mesh | [GIF](../actions-v3/review/nuzzle-whale.gif) |
| 9 | 轻轻摇摆 `gentle_sway` | actions-v3 | mesh | [GIF](../actions-v3/review/gentle-sway.gif) |
| 10 | 挥手 `wave` | actions-v2 | mesh（无预演） | 仅参数轨道；需要更大的遮挡补绘与右袖分节 |

动作数据与来源逐条比对，只有 `preview_file`、`preview_package`、`render_mode`、`source_package` 和挥手缺口说明做了统一标注；动作时长、关键姿势、轨道和循环设置没有改动。抚摸取 `performance-v1` 的版本，因此在 `pet_whale` 上使用 `petting-underlay-v1` 的补底与动作右手；其 `preview_file` 指向带补底的预演。

## 来源、依赖与合流

来源包与提交：

- `actions-v2`：分支 `art/laptop-plush-whale-actions-v2`，提交 `76c1c8586ffab9667abc173bbef0bb86fc9a7023`，6 条动作。
- `actions-v3`：分支 `art/laptop-plush-whale-actions-v3`，提交 `b8cc3ab69648670602971f51d5ba45842bfd652a`，4 条安静陪伴动作。
- `performance-v1`：分支 `art/laptop-plush-whale-performance`，提交 `a702bddfc3b01b4a54f0c65d99b259399cdd987e`，抚摸补底表演。

依赖分层与补层：

- `art/laptop-plush-whale-layers-v1` @ `5f9a0c4711bf71e6cb98d3bcf13d07620c4d07ca`：19 张全幅 RGBA 初切层。
- `art/laptop-plush-whale-blink` @ `dc9f4a34aa57e396c0772d5e6a57c51b09004481`：半闭、闭眼及眼下底色层。
- `art/laptop-plush-whale-petting-underlay` @ `355f8f6bf99ef34fadcb489455b03e507ca4784a`：小幅抚摸遮挡补底与动作右手。

本分支已经把这六条分支合到同一基线（另外合并了当前 master 作为基线），旧目录全部保留，不覆盖任何来源包。统一库的动作顺序、来源路径和依赖提交在 [action-plan.json](action-plan.json) 中可查；来源包各自的 `SHA256SUMS` 也在验证时逐个核对。

## 速览与索引

- 速览 GIF 是**索引片段**：每个动作只取关键段落 1.2 秒，并非完整动作播放；完整时长、完整循环和来源标签以各来源包 GIF 为准。
- 索引图每格显示一条可预演动作的代表帧，并写出来源包；挥手暂不占格，缺口在页脚注明。
- 手势、衣袖和眼层的补底与眨眼都会随来源预演进入索引；本库没有再生成或修改任何角色画面。

## 验证与复现

在本目录运行：

```bash
python3 build_library.py
python3 verify_library.py
```

验证器核对：

1. 三个来源动作包的 `action-plan.json` 哈希与全部 `SHA256SUMS` 条目；
2. 来源分支、提交、动作集合与统一库记录；
3. 原画、`layers-v1` 清单与 19 个层文件、`blink-v1` 眼层、`petting-underlay-v1` 补底与动作右手；
4. 十条动作与来源包核心字段的逐条一致性，九条预演的路径与哈希，抚摸的补底归属，挥手的无预演状态；
5. 统一库速览的尺寸、循环、时长与取样记录，索引图尺寸；
6. 库 `review` 目录没有复制单条动作 GIF，README 与 Live2D 未接入记录。

独立运行验证器，16 项检查全部通过；逐项结果见 [verification.json](review/verification.json)。**本库不是 Live2D 绑定、moc3、客户端成品或最终审美验收**；未接入 Live2D，也没有在 DSH Go 客户端或伙伴小屋中运行。美工与分层沿用已锁定的绘本水粉原画，不因本库整理改变画风。

## 下一步接入依赖

- 统一库已把下一轮动作接入所需的动作数据、父级、参数、眼层接口、补底映射、来源包和提交集中在一个分支；后续模型绑定可直接读取 [action-plan.json](action-plan.json)。
- 正式 Live2D 仍需把动作轨道、`blink-v1` 眼层和 `petting-underlay-v1` 补底映射进模型绑定工程，并在客户端验收；本库没有完成这一步。
- 挥手还需要更大范围的遮挡补绘与右袖前臂/手腕分节，才能从参数轨道变成可预演、可绑定的整段动作；在此之前它继续留在库末，`preview=false`。
