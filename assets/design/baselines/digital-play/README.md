# 小鲸童数字娱乐基准示意

本目录配合 [数字娱乐活动规范](../../../../docs/DIGITAL-PLAY.md) 使用，记录手机、平板、电脑和游戏主机四类现代儿童电子娱乐的尺度、站位、握持与原创屏幕内容方向。

**这是基准示意，不是定稿美术、角色新基准、动作绑定数据或可发布素材。** 设备用通用化造型，图内不含真实品牌标志、具体型号和真实游戏画面；小鲸童在本目录中只以身高标尺/简化座位示意出现，不替代 `HEAD-ARK55-01` 的正式原画。

本目录图板和脚本沿用 140 厘米的出图参数。按[数字娱乐规范](../../../../docs/DIGITAL-PLAY.md)，学习、普通日常及一般家庭数字娱乐可参考 **145～150 厘米**的身高观感，儿童向游戏参考 **140 厘米左右**。两类镜头沿用小乐的正式头部和整体体态，根据构图与坐姿透视协调人物、设备与桌椅的相对大小。选桌椅时参考[家具规范](../../../../docs/FURNITURE-STYLE.md)，结合坐姿检查手的位置和屏幕视线。

## 文件

- [digital-play-scale-reference.png](digital-play-scale-reference.png)：设备与 140 cm 身高的同尺度对照（手机、平板、触控笔、键盘、鼠标、耳机、手柄、掌机、24 英寸显示器、50 英寸电视）。
- [digital-play-setup-reference.png](digital-play-setup-reference.png)：手机、平板支架、电脑桌椅、电视主机四组侧视布置示意，标注视距、桌高、座高与屏幕中心高度。
- [digital-play-screen-ui-sheet.png](digital-play-screen-ui-sheet.png)：四个原创简化界面方向（手机「鲸鱼泡泡」、平板「小鲸鱼画板」、电脑「积木小屋」、主机「彩带节拍」）。
- `digital-play-params.json`：设备尺寸、场景清单、优先级、动作节奏、Live2D/像素建议、命名与参考来源的结构化参数。
- `make_digital_play_reference.py`：生成三张 PNG 的 Pillow 脚本，便于复算尺寸与布局；不参与正式生图。

## 尺寸依据

- 旧图中的角色高 140 cm，手长约 15～17 cm，掌宽约 7～8 cm；电脑桌椅座高约 38 cm、桌面约 60～64 cm（建议 62），与公开的 1.40～1.60 m 儿童桌椅建议（椅面约 0.38 m、书桌约 0.67 m）接近。该较高尺寸变体已于 2026-12-25 由家具规范维护者登记生效（见 [FURNITURE-STYLE.md](../../../../docs/FURNITURE-STYLE.md)）；现有家具规范中的 30/55 矮玩桌继续有效、不替换。
- 设备尺寸取公开产品常见范围的中间值，仅用于插画比例。参考来源见参数 JSON 的 `references` 与规范第十节；不表示品牌合作、推荐或认证。
- 图中角度、距离与动作节奏为绘本示意值，最终以角色尺度、构图、正式原画和用户审美确认为准。

## 与其他文档的关系

- 规范正文：[docs/DIGITAL-PLAY.md](../../../../docs/DIGITAL-PLAY.md)。
- 规范已接入 [角色设定](../../../../docs/CHARACTER.md) 第九节活动库、[二期看板](../../../../docs/PHASE-TWO-BOARD.md)、[项目时间线](../../../../docs/PROJECT-TIMELINE.md) 与[文档导览](../../../../docs/README.md)；本目录的资产登记与版本关系已由发布负责人登记，资产 ID 为 `BASE-DIGITALPLAY-SCALE-01`、`BASE-DIGITALPLAY-SETUP-01`、`BASE-DIGITALPLAY-UI-01`、`BASE-DIGITALPLAY-PARAMS-01`。
- 当前不含正式原画、关键姿势、分层、动作、Live2D 模型或像素素材；这些待房间看板按实际产能排期。

## 复算

在当前环境执行：

```bash
python3 make_digital_play_reference.py
```

脚本默认使用 `/system/fonts/NotoSansCJK-Regular.ttc` 的简体中文字面（索引 2）。缺少该字体时会回退到 Pillow 默认字体，中文外观会变化，但图形和尺寸不变；不同系统重生成的图片可能与提交版本存在字体渲染差异，不覆盖已提交图片。
