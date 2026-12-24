# 小鲸童 Live2D v1.1.0-rc.1｜预发布候选伙伴包

这是小鲸童的首个 Live2D 伙伴候选包，**属于预发布版本，不是已经通过正式 DSH Go 伙伴小屋导入验收的稳定版**。它已在 Android x86_64 单页面验收器中真实加载、渲染并响应测试，正式伙伴小屋的导入、显示与触控仍待实测，欢迎在私有测试范围内试导入并反馈。

## 新增内容

- 原创小男孩 Live2D 伙伴包：50 个 ArtMesh、20 个参数（18 个伙伴小屋标准参数，加 `ParamWaveArm` 与 `ParamWorkTablet`）、3 个表情、3 个动作；含 `.moc3`（MOC3 v6）、`.model3.json`、`.cdi3.json`、4096×1024 贴图和 `character.json`，包内只有 `character/` 运行资源，不含运行库。
- 表情：`cheerful`（开心）、`bashful`（害羞）、`puzzled`（困惑）。
- 动作：`wave_hello`（挥手）、`work_focus`（抬起平板查看后收回）、`stretch`（伸懒腰）。三条动作各为一个独立动作组；`work_focus` 是单独的模型动作，不会因为宠物进入某个状态而自动触发。
- 仓库内同时收纳可复现的 Mochi 源工程、绑定命令、四轮分层源稿及验证记录：`assets/live2d/source/mochi-project/deepy-boy.mochi/`、`assets/live2d/source/rig/`、`assets/live2d/source/character-art/`。

## 已验证与未验证

| 层级 | 结果 | 说明 |
| --- | --- | --- |
| ZIP 离线结构 | PASS | 11 个角色文件、全部在 `character/` 下、无运行库；MOC3 v6、1 张贴图、3 个表情、3 个独立动作组。 |
| Cubism Core 6.0.1 | PASS（扶摇自测） | 50 个 ArtMesh、20 个参数可加载；头部、眼开合、视线、呼吸、嘴形、挥手与持平板部件有顶点或显隐变化。 |
| Android x86_64 单页面验收器 | PASS（听雨实测） | WHPX 加速的 Android 14 / API 34 / x86_64 AVD，720×1280；最终验收版 APK 1.0.1。完成安装、自动导入、真实 WebView 加载与渲染、5 个 mood、11 个内置 emotion、11 个内置 action 命令、3 个自带表情与 3 个自带动作；呼吸/眨眼采样见 `ParamBreath=0.000–1.000`、`ParamEyeLOpen/ROpen=0.316–1.000`，自动说话口型 `ParamMouthOpenY=0.000–0.848`，手动口型 0 / 0.5 / 1 / 取消覆盖均与设定一致；重启后模型仍可加载。证据见 `AVD-ACCEPTANCE-2026-12-25.md` 与 `evidence/live2d-avd-2026-12-25/`。 |
| DSH Go 正式客户端（桌面/手机） | NOT RUN | 当前桌面会话无法可靠激活伙伴小屋窗口，手机端未做正式导入。导入后的显示、触摸热区、动作表情试播以及切回内置鲸鱼娘均未验证。 |
| 其他未覆盖项 | — | Android x86_64 API 34 AVD 与实体 Redmi K70（Android 16）不同；SAF 文件选择器未实测，仅用 ADB 自动导入路径；40 秒加载超时未实际等满，只核对代码并实测无模型错误路径；11 个内置动作只核对命令到达舞台，未逐个做视觉定量；平板截图中的面板遮住手腕，接缝未确认。 |

## 怎么试用

1. 下载本发行版的 `xiaojingtong-live2d-1.1.0-rc.1.zip`，不要解压。
2. 打开 DSH Go：**伙伴小屋 → 更多 → 伙伴 → 添加伙伴 → 导入素材包**，选择这个 ZIP。不要走「设置 → 宠物」，那条入口是给附属像素桌宠用的。
3. 导入后检查是否出现「小鲸童 Deepy Boy」，角色是否完整显示，眨眼/呼吸/口型是否变化，以及三个模型动作能否在资源列表中试播。
4. 若要保留原有体验，请先在客户端里确认能切回内置鲸鱼娘后再继续测试；不要删除现用伙伴素材。
5. 如遇问题，请记录 App 版本、操作步骤、错误提示和截图，并切回原伙伴。

## 兼容性与已知问题

- 目标客户端：DSH Go 伙伴小屋（按 v2.3.3 的 `character/` 作者包要求制作；手机端为 v2.3.3）。运行库由 App 内置，本包不带运行库、PSD、工程文件或脚本。
- 本候选通过了单页面验收器测试，但**没有通过正式伙伴小屋导入验收**；在正式验收完成前，请不要把本预发布版当作稳定交付或公开再分发。包内许可为“项目授权内私有测试；不授权公开再分发”。
- 模型使用 20 个参数，其中 `ParamWaveArm` 与 `ParamWorkTablet` 为作者自定义参数；宿主通用状态是否会自动驱动它们未在正式客户端验证。伙伴小屋实际可触发的范围以正式客户端 `stage.js` 与模型绑定为准。
- 像素桌宠仍保留在原有 `v1.0.0` 发行版与 `assets/pixel/`，与本 Live2D 预发布包分开；不要用像素包代替伙伴小屋导入。

## 校验值

- 资产文件名：`xiaojingtong-live2d-1.1.0-rc.1.zip`（内容与候选 `deepy-boy-live2d-candidate.zip` 相同）
- 大小：716,360 字节
- SHA-256：`ca317cea0da0881fee0721a4e404d7301c52326e69365bb68f4e57a4fd34c8cc`
- 复核命令：`python tools/live2d_pack_check.py assets/live2d/dist/xiaojingtong-live2d-1.1.0-rc.1.zip`
