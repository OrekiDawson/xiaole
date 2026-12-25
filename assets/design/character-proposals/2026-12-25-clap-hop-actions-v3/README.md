# 小鲸童拍手踏步全掌承重版与开心蹦跳动作预演

小鲸童先双脚稳稳站在地上，抬起右脚尖、双手合拢拍一下，再分掌、把鞋跟放下，最后让前掌和后跟都落到地面，回到双脚平放的待机姿势。这个 v3 目录在 [v2 落跟预演](../2026-12-25-clap-hop-actions-v2/README.md) 的基础上，接入了 `tu7hkk` 的全掌承重补片；拍手动作现在有一个真正的双脚平放收势。开心蹦跳保持不变。

本目录对应任务 `tha1ur`「拍手全掌承重与双脚待机接入预演」。旧 v1、v2 目录原样保留，不覆盖。**这版是整帧关键帧软过渡加局部脚部补片的预演，不是骨架、分层绑定或 Live2D 成品**；跨帧过渡仍会有姿态叠影，蹦跳起跳右跟仍未校正，详见“已知缺口”。

## 交付

- [action-plan.json](action-plan.json)：v3 动作计划；含来源帧、对齐、`ttdy42` 落跟补片、`tu7hkk` 全掌承重补片、两个派生帧、两条动作相位、接触锚点、映射与缺口。
- [clap-step.gif](review/clap-step.gif)：拍手踏步全掌承重版，**3.0 秒循环**；双脚平放 → 抬脚准备 → 合掌 → 回收 → 落跟 → 全掌承重 → 双脚平放。原始 30 帧，GIF 会合并相同保持帧。
- [happy-hop.gif](review/happy-hop.gif)：开心蹦跳，单次 2.0 秒；准备 → 腾空 → 落地 → 回准备。GIF 含末帧停留，总时长 2.1 秒。
- [clap-check.png](review/clap-check.png)：准备/合掌/回收/落跟/双脚平放五帧校对图，1712×601。
- [hop-check.png](review/hop-check.png)：起跳/腾空/落地三帧校对图，1040×541。
- [generate_clap_hop_actions.py](generate_clap_hop_actions.py) 与 [verify_clap_hop_actions.py](verify_clap_hop_actions.py)：生成与独立验证脚本。
- `SHA256SUMS` 与 `review/verification.json`：验证后生成。

## 来源与补片

六张来源帧保持原样：

- 拍手准备帧：[xiaojingtong-clap-step-01.png](../2026-12-25-clap-step/xiaojingtong-clap-step-01.png)，1664×2496，分支 `art/phone-clap-step-static`（`05474b9`）。
- 拍手合掌/回收帧：[clap-contact.png](../2026-12-25-clap-hop-keyframes/frames/clap-contact.png)、[clap-recovery.png](../2026-12-25-clap-hop-keyframes/frames/clap-recovery.png)，各 1248×1664。
- 蹦跳起跳/落地帧：[hop-takeoff.png](../2026-12-25-clap-hop-keyframes/frames/hop-takeoff.png)、[hop-landing.png](../2026-12-25-clap-hop-keyframes/frames/hop-landing.png)，各约 1380×1584。
- 蹦跳腾空帧：[xiaojingtong-happy-hop-01.png](../2026-12-25-happy-hop/xiaojingtong-happy-hop-01.png)，1664×2496，分支 `art/phone-happy-hop-static`（`9e18b6e`）。
- 定帧与锚点：[keyframe-plan.json](../2026-12-25-clap-hop-keyframes/keyframe-plan.json)，分支 `art/phone-clap-hop-keyframes`（`3cab074`）。
- **落跟补片**：`ttdy42` 的 [heel-v1](../2026-12-25-clap-hop-keyframes/heel-v1/README.md)，分支 `art/laptop-clap-step-heel`（`54ffca4`）；补片 SHA-256 `dc97813570d7c1cdce820a2be2a8221f361ddf7b151ff761e7521846330ae76d`。
- **全掌承重补片**：`tu7hkk` 的 [plant-v1](../2026-12-25-clap-hop-keyframes/plant-v1/README.md)，分支 `art/laptop-clap-step-plant`（`b68bdca6397c77d13da76505d00de5f0820c6bb3`）；清单 SHA-256 `b56f9e65f4787aa75bce64b38d2b9715cee6b2fb8c64e8f3283f4c9138e1b404`，补片 SHA-256 `c7bcc9618f9fb33b0743780fccbb8d8399fbd061148203cdf528aeb0b6379b83`，1248×1664 RGBA。

对齐方式沿用 v2：拍手准备帧按双眼距离缩到 0.6703，支撑脚底映射到合掌帧 `(447,1547)`；蹦跳腾空帧按眼距缩到 0.6674，落影中心/底边对齐 `(738.5,1478)`，落地帧水平平移 21 px，双脚中心对齐 `(689.5)`；腾空鞋底离地约 132.8 px。边缘用最近边缘像素延展，避免明显平色补块。

## 两个派生帧与全掌承重

- `clap_heel_down`：`clap_recovery` 叠 `ttdy42` heel-v1 补片；右鞋跟回落、脚尖略抬。
- `clap_plant`：**原始 `clap_recovery` 叠 `tu7hkk` plant-v1 补片**，不是把两块补片叠在一起；落跟帧与承重帧各自从原稿组装，切换时替换补片。
- `tu7hkk` 清单给出的右鞋前掌 `(747,1548)`、后跟 `(825,1546)`，地面行 `1549`，前掌与后跟水平相距 78 px、垂直相差 2 px。前掌和后跟都落到地面行附近，形成真正全掌承重。
- 左脚保持原图不动；补片差异局限在授权局部 `(611,1130)–(1065,1584)`。清单另附左右鞋、右小腿、贴地阴影等独立层，当前这条动作轨使用完整的 plant 合成补片，拆层留给后续独立脚动画。
- `clap_plant` 的上半身沿用分掌回收帧（双手分开、仍在胸前），下半身是双脚平放；它可以作为双脚待机收势，但不是重新绘制的整身中性待机。

## 拍手踏步全掌承重版（循环，3.0 秒）

| 时间 | 相位 | 画面 |
| --- | --- | --- |
| 0.0–0.4 | 保持 | 双脚平放 · 待机 |
| 0.4–0.6 | 软过渡 | 抬脚准备 |
| 0.6–0.9 | 保持 | 准备 · 鞋尖点地；双手分开 |
| 0.9–1.1 | 软过渡 | 合掌 |
| 1.1–1.4 | 保持 | 掌心相合（接触锚点 `(463,577)`） |
| 1.4–1.6 | 软过渡 | 分掌 |
| 1.6–1.8 | 保持 | 回收 · 鞋尖点地 |
| 1.8–2.0 | 软过渡 | 落跟 |
| 2.0–2.3 | 保持 | 落跟 · 鞋跟着地 |
| 2.3–2.5 | 软过渡 | 全掌承重 |
| 2.5–3.0 | 保持 | 双脚平放 · 待机 |

- 抬脚、合掌、回收沿用 `t92v4i` 定帧；手掌接触锚点 `(463,577)`，合掌保持 0.3 秒。
- 脚跟落下用 `clap_heel_down`；随后换到 `clap_plant` 做全掌承重，最终以双脚平放保持 0.5 秒结束，接着可循环。
- t92v4i 指出的拍手右跟下落和落跟后脚掌承重采样，分别由 `ttdy42` 与 `tu7hkk` 补齐；这版不再让动作最后回到鞋尖点地的准备姿势。

## 开心蹦跳（单次，2.0 秒，GIF 2.1 秒）

与 v2 相同：准备/推地（0.0–0.3 保持）→ 腾空（0.5–0.8 保持）→ 落地（1.0–1.3 保持）→ 起身 → 回准备（1.5–2.0 保持）。腾空鞋底高于落影地面约 132.8 px，落地双脚接触锚点与起跳双脚中心水平对齐。**蹦跳起跳右跟仍沿用原图，未做局部校正；落地仍回到起跳/准备帧，没有使用 plant 补片。**

## 已知缺口

1. **整身中性待机仍不完整**：`clap_plant` 的双脚平放来自 `tu7hkk`，上半身仍沿用分掌回收帧（双手分开、胸前姿势）。没有独立绘制的整身中性待机，也没有另外设计的双手放松动作。
2. **蹦跳起跳右跟未校正**：起跳帧右脚受视角影响，抬跟幅度沿用原图；未做局部脚部校正，蹦跳也没有全掌承重或双脚待机收势。
3. **过渡是整帧软过渡**：合掌、落跟、腾空等中间帧是交叉淡化，会出现姿态叠影；不是连续骨架动画，也没有逐帧重画肢体。
4. **plant 补片仍有可精修处**：`tu7hkk` 清单指出袜口、鞋舌与接触影还可放大精修；本包只按原坐标叠加。
5. **不是 Live2D 成品**：未接入 Live2D，未在客户端试播；`v1.2.0-rc.1` 也没有这两条原生动作。
6. 没有音频、音乐或歌词；没有用户最终审美确认。

## 参数/图层映射

完整映射在 [action-plan.json](action-plan.json) 的 `mapping`。这版**未接入 Live2D**：

- 拍手踏步：准备/合掌/回收/落跟/全掌承重五帧分别对应 `clap_prepare`、`clap_contact`、`clap_recovery`、`clap_heel_down`、`clap_plant`；建议 `ParamBodyAngleX/Z`、`ParamAngleX/Z`、`ParamWaveArm`、`ParamEyeSmile`、`ParamMouthOpenY`、`ParamBreath` 做辅助。仍缺独立双手/前臂层、掌心接触形状、整身上半身待机和 Live2D 原生动作曲线；`ParamWaveArm` 只能辅助手臂抬落。
- 开心蹦跳：起跳/腾空/落地三帧；建议 `ParamBodyAngleY`、`ParamBreath`、`ParamAngleX/Y/Z`、`ParamEyeSmile`、`ParamWaveArm` 辅助。真正腾空和屈膝仍需要根位移、腿部层/绑定和独立脚部层。
- `live2d.status` 记录为 `not_connected`；两条动作均只做无声 2.5D 预演。

## 验证与复现

在本目录运行：

```bash
python3 generate_clap_hop_actions.py
python3 verify_clap_hop_actions.py
```

验证器核对六张来源帧、`ttdy42` 与 `tu7hkk` 补片清单/来源/哈希/尺寸、两个派生帧、补片授权局部、头部尺度与地面归一化、掌心/脚底/前掌后跟接触、相位连续与各关键保持、GIF 时长与尺寸、五帧校对图、无音频、Live2D 未接入与映射，并写出 `review/verification.json` 和 `SHA256SUMS`。

独立运行验证器，28 项检查全部通过；逐项结果见 [review/verification.json](review/verification.json)。预演和校对图均为 2.5D 关键帧过渡证据，不代表 Live2D、骨架绑定或实体设备验收。

## 后续建议

- 若要让待机更完整，可以另画整身上半身放松姿势，并把 `clap_plant` 的下半身与它组成新的整身待机。
- 若要补蹦跳起跳右跟，先修正起跳定帧，再考虑全掌承重和双脚待机采样。
- 若要用于正式 Live2D，需要为目标模型新增根位移、手/腿层、独立脚部层及原生动作曲线；本包只提供相位、锚点、对照和预演。

让小家伙拍完手后，两只脚都稳稳落在地上。🐳
