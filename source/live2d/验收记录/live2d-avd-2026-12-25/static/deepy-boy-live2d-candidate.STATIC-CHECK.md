# 小鲸童 Live2D 完整候选 ZIP · 独立离线静态检查

- 候选：`C:\Users\Oreki\dsh-go-work\workspace\deepy-boy-live2d-workbench\models\deepy-boy-live2d-candidate.zip`（替代 preview；preview 不再作为验收目标）
- 大小：716,360 bytes；SHA-256 `ca317cea0da0881fee0721a4e404d7301c52326e69365bb68f4e57a4fd34c8cc`（与扶摇 2026-12-25 00:48 报值一致）
- 执行：`python tests\live2d\pack_check.py <zip>` → exit 0，`PASS: offline static structure checks passed (App/runtime acceptance still required)`。
- 结论：**PASS（仅离线静态结构检查）**；不证明 Core/GPU/stage 实际加载，不证明 DSH Go 正式客户端或 AVD 验收，不发布。

## 静态内容

- ZIP mode=pack；11 个文件全在 `character/` 下；1 个 model3；无 `runtime/`；无 PSD/工程/脚本/凭据；压缩声明字节 828,221（按 ZIP 实际内容 716,360 bytes）。
- `.moc3`: `deepy-boy.moc3`，133,440 bytes，header `MOC3`，version enum 6。
- 贴图: `deepy-boy.4096/texture_00.png`，686,407 bytes，PNG 4096×1024，唯一贴图。
- `character.json`: schema 1；name 小鲸童 Deepy Boy；author 流萤（美术）、扶摇（Live2D 绑定）；license 项目授权内私有测试；model `deepy-boy.model3.json`；framing zoom 0.86/y 0；mark [0.34,0.72]；zones 4（head/face/body/legs）；emotions 3（happy→cheerful、shy→bashful、confused→puzzled）；actions wave（2100ms，ParamWaveArm）；未声明 tail-like。
- `deepy-boy.model3.json`: Version 3；Moc/Textures 1/DisplayInfo cdi3；Expressions 3（cheerful/bashful/puzzled）；Motions 3 个各自独立 group：`wave_hello`、`work_focus`、`stretch`（每个 group 1 项）；Groups：EyeBlink=[ParamEyeLOpen, ParamEyeROpen]、LipSync=[ParamMouthOpenY]。
- `deepy-boy.cdi3.json`: Version 3；20 个参数（18 标准 + ParamWaveArm + ParamWorkTablet）。
- 表情（Overwrite）：cheerful—ParamMouthForm 0.86、ParamEyeSmile 0.8、ParamBrowLY/RY 0.34；bashful—ParamMouthForm 0.5、ParamEyeSmile 0.45、ParamBrowLY 0.17；puzzled—ParamMouthForm -0.55、ParamBrowLY 0.72、ParamBrowRY -0.35、ParamBrowRAngle 0.6。
- 动作：wave_hello 2.1s/1 curve/ParamWaveArm；stretch 2.1s/3 curves（ParamAngleY、ParamMouthOpenY、ParamBodyAngleZ）；work_focus 2.5s/4 curves（ParamAngleY、ParamAngleZ、ParamBrowLY、ParamWorkTablet），`ParamWorkTablet` 在 0.55–1.91s 为 1 再回 0（与扶摇“揽平板检查并回位”的报告一致）。全部 loop=false、fps 30。
- 与 preview 的差异（仅静态对比）：moc3 +2,816 bytes；cdi3 新增 ParamWorkTablet；model3 的 Motions 从单一 Gesture 组改为按 wave_hello/work_focus/stretch 三个独立 group；work_focus 增加 ParamWorkTablet 曲线；其余文件一致。
- `ParamWorkTablet`/`ParamWaveArm` 是作者自定义参数；模型可被 Core 加载/顶点位移/触摸/实际渲染/试播等是扶摇自测报告，本检查未独立运行，不写为本次独立验收 PASS。work_focus 只是动作，不宣称宿主 working 自动映射或办公状态自动触发。

## 未执行 / 未通过项

- 独立 Core/GPU 运行时测试、AVD 单页安装/启动/导入/交互/截图/logcat：**NOT RUN**（WHPX 已启用，等待重启后验证）。
- DSH Go 正式客户端伙伴小屋导入、点按/触摸分区、摸头/长按/三连戳、取景、切回鲸娘、说话/表情/动作实际试播：**NOT RUN**。
- 发布/Release/正式归档：**NOT RUN**；这是测试候选，不作为已验收发布。待硬件加速就绪、AVD/正式客户端实机结果出来后另行决定。

## 后续历史记录

该候选后续的运行时冒烟见[旧原型记录](../PROTOTYPE-SMOKE.md)，正式 Windows 客户端结果见[首次实跑](../../live2d-windows-2026-12-25/README.md)。本次静态检查结论不因此升级为运行时通过。

现行项目以静态绘本为主，Live2D 暂停。保留本页的原始参数、日志与复现依据，不要求重跑实验、补齐未测项或发布新版；恢复由作者另行决定。
