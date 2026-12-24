# assets/live2d —— Live2D 主交付目录（当前为空，待真实模型）

目标：在 DSH Go **伙伴小屋**可加载的小鲸童 Live2D 小男孩伙伴。此目录只收纳经核验的真实 Live2D 主交付相关文件；**当前没有任何已验收的 Live2D 模型或 ZIP**。附属像素桌宠在 `assets/pixel/`，与这里分开。

建议归档结构（收到真实产物后由听雨统一入库）：

```text
assets/live2d/
├─ README.md                     本说明
├─ source/
│  ├─ character-art/             原创立绘、分层透明 PNG、PSD/原始矢量、层序/关节清单（流萤）
│  └─ rig/                       .cmo3/.can3、IR/工程/生成脚本、动作/表情定义（扶摇/疏影工具链）
├─ packages/
│  └─ xiaojingtong-live2d-<ver>/ character/ 仅运行资源：model3.json + moc3 + 贴图 + 可选 exp3/motion3/physics3 + character.json
├─ dist/
│  └─ xiaojingtong-live2d-<ver>.zip  仅上述 character/ 内容，独立名称，不复用像素 xiaojingtong.zip
└─ reports/                      结构校验、Core 检查、实机验收记录（听雨汇总）
```

原则：

- ZIP 只含 `character/` 运行资源；**不放 runtime/**（DSH Go 固定内置 Cubism Web Framework 5-r.5 + Core 6.0.1，自定义 runtime 摘要不同会被整包拒收）、不放 PSD/工程/脚本/生成的 index.json。
- 不复制、不改皮内置鲸娘 `.moc3`；不使用第三方样例模型充当小鲸童；不伪造 moc3、不用普通 PNG/GIF 序列冒充 Live2D。
- 发布前先跑静态检查：`python tools/live2d_pack_check.py assets/live2d/dist/<包>.zip`（只做离线结构/引用/贴图/moc3 头版本核对，**不等于** Core 或客户端验收）。
- 通过后仍需：固定 Core 6.0.1 加载 + 真实参数/顶点/遮罩/动作表情检查 + DSH Go 伙伴小屋实机导入、显示、交互及切回鲸娘；结果写入 `VERIFICATION.md`，未实测前保持「未验收」。
- 许可：原创美术素材默认沿用项目约定 CC-BY-4.0（作者流萤/听雨等按实际稿），所用第三方开源工具按其许可证单独记录，不打包进角色 ZIP。
