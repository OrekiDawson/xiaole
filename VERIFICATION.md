# 验证记录

日期：2026-12-24

## 环境

- Windows 本机已安装 DSH Go：`dsh_go.exe` 2.3.0+12230019。
- 已检查官方内置资源：`assets/skills/pet-theme/`、`assets/skills/dsh-go-guide/zh-06-pets.md`、`assets/companion/whale-girl.zip` 与内置 `assets/pets/*/pack.json`。

## 已完成

- 文本交付物存在：角色说明、状态映射、素材验收清单、兼容性声明。
- `official-config/COMPATIBILITY.json` 为有效 JSON。
- 已验证官方像素宠物格式：`schema: 1`，`pack.json` 引用 PNG 精灵表；官方文档规定从 **设置 -> 宠物 -> 导入** 导入。
- 已验证官方完整伙伴参考包：`whale-girl.zip` 具有 `character/character.json`、模型/贴图和 `runtime/` 目录。
- 已验证本机提供专用像素包校验器：`assets/skills/pet-theme/pet_pack_check.py`，官方建议带 `--compat-reactions` 执行。

## 未执行的项目及原因

- 未导入 DSH Go：像素桌宠成品 ZIP 尚由对应素材任务制作中。完整伙伴没有已编译 Live2D 成品，SVG 设计源稿不能导入。
- 未验证角色显示和状态切换：等待像素 ZIP 到位；不会通过修改安装目录、内置角色或核心源码模拟导入。

## 结论

本交付已对应当前安装版本的官方导入机制；待像素素材 ZIP 到位后，须补充解析、导入、显示和状态切换的端到端结果。完整伙伴版受限于缺少已编译 Live2D 模型，未交付且未验收。
