# 状态映射：DSH Go 宠物状态 / 事件 → 小鲸童动画

> 以下是原版像素桌宠 v1.0.0 的实际状态与动画映射，不代表新版已经实现。新版以[角色设定与设计任务书](../CHARACTER.md)为准：先审阅小鲸童与专属摇摇车的完整静态方案，由用户确认后再制作。摇摇车互动动画是像素桌宠和 Live2D 新版的必交内容，应接入各自实际支持的入口，并保留既有工作状态与触摸交互；其他童趣动作可按需选择。这些设计不增加新的 DSH Go 系统状态，也不代表已接入声音播放。原版映射不变。

依据：DSH Go `v2.3.3` 官方 `docs/pets/README.md`（§5 状态与事件、§3.4 可选字段）与本机内置 `assets/pets/whale-girl/pack.json`、`deepy-whale/pack.json` 的字段惯例；实际绑定写入 `assets/pixel/xiaojingtong-pet/dist/xiaojingtong/pack.json`。

> 说明：本文件旧稿曾误用 DSH TUI 的内部状态名（waiting/responding/celebrate 等）。DSH TUI 是另一套项目，其内部皮肤接口不是 DSH Go 宠物导入格式；**下列 DSH Go 状态名为准**。

## 1. `states`：官方状态 → 主动画

| DSH Go 状态 | 触发时机（官方语义） | 动画名 | 帧数 / 单遍时长 | 小鲸童在做什么 |
|---|---|---|---|---|
| `idle` | 范围内没有在跑的轮 | `idle` | 12 / 1680ms | 眨眼、轻摇身体、呼吸起伏；徽章偶闪鲸光 |
| `thinking` | 等模型、推理、重试 | `thinking` | 12 / 2040ms | 歪头托下巴、眼睛向上看、思考气泡逐点点亮 `…` |
| `working` | 工具运行/回复流式输出；按全局运行中对话数分 1/2/3+ 档 | `typing`（tier min 1） | 10 / 1000ms | 认真敲笔记本电脑，屏幕代码逐帧打出、光标闪烁 |
| `juggling` | 子代理在跑；按子代理数分 1/2+ 档 | `music`（tier min 1） | 10 / 1200ms | 戴粉色耳机闭眼哼歌摇摆，音符与星星飘动 |
| `error` | 一轮失败（引擎重启不算） | `error` | 10 / 1500ms | 挠头、瞪大眼、波浪嘴、汗滴滑落、旋转黄色大问号 `?` |
| `attention` | 一轮完成且 1.5s 内无新轮（一次性） | `happy` | 10 / 1120ms | 开心举起双手欢呼跳起，星星彩纸爱心齐飞 |
| `notification` | 有待确认或待回答的事（持续到处理完） | `notification` | 8 / 960ms | 睁大眼挥手提醒，左上感叹号气泡闪烁 |
| `sweeping` | 上下文压缩 | `compacting` | 10 / 1400ms | 拿扫帚扫地，尘团与亮晶晶 |
| `carrying` | 预留：上传/导入文件；**当前不会被触发** | `carrying` | 8 / 1080ms | 抱一摞彩色书小步走（为完整覆盖而绘制） |
| `sleeping` | 空闲且 60s 没触摸 | `sleeping` | 8 / 1600ms | 闭眼打盹、轻晃，`z → Z → Z` 越飘越大 |
| `waking` | 睡着时被触摸或来事件（一次性） | `waking` | 10 / 1150ms，`loop:false` | 伸懒腰打哈欠、睁眼醒来，小星星亮起 |
| `roam`（游走配置项/别名，**不计入 11 态**） | App 内空闲随机游走 | `roam` | 8 / 816ms，`roam.faces:"front"` | 原地小步蹦跳蹦跶，脚边扬尘团；不镜像（避免胸章鲸鱼/刘海翻转） |

> 状态机口径：官方 `PetStateName` 只有 11 个——`idle, thinking, working, juggling, error, attention, notification, sweeping, carrying, sleeping, waking`。`roam` 是空闲游走别名/配置项，不参与系统状态机，只因官方内置 `deepy-whale` 与 `whale-girl` 的 `pack.json` 也在 `states` 中列了它，本包沿用同一写法；实际绑定由 `roam:{anim:"roam",faces:"front"}` 决定。

官方优先级（高覆盖低）：`error 8 > notification 7 > sweeping 6 > attention 5 > carrying = juggling 4 > working 3 > thinking 2 > idle = waking 1 > sleeping 0`。一次性态至少显示 `minDisplay`，到 `autoReturn` 回到当前持续态；`notification` 永远持续到处理完，不写进 `autoReturn`。本包不伪造任何状态切换；由 App 根据真实事件调度这些动画。

## 2. `tiers`：忙碌分级（由全局运行中对话数/子代理数选择）

| 状态 | 档位 `min` | 动画 | 画面 |
|---|---|---|---|
| `working` | 3（3+ 个运行中对话） | `building` | 认真搭彩色积木塔；每落一块冒出小星星，搭好后爱心亮起——把任务一块块搭起来 |
| `working` | 2（2 个对话） | `music` | 戴耳机听歌摇摆（也是 `juggling` 的 1 档） |
| `working` | 1（1 个对话） | `typing` | 敲笔记本电脑工作 |
| `juggling` | 2（2+ 个子代理） | `conducting` | 左手拿平板看三色 Agent 网络图，右手抬起指挥；头顶珊瑚/明黄/薄荷三个小机器人光点环绕听令 |
| `juggling` | 1（1 个子代理） | `music` | 戴耳机听歌 |

`tiers` 取值规则（官方）：`min ≤ 当前档位` 里选最大的那项。

## 3. `reactions`：互动反应（全为纯字符串，兼容旧版 App）

| 反应键 | 触发 | 动画名 | 帧数/时长 | 循环 | 画面 |
|---|---|---|---|---|---|
| `tapLeft` | 点身体左半边 | `poke-left` | 8 / 840ms | 否 | 瞪圆眼惊讶 → 左手抬起 → 脸红笑开、冒出爱心 |
| `tapRight` | 点身体右半边 | `poke-right` | 8 / 840ms | 否 | 惊讶 → 眨眼回应 → 脸红冒爱心 |
| `tickle` | 1.1 秒内连点 3 次 | `tickle` | 12 / 1104ms | 否 | 笑到眯眼/弯眼、张嘴哈哈、双手乱挥、扭动、泪花与 `Ha` 字 |
| `drag` | 拖动宠物 | `drag` | 8 / 800ms | 是（拖动中循环） | 被拎起：双手向两侧乱挥、双脚悬空交替蹬、瞪大眼、冒汗滴与速度线 |

## 4. `idlePool`：待机小剧场（常态待机时随机插入）

| 动画名 | 时长 `ms`（2 遍） | weight | 帧数 / 单遍 | 画面 |
|---|---|---|---|---|
| `idle-look` | 3080 ms | 1 | 14 / 1540ms | 眼睛与头左右、上下张望，偶尔小嘴变 `o` |
| `idle-spout` | 2940 ms | 1 | 14 / 1470ms | 笑着眨眼，胸前鲸鱼徽章向两侧喷出一串上升的水泡 |

`idlePool.everyMs`：`{mean:120000, min:45000, max:300000}`（沿用官方内置鲸娘/Deepy 的节奏值）。

## 5. `bonus`：非 idle 状态的彩蛋

| 状态 | 动画 | 概率 | 画面 |
|---|---|---|---|
| `attention` | `smile-hearts`（12 帧 / 1500ms，循环） | 0.2（20%） | 双手捧脸、闭眼笑，四周升起粉/珊瑚/明黄/蓝的小爱心与白色小星 |
| `attention` | `thumbs-up`（10 帧 / 1200ms，7 个唯一格，循环） | 同上（与上一个共同作为候选） | 一手叉腰、眨眼 `😉`、另一手竖大拇指，指尖冒金色星星 |

## 6. `timings`：一次性状态时长

```json
{
  "minDisplay": {"attention":2240,"error":1500,"sweeping":1400,"notification":2880,"carrying":2160,"working":1000,"thinking":1000},
  "autoReturn": {"attention":2240,"error":1500,"sweeping":300000,"carrying":2160},
  "wakeMs": 1150
}
```

- `attention` = 2 遍 `happy`（1120×2）；`error` = 1 遍；`sweeping` = 1 遍 `compacting`；`carrying` = 2 遍 `carrying`；`notification` = 3 遍（不写 autoReturn，官方规则持续到处理完）；`wakeMs` = 1 遍 `waking`（1150ms）。`working/thinking` 的 1000ms 与 `sweeping` 的 300000ms 上限取自官方默认值/内置鲸娘惯例。
- 其余：`sleep.afterMs=60000`；`roam {"anim":"roam","faces":"front"}`。

## 7. 回退

App 对未定义的普通状态会回落到 `states.idle` 的第一个动画（本包的 `idle`）。本包的 11 个官方状态全部显式覆盖，并在 `pack.json` 额外提供了 `roam`、`idlePool`、`bonus`、`reactions`。缺失的 `carrying` 触发属于 App 现状而非素材缺陷。
