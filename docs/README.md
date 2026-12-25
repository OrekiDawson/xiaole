# 小鲸童文档导览

这里放小鲸童的设定、决定、验收与发布说明。想先看看这个孩子和他的小车，请回到仓库首页 [README](../README.md)。

[![绘本里的小鲸童坐在木凳上，怀里抱着毛绒鲸鱼](../assets/design/character-proposals/2026-12-25-plush-whale-idle/review/plush-whale-full.webp)](../assets/design/character-proposals/2026-12-25-plush-whale-idle/xiaojingtong-plush-whale-idle-01.png)

抱鲸鱼是现行绘本画风的场景参考。点图可看高清原画。

## 项目约定

- [项目长期规则](../AGENTS.md)记录统一角色定位、README 主笔和日常更新流程。
- [二期制作看板](PHASE-TWO-BOARD.md)记录制作依赖和交接约定。

- [角色设定与设计任务书](CHARACTER.md)：小鲸童是谁、摇摇车怎样才算真实、哪里不能越过用户确认的边界。
- [美术规范](ART-STYLE.md)：正式角色设定、140 cm 身高与场景尺度、童趣服装、童稚化美术方向、固定头部基准及最终 Seedream 5.5 × GPT Image 定稿工作流。
- [道具与家具美术基准](FURNITURE-STYLE.md)：桌椅与木制道具共用的木材色板、笔触、木纹、边缘、光影和儿童家具套件。
- [背景与家具参考图](../assets/design/baselines/background-and-props/README.md)：暖米白纸面背景、家具造型和木材色板的实际参考图与测量方法。
- [摇摇车制作规范](KIDDIE-RIDE.md)：结构组成、R2 到 R3 的摆动幅度候选、整周间隙检查、动态预览和小鲸童乘坐随动。
- [蹦床场景制作规范](TRAMPOLINE.md)：圆形儿童蹦床的尺寸、部件、配色、连续弹跳动作、分层与 Live2D/像素简化要求。
- [现代儿童数字娱乐活动规范](DIGITAL-PLAY.md)：手机、平板、电脑、游戏主机的真实尺度与握持、动作与情绪、原创屏幕内容、可复用设备素材及 Live2D/像素要求。
- [滑板车场景制作规范](KICK-SCOOTER.md)：前双轮后单轮三轮脚蹬滑板车的尺寸、装备、蹬地—滑行—停车动作、原地循环与完整位移、分层与像素简化要求。
- [摇木马与旋转木马制作规范](ROCKING-HORSE-CAROUSEL.md)：传统木制摇木马与游乐场旋转木马的结构、比例、运动、与投币摇摇车的区分及分层/像素要求。
- [遥控车与变形玩具制作规范](RC-CAR-TRANSFORMING-TOY.md)：原创遥控汽车与三形态变形玩具的结构、接触、动作、变形约束和分层/像素要求。
- [仓库命名规范](NAMING.md)：摇摇车统一英文名 Kiddie Ride、文件与程序命名、禁用术语及本次已落实的更名。
- [跨设备文件传输与协作](COLLABORATION-TRANSFER.md)：传输方式优先级、Base64 备用规范、原始资产保护及已验证的传输案例。
- [项目时间线](PROJECT-TIMELINE.md)：重要决定、路线变化、成果与当前阻塞。

## 发布说明

- [Live2D 预发布候选 v1.2.0-rc.1](releases/RELEASE-LIVE2D-v1.2.0-rc.1.md)
- [Live2D 预发布候选 v1.1.0-rc.1](releases/RELEASE-LIVE2D-v1.1.0-rc.1.md)
- [像素桌宠 v1.0.0](releases/RELEASE-v1.0.0.md)

## 验收与状态

- [搭积木与木火车桌椅材质一致性检查（2026-12-25）](verification/FURNITURE-CONSISTENCY-2026-12-25.md)
- [背景与道具材质一致性检查（2026-12-25）](verification/BACKGROUND-PROP-CONSISTENCY-2026-12-25.md)
- [Live2D 主交付状态](verification/LIVE2D-STATUS.md)
- [Live2D 验收口径与操作清单](verification/LIVE2D-ACCEPTANCE.md)
- [Android x86_64 单页验收报告](verification/AVD-ACCEPTANCE-2026-12-25.md)
- [Windows 正式 DSH Go 实机验收记录（2026-12-25）](../evidence/live2d-windows-2026-12-25/README.md)
- [Windows 正式客户端 v1.2.0-rc.1 复验记录（2026-12-25）](../evidence/live2d-windows-2026-12-25/recheck-v1.2.0/README.md)
- [AVD 单页验收器 v1.2.0-rc.1 复跑记录（2026-12-25）](../evidence/live2d-avd-recheck-2026-12-25/README.md)
- [DSH Go Windows 舞台空值错误只读定位（2026-12-25）](verification/WINDOWS-STAGE-NULLCHECK-2026-12-25.md)
- [Oreki-Laptop 接入 DSH Go 蜂巢记录（2026-12-25）](verification/UBUNTU-LAPTOP-HIVE-2026-12-25.md)
- [像素桌宠验收记录](verification/VERIFICATION.md)
- [像素桌宠验收清单](verification/CHECKLIST.md)
- [v1.0.0 素材清单与历史哈希](verification/ASSET-MANIFEST.md)

## 参考资料

- [官方兼容性记录](reference/COMPATIBILITY.json)
- [DSH Go 宠物源码摘录](reference/dsh-go-pet/)（仅作规则核对，不随宠物包分发）

## 仓库里的其他房间

- `assets/`：美术候选与原画、Live2D 候选包、像素桌宠成品和预览。当前美术资产见 [美术资产登记](../assets/design/README.md)。
- `source/`：可编辑的 Live2D 源工程（原画分层、Mochi Maker 工程、绑定记录）。
- `tools/`：从零绘制的像素桌宠制作工具；`tools/seedream/` 为正式 Seedream 5.5 图生图脚本及使用说明，`tests/seedream/` 为离线测试。
- `tests/`：Live2D 离线结构检查、Android 单页验收器与像素桌宠校验脚本。
- `evidence/`：实际测试留下的截图与日志。
- `archive/`：保留了历史价值、但不再作为当前制作基准的设计稿。

旧版素材哈希与历史校验输出属于当时的发布记录，原样保留；迁移后的工具调用路径以各目录说明和脚本为准。

- [小鲸鱼儿童乐园主题与设施规范](WHALE-PARK.md)：奶油白/海洋蓝/薄荷绿/暖黄主题，滑梯、秋千、跷跷板、攀爬、海洋球池、淘气堡、弹簧摇摇马与电动设施的结构、尺度、动画与安全要求。
- [学习与校园生活场景规范](LEARNING-LIFE.md)：约 11 岁小学生的写作业、阅读、数学、科学观察、艺术与音乐学习、数字化学习与校园生活；学习桌椅、用品、原创教材/屏幕、猫咪陪伴、动作与 Live2D/像素要求。
