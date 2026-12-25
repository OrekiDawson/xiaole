# 小鲸童拍手踏步落跟版与开心蹦跳动作预演

小鲸童抬起手握在一起、再分开回收；拍完手，画面右脚的鞋跟落回地面，停一下再回到准备姿势。另一条动作里，他轻轻蹲下、起跳离地、弯腰落地，最后站起来回到准备姿势。这个 v2 目录在 [v1 动作预演](../2026-12-25-clap-hop-actions/README.md) 的基础上，接入了 `ttdy42` 的拍手回收鞋跟落地补片。

本目录对应任务 `tuwmzv` 的续作 `tfthlz`「拍手回收落跟接入预演」。v1 目录原样保留，不覆盖。**这版仍是整帧关键帧软过渡加局部落跟补片，不是骨架或分层绑定，也不是最终动画成品**；独立双脚平放的待机收势仍缺，详见“已知缺口”。

## 交付

- [action-plan.json](action-plan.json)：v2 动作计划；含来源帧、对齐变换、落跟补片、派生帧、两条动作相位、接触/地面锚点、参数/图层映射与缺口。
- [clap-step.gif](review/clap-step.gif)：拍手踏步落跟版，**2.4 秒循环**；准备 → 合掌 → 分掌回收 → 落跟 → 回准备。原始 24 帧，GIF 会合并相同保持帧。
- [happy-hop.gif](review/happy-hop.gif)：开心蹦跳，单次 2.0 秒；准备 → 推地 → 腾空 → 落地 → 起身 → 回准备。GIF 含末帧停留，总时长 2.1 秒。
- [clap-check.png](review/clap-check.png)：准备/合掌/回收/落跟四帧对齐与接触校对图，1376×601。
- [hop-check.png](review/hop-check.png)：起跳/腾空/落地三帧对齐、落影地面和腾空高度校对图，1040×541。
- [generate_clap_hop_actions.py](generate_clap_hop_actions.py) 与 [verify_clap_hop_actions.py](verify_clap_hop_actions.py)：生成与独立验证脚本。
- `SHA256SUMS` 与 `review/verification.json`：验证后生成。

## 来源与归一化

六张原始来源帧保持原样，没有重绘：

- 拍手准备帧：[xiaojingtong-clap-step-01.png](../2026-12-25-clap-step/xiaojingtong-clap-step-01.png)，1664×2496，分支 `art/phone-clap-step-static`（`05474b9`）。
- 拍手合掌/回收帧：[clap-contact.png](../2026-12-25-clap-hop-keyframes/frames/clap-contact.png)、[clap-recovery.png](../2026-12-25-clap-hop-keyframes/frames/clap-recovery.png)，各 1248×1664。
- 蹦跳起跳/落地帧：[hop-takeoff.png](../2026-12-25-clap-hop-keyframes/frames/hop-takeoff.png)、[hop-landing.png](../2026-12-25-clap-hop-keyframes/frames/hop-landing.png)，各约 1380×1584。
- 蹦跳腾空帧：[xiaojingtong-happy-hop-01.png](../2026-12-25-happy-hop/xiaojingtong-happy-hop-01.png)，1664×2496，分支 `art/phone-happy-hop-static`（`9e18b6e`）。
- 定帧与锚点：[keyframe-plan.json](../2026-12-25-clap-hop-keyframes/keyframe-plan.json)，分支 `art/phone-clap-hop-keyframes`（`3cab074`）。
- **落跟补片**：`ttdy42` 的 [heel-v1 清单](../2026-12-25-clap-hop-keyframes/heel-v1/manifest.json) 与 [透明补片](../2026-12-25-clap-hop-keyframes/heel-v1/clap-recovery-heel-patch.png)，分支 `art/laptop-clap-step-heel`（`54ffca4`）。清单 SHA-256 `ed79f261571184827b132ce6defc8e182384d1f0c5da0e0ad99d8be38ba3e0d7`；补片 SHA-256 `dc97813570d7c1cdce820a2be2a8221f361ddf7b151ff761e7521846330ae76d`，1248×1664 RGBA，原坐标叠在 `clap-recovery` 上。

对齐做法与 v1 相同：用双眼瞳孔距离统一头部尺度（拍手准备帧缩到 0.6703，蹦跳腾空帧缩到 0.6674）；拍手准备帧支撑脚底映射到合掌帧 `(447,1547)`，蹦跳腾空帧落影中心/底边对齐起跳帧参考 `(738.5,1478)`，落地帧水平平移 21 px 对齐双脚中心 `(689.5)`。腾空鞋底离地约 132.8 px。边缘用最近边缘像素延展，避免明显的平色补块。

## 两条动作

### 拍手踏步落跟版（循环，2.4 秒）

| 时间 | 相位 | 画面 |
| --- | --- | --- |
| 0.0–0.4 | 保持 | 准备/待机；双手分开、右脚鞋尖点地 |
| 0.4–0.6 | 软过渡 | 准备 → 合掌 |
| 0.6–0.9 | 保持 | 掌心相合（接触锚点 `(463,577)`） |
| 0.9–1.1 | 软过渡 | 合掌 → 分掌回收 |
| 1.1–1.3 | 保持 | 回收；双掌分开、右脚鞋尖点地 |
| 1.3–1.5 | 软过渡 | 回收 → 落跟 |
| 1.5–1.9 | 保持 | **落跟**：在回收帧上叠加 `ttdy42` 补片，右鞋跟回落、脚尖略抬 |
| 1.9–2.1 | 软过渡 | 落跟 → 准备 |
| 2.1–2.4 | 保持 | 待机/准备 |

- 右跟下落已接入：落跟阶段直接使用 `clap_heel_down` 派生帧（`clap_recovery` 与补片按原坐标叠加），保持 0.4 秒；补片清单的踝点目标 `(838.42,1438.83)`、地面行 `1549` 与近地鞋底 x 范围 `695–839` 已记录在校对图与计划中。
- 掌心合拢：合掌帧来自 `t92v4i`，掌心接触锚点 `(463,577)`，保持 0.3 秒。
- 重心转移：准备帧与合掌帧的支撑脚底都落在地面参考上，右脚尖在准备→合掌间约移动 30 px（全幅），左脚持续承重。
- 回准备：落跟后过渡回准备帧并保持；本版没有独立的双脚平放待机图，所以返回的仍是准备姿势（右脚鞋尖点地）。

### 开心蹦跳（单次，2.0 秒，GIF 2.1 秒）

与 v1 相同：准备/推地（0.0–0.3 保持）→ 腾空（0.5–0.8 保持）→ 落地（1.0–1.3 保持）→ 起身 → 回准备（1.5–2.0 保持）。腾空鞋底高于落影地面约 132.8 px；落地双脚接触锚点与起跳双脚中心水平对齐。起跳右跟幅度仍沿用原图，不做局部校正。

## 已知缺口

1. **独立双脚平放待机与下一采样仍缺**：`ttdy42` 提供的是落跟阶段（鞋跟回落、脚尖略抬），并建议下一采样再过渡到脚掌承重。本包只完成到落跟保持与回准备，**右脚仍会回到鞋尖点地的准备姿势**；没有新增双脚平放的中性待机帧，也没有落跟后脚掌承重的下一张采样。
2. **蹦跳起跳右跟幅度未校正**：起跳帧的右脚受视角影响，抬跟幅度沿用原图；未做局部脚部校正。
3. **过渡是整帧软过渡**：合掌/落跟/腾空/落地之间的中间帧是交叉淡化，会有姿态叠影（尤其蹦跳的腾空换帧）；不是连续骨架动画，也没有逐帧重画肢体。
4. **落跟补片仍有可精修处**：补片清单说明袜口、鞋舌及背景补纹可放大精修；本包只按原坐标叠加，不做额外修边。
5. **不是 Live2D 成品**：未接入 Live2D，也未在客户端试播。现有 v1.2.0-rc.1 没有拍手踏步或开心蹦跳的原生动作资源。
6. 没有音频、音乐或歌词；没有用户最终审美确认。

## 参数/图层映射

完整映射在 [action-plan.json](action-plan.json) 的 `mapping`。这版**未接入 Live2D**，下面是后续绑定建议：

- 拍手踏步：准备/合掌/回收/落跟四帧对应 `clap_prepare`、`clap_contact`、`clap_recovery`、`clap_heel_down`；建议 `ParamBodyAngleX/Z` 做重心与侧倾、`ParamAngleX/Z` 做头部跟随、`ParamWaveArm` 辅助手臂抬落、`ParamEyeSmile`/`ParamMouthOpenY`/`ParamBreath` 做表情与呼吸。仍缺独立的双手/前臂接触层、独立双脚平放待机和落跟后向脚掌承重的下一采样。
- 开心蹦跳：起跳/腾空/落地三帧对应 `hop_takeoff`、`hop_airborne`、`hop_landing`；建议 `ParamBodyAngleY`、`ParamBreath`、`ParamAngleX/Y/Z`、`ParamEyeSmile`、`ParamWaveArm` 辅助。真正腾空和屈膝仍需要整体根位移与腿部层/绑定。
- `live2d.status` 记录为 `not_connected`；两条动作均只做无声 2.5D 预演，没有修改或导入模型。

## 验证与复现

在本目录运行：

```bash
python3 generate_clap_hop_actions.py
python3 verify_clap_hop_actions.py
```

验证器核对六张来源帧、`ttdy42` 补片清单/来源/哈希/尺寸、派生帧定义、落跟补片的授权局部性、头部尺度与地面归一化、掌心/脚底/腾空/落地锚点、相位连续性与落跟保持、GIF 时长与尺寸、校对图尺寸、无音频、Live2D 未接入与映射，并写出 `review/verification.json` 和 `SHA256SUMS`。

独立运行验证器，24 项检查全部通过；逐项结果见 [verification.json](review/verification.json)。预演和校对图均为 2.5D 关键帧过渡证据，不代表 Live2D、骨架绑定或实体设备验收。

## 后续建议

- 若要补独立双脚平放待机与脚掌承重，请新画一张“落跟后脚掌承重”或中性待机收势帧；仅靠现有整帧和落跟补片无法得到自然的下一步。
- 若要补蹦跳起跳右跟，先修正起跳定帧的右脚，再做分层或骨架。
- 若要把两条动作用于正式 Live2D，需要为目标模型新增根位移、手/腿层及原生动作曲线；本包只提供相位、锚点、对照和预演。

让小家伙拍完手后把鞋跟轻轻放稳，下一步再把脚掌也稳稳踩实。🐳
