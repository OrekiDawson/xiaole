# 素材清单与验收规则

## 预期目录

`assets/full/` 用于完整伙伴版本，`assets/pixel/` 用于像素桌宠版本。每个版本至少交付以下语义素材：`idle`、`thinking`、`working`、`celebrate`、`error`、`sleeping`、`conducting`。

## 完整伙伴版本

完整伙伴使用官方伙伴小屋 Live2D ZIP。根目录必须包含 `character/character.json`；角色目录必须包含该 JSON 引用的模型、贴图和可选表情/物理文件；根目录必须包含 `runtime/`。不得只交付不可预览的源工程或将素材伪装成 Live2D。本项目当前没有 Live2D 成品：SVG 源稿只能用于后续制作，不能导入伙伴小屋。

## 像素桌宠版本

像素桌宠使用官方 `schema: 1` ZIP：根目录必须有 `pack.json` 和其引用的透明 PNG 精灵表。每一动作的画布尺寸、像素密度、锚点和帧时长必须在同一版本内一致。不得混入 JPEG 或带不透明白底的帧。

## 解析检查

交付时依次检查：

1. 所有引用路径存在，大小大于零。
2. PNG 可由标准解码器读取，颜色模式和透明通道符合预期。
3. 若有 JSON，必须可解析且路径均为相对路径、无目录穿越。
4. 每个状态至少有一帧；循环动作至少标明帧顺序和时长。
5. 随机抽检每个状态首帧，确认角色不变量符合 `CHARACTER.md`。
6. 使用本机官方 `pet_pack_check.py <解包目录> --compat-reactions` 检查像素包；再执行实际导入、显示和状态切换验证。

当前验收状态见 `VERIFICATION.md`。
