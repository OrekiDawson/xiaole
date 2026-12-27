# Mochi 源工程 1.2：动作与表情扩充

这是小鲸童 Live2D v1.2.0-rc.1 的动作/表情候选源工程。它在 v1.1.0-rc.1 的 `../mochi-project/deepy-boy.mochi/` 基线上，当时使用 Mochi Maker 0.1.1 的命令应用生成，未改原 50 层绑定、参数、贴图与旧动作/表情。

- 新增表情：`soft_smile`（柔和微笑）、`drowsy`（困倦）、`singing_joy`（开心哼唱）。
- 新增动作：`cozy_idle`（7.2s 循环自然待机）、`curious_glance`（4.2s 好奇张望）、`sleepy_nod`（5.6s 困倦点头）、`hum_soft`（6.4s 循环无声哼唱）。
- 命令：`../rig/motion-pack-01-commands.json`；可把它应用到 v1.1.0 基线副本重新得到本工程（Mochi Maker 0.1.1 的 `run`、`validate --export`、`export --moc-version 6 --atlas 4096 --stem deepy-boy`）。
- 候选包：`动画/Live2D/dist/xiaojingtong-live2d-1.2.0-rc.1.zip`，722,337 B，SHA-256 `973a4247223a6b6abd9fe97da08e2615de6f0bc6aed6f6392c839f9f0417c8c8`。
- 验证、AVD 真实截图与边界：`技术资料/制作验证/live2d-motion-pack-2026-12-25/README.md` 与 `core-runtime-report.json`。该包仍为历史候选；后续 Windows 正式客户端已复验导入与名单切换，舞台显示失败，状态联动及动作表情未运行；详见[复验记录](../../../技术资料/制作验证/live2d-windows-2026-12-25/recheck-v1.2.0/README.md)。Android 正式客户端未运行，不含音频、真实歌声对轨、道具互动或新分层。

工程中不含临时 `.mochi-cache` 或凭据。

Live2D 暂停，源工程、旧包及复现命令原样保留，不要求重新导出、运行测试或发布。品牌重封装候选与旧包的区别见[Live2D 归档](../../../动画/Live2D/README.md)。
