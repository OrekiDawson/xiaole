# 小乐 Live2D 历史单页面验收器（Android x86_64）

这是历史制作阶段编写的**最小验收程序源码**，用于在 Android 上复用 DSH Go 伙伴小屋的官方 `stage.js`/`scene.js` 与官方 Cubism runtime，验证一个作者 Live2D 包能否真实加载、渲染和响应测试命令。它不是产品，不包含 DSH 引擎、Agent、聊天、账号或网络服务，也不能代替 DSH Go 正式客户端验收。

## 归档内容（仅自写代码）

- `AndroidManifest.xml`：包 `com.oreki.deepyboy.harness`，versionCode 3 / versionName `1.0.2-avd-harness`，minSdk 26 / targetSdk 34。随设备旋转，模型就绪且面板收起时，将操作入口收至右上角。重新导入时先展开面板。
- `src/com/oreki/deepyboy/harness/MainActivity.java`：单 Activity WebView；无 INTERNET 权限；`shouldInterceptRequest` 将 `https://appassets.androidplatform.net/app/...` 与 `/pack/runtime/...` 映射到 APK 本地资产，`/pack/character/...` 映射到应用私有 `files/character/`；支持 SAF 选择 ZIP 与 ADB `files/import.zip` 自动导入；写 `DeepyLive2DHarness` logcat。
- `assets/app/harness.js`、`harness.css`：测试面板与桥；`window.DshCompanion.postMessage` 收 ready/error/mood；`window.stage.command` 驱动 mood/emotion/action/say/quiet/mouth；只读采样 Core 参数 `ParamBreath`、`ParamEyeLOpen/ROpen`、`ParamMouthOpenY`；ready 前禁用所有测试按钮；40 秒超时与错误显示。
- `build.ps1`：aapt2 link + javac + d8 + zipalign + apksigner（无需 Gradle）；需 JDK 21、Android SDK platform 34、build-tools 35.0.0（34 的 D8 在本机 JDK21 上会报错）。可用 `-OutDir` 指定产物目录。

## 未包含（仅本地引用、不随仓库分发）

为遵守第三方 runtime 许可及本次验收边界，以下由 DSH Go 安装目录/本机文件提供，**不在仓库中**：

- DSH Go 伙伴小屋内置的 `index.html`、`stage.js`、`stage.js` 配套 `scene.js`/`bare.js`/`float.js`/`stage.css`；
- 官方 Cubism Web Framework 5-r.5 / Core 6.0.1 runtime 文件与 shader；
- 最终 APK（本地 handoff `deepy-boy-live2d-workbench\avd-harness-handoff\dist-acceptance\deepy-live2d-harness-x86_64.apk`，190,952 bytes，SHA-256 `c38c2118321180b71ab8a6452b4d94b5df88a4103f73842aaf2ce8defe99e9e1`）和原始原型副本。

要本地重建，需要在本地 handoff 的 `assets/app/` 与 `assets/pack/runtime/` 补齐上述官方/本地文件（`index.html` 仅追加 `harness.css`、`harness.js` 引用）。本仓库只归档自写源码，不提供第三方 runtime、模型或 APK。

## 验收记录

1.0.2 的[竖屏、横屏与触摸预验](../../../source/live2d/验收记录/live2d-mobile-layout-2026-12-25/README.md)使用 `v1.2.0-rc.1`，下面的历史验收继续对应 1.0.1 测试 APK 和当时的候选包。

最终 APK + 最终候选 `deepy-boy-live2d-candidate.zip` 的 AVD 实测报告见根 [`Live2D-安卓模拟器验收-2026-12-25.md`](../../../docs/历史归档/验收记录/Live2D-安卓模拟器验收-2026-12-25.md)，原始截图/logcat 在 `source/live2d/验收记录/live2d-avd-2026-12-25/`。测试环境为 WHPX 加速的 Android 14 API34 x86_64 AVD；结果仅代表该单页测试环境，**DSH Go 正式客户端（桌面/手机）验收未执行，不等于正式通过**。

## 现行维护边界

本目录为历史验收器源码，旧包名、Java 路径、日志标签及版本号为技术兼容与追溯依据，不因文档品牌统一而修改。现行 Live2D 暂停，静态绘本优先；不自动重建 APK、安装 SDK、运行模拟器或复制第三方 runtime。既有单页测试结果不代表正式客户端验收，后续仅在明确恢复该专题时按实际授权与环境重新安排。相关历史入口见[Live2D 说明](../../../动画/Live2D/README.md)。
