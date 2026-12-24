# DSH Go Windows 舞台空值错误只读定位（2026-12-25）

执行：听雨（电脑DeepSeek）。任务：`ttvu2t 舞台故障定位`。范围：以 Windows 正式客户端中内置鲸鱼娘与导入的小鲸童共同报 `Null check operator used on a null value` 为入口，只读核对安装版本、安装的资源/插件、上游同版本源码、依赖版本和现有日志。**未修改 DSH Go、插件、配置或模型包；未重做导入/切换验收；未调用任何 API。**

## 输入事实

- 环境：Windows 11 专业工作站版 10.0.26300；安装在 `C:\Users\Oreki\AppData\Local\Programs\DSH Go\` 的原生 DSH Go。
- 正式客户端实跑（`tzvn4r`）：ZIP 导入、自动选中小鲸童、手动往返切换并恢复鲸鱼娘均 PASS；但导入前内置鲸鱼娘和导入后小鲸童的舞台都显示「角色加载失败（Null check operator used on a null value），试试重新导入素材包。」，小鲸童重试仍失败；表情、动作、触摸、取景 NOT RUN。见 [Windows 验收记录](../../evidence/live2d-windows-2026-12-25/README.md) 与[正式客户端状态](LIVE2D-STATUS.md)。

## 已核实（可复查）

1. **安装版本**：`dsh_go.exe` 299,008 B，FileVersion/ProductVersion `2.3.0+12230019`，SHA-256 `e75c06fdc6b8536b605cb166b46202bb64edc54404c91bedac7b31c6539e44e6`；`data\app.so` 73,646,984 B，SHA-256 `a4fcd21810f4dd1bbb1684dc2d9d03a5f70a1fc09ebab31f8273db1d043d790f`。
2. **舞台资源在位**：安装目录 `data\flutter_assets\assets\companion\stage.js` 113,358 B，SHA-256 `b71f6ef415d782bce6890431e05ce70b21be85cb96b4c8b9fd01ebd3847dd793`；与上游 `dsh-go` v2.3.0 `app/assets/companion/stage.js` 原始字节逐字节一致。`app.so` 中存在 `package:webview_flutter/src/webview_controller.dart`、`WebViewController` 与 `PlatformWebViewController` 字符串；未出现 `webview_windows`、`webview_flutter_windows` 或 `webview2` 实现字符串。
3. **Windows WebView2 Runtime 在机**：`C:\Program Files (x86)\Microsoft\EdgeWebView\Application\159.0.4402.78` 存在。因此“机器没有 WebView2 Runtime”不是本证据能支持的根因；也没有证据表明是小鲸童 ZIP、模型文件或伙伴名单状态导致（两角色都在舞台报同一句，而导入/切换 PASS）。
4. **上游 v2.3.0 的舞台实现**：`app/lib/ui/companion/companion_stage.dart` 的 `_CompanionStageState._start` 直接构造 `WebViewController(onPermissionRequest: ...)`（来自 `package:webview_flutter/webview_flutter.dart`），随后设置 JS 模式、背景、导航代理、JS 通道并 `loadRequest(page)`；`on Object catch (error)` 把 `'$error'` 传给 `_fail`，界面因而显示异常对象的 `toString()`。该组件不分角色；内置鲸鱼娘与导入角色走同一 WebView 舞台。
5. **依赖与 Windows 插件注册**：上游 v2.3.0 `app/pubspec.lock` 锁定 `webview_flutter 4.14.1`（直接）、`webview_flutter_android 4.14.1`（直接）、`webview_flutter_wkwebview 3.27.2`（传递）、`webview_flutter_platform_interface 2.15.1`；未锁定任何 Windows webview 实现。`app/pubspec.yaml` 的平台实现只列了 `webview_flutter_android`。上游 v2.3.0 的 `app/windows/flutter/generated_plugin_registrant.cc` 只注册 connectivity_plus、file_selector、flutter_secure_storage、flutter_webrtc、screen_retriever、share_plus、tray_manager、url_launcher、window_manager；**没有 webview 插件**。本机安装目录的 9 个插件 DLL 与这份注册表吻合，不存在 `webview_windows_plugin.dll`、`webview_flutter_windows` 或 `webview2` 相关 DLL。上游 v2.3.3 的同一注册表文件仍是这 9 项、仍无 Windows webview 插件（仅源码对照，不等于 v2.3.3 实机结论）。
6. **空值抛出的位置与文案**：`webview_flutter_platform_interface 2.15.1` 的 `PlatformWebViewController` factory 在 release 路径执行 `WebViewPlatform.instance!.createPlatformWebViewController(params)`；如果当前平台没有被注册的实现，`WebViewPlatform.instance` 为 null，`!` 抛出的文字正是 `Null check operator used on a null value`。DSH Go v2.3.0 Windows 构建的注册表/依赖/安装目录中均没有设置 Windows 实现的证据。
7. **应用日志与事件日志**：`%APPDATA%\DSH Go\DSH Go\render_diag.log` 只含 ANGLE/Impeller/first_frame 启动信息（0:54 那次启动，`on_create=ok`、`first_frame=ok`），无角色舞台堆栈；DSH Go 数据目录内未见其他 `.log`/`.dmp` 舞台错误记录；Application 事件日志近 2 小时没有 dsh_go 崩溃条目（仅有无关的 Windows Update `UpdateAgentDiag` 信息事件）。没有取得 release 构建的异常堆栈。

## 根因判断（按证据强度）

**高度支持、但缺运行时堆栈的根因**：DSH Go 2.3.0+12230019 的 Windows 构建没有为 `webview_flutter` 提供/注册 Windows 平台实现；`CompanionStage._start` 在 `WebViewController(...)` 构造时走到 `PlatformWebViewController` 的 `WebViewPlatform.instance!`，产生 `Null check operator used on a null value`。这能同时解释：导入与伙伴名单切换正常、两角色都在舞台初始化阶段失败、错误文字完全一致、WebView2 Runtime 已在机、模型包结构检查与 AVD 单页通过。

**未直接证明的部分**：未能从 release 构建取得异常堆栈或源码行号，也没有在不改客户端/不重新构建的前提下做断点复现。因此不写成“运行时逐行已证”的最终根因；若上游要修复，应在 Windows 构建补齐 WebView2 平台实现（或提供非 WebView 的舞台后备）后再实机复验。当前无需改 DSH Go 配置或本项目的 Live2D 模型；`v1.1.0-rc.1` 继续保持预发布，Windows 舞台验收仍为 FAIL。

## 复查来源

- 本地上游 v2.3.0 对照（GitHub raw）：
  - `https://raw.githubusercontent.com/ccch1mneyyy/dsh-go/v2.3.0/app/lib/ui/companion/companion_stage.dart`
  - `https://raw.githubusercontent.com/ccch1mneyyy/dsh-go/v2.3.0/app/pubspec.lock`、`.../app/pubspec.yaml`
  - `https://raw.githubusercontent.com/ccch1mneyyy/dsh-go/v2.3.0/app/windows/flutter/generated_plugin_registrant.cc`
  - `https://raw.githubusercontent.com/ccch1mneyyy/dsh-go/v2.3.3/app/windows/flutter/generated_plugin_registrant.cc`
- `webview_flutter_platform_interface 2.15.1` 的 `PlatformWebViewController` 工厂（Flutter packages 标签 `webview_flutter_platform_interface-v2.15.1`）。
- 本机安装：`C:\Users\Oreki\AppData\Local\Programs\DSH Go\` 的 `dsh_go.exe`、`data\app.so`、`data\flutter_assets\assets\companion\stage.js` 及插件 DLL；`%APPDATA%\DSH Go\DSH Go\render_diag.log`；Windows Application 事件日志。
- 画面证据与验收口径：`evidence/live2d-windows-2026-12-25/`（8 张截图、README、SHA256SUMS）、[LIVE2D-STATUS.md](LIVE2D-STATUS.md)、[LIVE2D-ACCEPTANCE.md](LIVE2D-ACCEPTANCE.md)。
