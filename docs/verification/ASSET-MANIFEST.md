# 素材清单、哈希与验收规则

> 版本 `v1.0.0`（2026-12-24）。所有路径相对仓库根目录。哈希为 SHA-256 小写十六进制。

## 1. 实际可安装项：像素桌宠成品

| 文件 | 大小（字节） | SHA-256 | 说明 |
|---|---:|---|---|
| `assets/pixel/xiaojingtong-pet/dist/xiaojingtong.zip` | 85,105 | `eb470b463792585f70aba68310cb22450fe0c472cdc4de85399208ecabf3a591` | ★ Release 附件 / 直接导入 DSH Go「设置→宠物→导入」 |
| `assets/pixel/xiaojingtong-pet/dist/xiaojingtong/pack.json` | 22,662 | `b39f9a8e68392271ca0d3fa710b1929861e59ff1a43a636c98f7d27d554fda8d` | 宠物清单（schema 1） |
| `assets/pixel/xiaojingtong-pet/dist/xiaojingtong/*.png` | 22 张，合计 99260 字节 | 见子目录 `dist/SHA256SUMS.txt` | 索引色 + tRNS 无损图集；无文本/ICC 块；非 APNG |
| `assets/pixel/xiaojingtong-pet/dist/build_report.json` | 14,704 | 见 `SHA256SUMS.txt` | 锚点、命中框、各动画帧数与 catch 占比、角色/用途映射 |
| `assets/pixel/xiaojingtong-pet/dist/official_check.txt` | — | 见 `SHA256SUMS.txt` | 官方 `pet_pack_check.py` 实跑输出（PASS） |
| `assets/pixel/xiaojingtong-pet/dist/verify_report.txt` | — | 见 `SHA256SUMS.txt` | ZIP 回放逐像素校验输出 |
| `assets/pixel/xiaojingtong-pet/dist/SHA256SUMS.txt` | — | — | 上述素材、预览、源脚本、README、LICENSE 的完整哈希清单 |

ZIP 内部结构：根目录 23 个普通条目，无目录、无加密、无多余文件——`pack.json` + `idle.png, thinking.png, typing.png, building.png, music.png, conducting.png, error.png, happy.png, smile-hearts.png, thumbs-up.png, notification.png, compacting.png, carrying.png, sleeping.png, waking.png, roam.png, idle-look.png, idle-spout.png, poke-left.png, poke-right.png, tickle.png, drag.png`。包内 ID `xiaojingtong`，名称「小鲸童 Deepy Boy」。

### pack.json 关键值核对

| 字段 | 值 |
|---|---|
| `schema` | `1` |
| `id` / `name` | `xiaojingtong` / `小鲸童 Deepy Boy` |
| `author` / `license` / `source` | `听雨（dsh-2）` / `CC-BY-4.0` / `DSH Go 房间 m381b 原创 · 像素桌宠素材（tvmrv6）` |
| `scale` / `pixelArt` | `3` / `false`（尺寸规则见像素 README §3；有意，非漏填） |
| `canvas` | `{"w":80,"h":90}` |
| `anchor` / `contentBox` | `{"x":40.5,"baseline":80}` / `{"x":19,"y":8,"w":42,"h":72}` |
| `animations` | 22 段 / 226 显示帧 / 214 唯一格 / 总时长 27,960 ms |
| `states` | 官方 11 个 `PetStateName` 状态键：`idle, thinking, working, juggling, error, attention, notification, sweeping, carrying, sleeping, waking`；另含游走别名 `roam`（跟官方内置包同写法，不计入 11 态，实际由 `roam` 配置项绑定） |
| `tiers` | `working`: building(min3) → music(min2) → typing(min1)；`juggling`: conducting(min2) → music(min1) |
| `reactions` | 纯字符串：`tapLeft→poke-left, tapRight→poke-right, tickle→tickle, drag→drag` |
| `idlePool` | `idle-look` 3080ms weight1；`idle-spout` 2940ms weight1；`everyMs {120000,45000,300000}` |
| `bonus` | `attention`: [`smile-hearts`, `thumbs-up`]，`chance: 0.2` |
| `roam` / `sleep` | `{"anim":"roam","faces":"front"}` / `{"afterMs":60000}` |
| `timings` | `minDisplay`: attention 2240、error 1500、sweeping 1400、notification 2880、carrying 2160、working 1000、thinking 1000；`autoReturn`: attention 2240、error 1500、sweeping 300000、carrying 2160；`wakeMs` 1150 |
| `hitBoxes` | `default {20,8,40,72}`、`wide {13,7,55,73}`、`sleeping {21,10,46,71}`；wideAnims 6 个；byAnim 7 个；全部动画 catch ≥ 0.981 |

完整逐帧结构（`frames[].i/ms`、每格 `box/frameW/frameH/cols`）以 `dist/xiaojingtong/pack.json` 与 `build_report.json` 为准；状态语义见 `STATE-MAP.md`，设计说明与逐帧动画清单见 `assets/pixel/xiaojingtong-pet/README.md`。

## 2. 原创设计源稿（不可导入）

位置 `archive/full-state-vectors/`，由蜂巢 codex 成员从零绘制的 7 张 SVG（360×480 透明底，含 SMIL 分镜）与说明。**不是 Live2D 成品，不能导入伙伴小屋**；早期设定稿未完整绘制短裤/白袜/胸前鲸鱼圆章，最终定稿以像素包为准。

| 文件 | 大小 | SHA-256 |
|---|---:|---|
| `idle.svg` | 2625 | `73c2fba0a25d7be6a4c4e7a6a76ca69300a4754a1ea3d302c1bc628162f2b012` |
| `thinking.svg` | 1996 | `05f672db9ea6514e49e9567ea2985c6569cbd8f369dc59108fd5387e39663213` |
| `working.svg` | 1943 | `3ea72b749f474af32658c6fc7d1fdd867e8155c59aa90114e1696fa70c555d2b` |
| `celebrate.svg` | 1910 | `55a3c59a13fdc06eed6a0524d35ed75bbd0c9d8d34f8cc1d2e1a95abe444c316` |
| `confused.svg` | 1877 | `7b01fba41a94b2cb82ae72167da5e62fd6692183b44d8024da90e765f2031f73` |
| `relax.svg` | 2044 | `ccbaebd286d97c56d5739971b49b65599cbc0cf2f4b9a623a4ee86bbc3776416` |
| `coordinate.svg` | 2343 | `e45997d6ace4adf320d0e600932b8585ba03cd2473b30a999e2277a35a2414fe` |
| `ASSET-NOTES.md` | 1504 | `1f1054cac949e60425a193449f022d7bdb64fda649c418fa583b67a4c782bfa0` |

来源：codex 在设备 `m9k8v` 通过房间传输的 `deepy-boy-design-source-20261224.tgz`（3978 字节，gzip/tar，含上述 8 文件）；因房间展示对长消息截断，听雨从 Oreki-Desktop 本机 hive 房间日志中读取三段完整 `SOURCE_B64_1/2/3` 拼接解码还原，`tar` 解包共 30,720 字节，内容为 codex 原始设计的无损还原。还原出的 tgz 整包 SHA-256 = `83739dc4475a45cbef983ffbe8ce9222f9c3e6290229757a1a4b57cbdeff1975`，与 dsh（疏影）在 m9k8v 对原件的实测哈希**完全一致**。许可 CC0-1.0（原文声明）。SVG 仅作后续具备 Cubism 条件时的建模参考；不伪造 `.moc3`。

## 3. 预览、源代码与验收材料

- `assets/pixel/xiaojingtong-pet/preview/xiaojingtong_overview.png`：22 段动画各选一帧的中文总览海报（1092×992）。
- `assets/pixel/xiaojingtong-pet/preview/xiaojingtong_demo.gif`：160×180、约 18 秒的循环演示动图。
- `assets/pixel/xiaojingtong-pet/preview/anim_<name>.png`：22 段逐帧接触表（3× 放大）。
- `tools/pixel/`：原创绘制引擎与构建/预览脚本（`petart.py`, `props.py`, `anims.py`, `build_pet.py`, `poster.py` 等）；`verify_pack.py` 与 `static_check.py` 等校验脚本在 `tests/pixel/`，复现步骤见子 README §7。
- `assets/pixel/xiaojingtong-pet/dist/static_check.txt` 与 `tests/pixel/static_check.py`：按官方 v2.3.3 硬限制的补充静态核对（zip 安全属性、UTF-8 无 BOM/无重复键/深度 5、NFC+casefold 不重名、整数几何、官方状态名及全部引用、无 APNG、体积上限）。
- `docs/reference/dsh-go-pet/`：官方 DSH Go `app/lib/ui/pets/pet_sprite.dart`、`app/lib/pets/pet_library.dart`、`pet_prefs.dart` 源码摘录（从 GitHub `ccch1mneyyy/dsh-go@v2.3.3` 获取，用于核对尺寸/缩放规则与存储位置；不进入 ZIP）。
- 文档：根 `README.md`、`RELEASE-v1.0.0.md`（v1.0.0 发行说明正文）、`LIVE2D-STATUS.md`（Live2D 主交付状态）、`LIVE2D-ACCEPTANCE.md`（Live2D 验收口径）、`CHARACTER.md`、`STATE-MAP.md`、`VERIFICATION.md`、`CHECKLIST.md`、`docs/reference/COMPATIBILITY.json`。

## 4. 验收规则与当前结果

| 检查项 | 规则/工具 | 当前结果 |
|---|---|---|
| 官方格式门禁 | `pet_pack_check.py <解包目录> --compat-reactions`（官方内置脚本） | ✅ PASS（见 `VERIFICATION.md`） |
| 补充静态核对 | `tests/pixel/static_check.py`：zip 安全属性/JSON/整数几何/引用/官方硬限制 | ✅ PASS（23 条目、无目录/加密/符号链接/穿越；`pack.json` 22662 字节 depth 5；22 图集合计 99260 字节） |
| ZIP 回放一致性 | `tests/pixel/verify_pack.py`：只读 ZIP → 切格贴回画布 → 与引擎原始 3× 帧比较 | ✅ 22 段 226 帧逐像素一致 |
| 结构/引用 | schema 1、所有状态/分级/反应/idlePool/bonus/roam 引用存在、PNG 可解码、透明度与尺寸符合 | ✅ 官方脚本通过 |
| 视觉抽检 | 逐帧预览 + 定稿色板/服装/徽章/比例一致性检查 | ✅ 由听雨人工查看（22 段逐帧接触表 + 海报/GIF） |
| App 内实际导入、显示、动画、状态切换 | 在 DSH Go 2.3.x 桌面客户端实际导入并观察 | ⚠️ 未实测（见 `VERIFICATION.md` §4）；不写成已通过 |

不在仓库中：任何 API Key、SSH 密码、会话日志、凭据、用户数据；任何第三方动漫角色/图片/模型/生成接口产物；任何上游源码修改。
