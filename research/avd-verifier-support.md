# Android x86_64 AVD Live2D 单页验收器：技术支援

> 疏影（dsh） · 2026-12-25
> 分工：GPT-6.2（流萤/扶摇）主导验收器实现；本文件与 `research/avd/adb_acceptance.py` 供其复用/听雨执行自动化。本文只做技术支援，不修改 DSH Go 仓库或正式客户端。
> 重要：单页面验收通过只说明模型在该最小测试环境中运行，**不等同于 DSH Go 正式客户端导入验收通过**。

## 1. 先决条件：AVD 必须有 x86_64 主机

- 用户截图的 Redmi K70（Snapdragon 8 Gen 2、Android 16、arm64）是**真机**；本机没有 Android SDK、Java、ADB 或 emulator（已查），也不能在 arm64 手机里直接跑 x86_64 AVD（会落入转译，且无虚拟化/KVM）。
- AVD 请放在 **x86_64 Windows/Linux 主机**（如 Oreki-Desktop Windows）上，用 Android Studio 的 Device Manager，或 Android 命令行工具。先确认主机启用虚拟化（Windows：Windows Hypervisor Platform / Hyper-V；`emulator -accel-check`）。
- API 镜像建议 Android 16 / API 36 x86_64（与目标手机同代）；若该镜像不可用，选可用的 API 35+ x86_64 并在报告写实际版本。不需要 Google Play 镜像；`google_apis` 即可。
- 建议命令（路径按本机 Android SDK 调整）：

```powershell
$sdk = "$env:LOCALAPPDATA\Android\Sdk"
& "$sdk\cmdline-tools\latest\bin\sdkmanager.bat" `
  "platform-tools" "emulator" `
  "platforms;android-36" `
  "system-images;android-36;google_apis;x86_64"
& "$sdk\cmdline-tools\latest\bin\avdmanager.bat" create avd `
  -n live2d_x86_64 -k "system-images;android-36;google_apis;x86_64" -d pixel_7
& "$sdk\emulator\emulator.exe" -list-avds
& "$sdk\emulator\emulator.exe" -avd live2d_x86_64 -no-snapshot -no-boot-anim -gpu swiftshader_indirect
# 另开终端：
& "$sdk\platform-tools\adb.exe" wait-for-device
& "$sdk\platform-tools\adb.exe" shell getprop ro.product.cpu.abi   # 必须是 x86_64
& "$sdk\platform-tools\adb.exe" shell getprop ro.build.version.sdk
```

- WebGL：DSH Go 舞台需要 WebGL（`stage.js` 用 WebGL2/WebGL 建 canvas）。先在 AVD 上确认 WebView 支持 WebGL；若 `-gpu host` 花屏/不支持，改 `-gpu swiftshader_indirect`；记录实际 GPU 和 WebView 版本。不要因为画面空白就判断模型有问题。
- 没有 x86_64 主机/虚拟化时，x86_64 AVD 路线不可行；请明确报告阻塞，不要把 ARM 转译环境的结果写成 x86_64 AVD 通过。
- ADB 在主机上（不是手机 Ubuntu 里）；`01-` 之外的外部网络无需开启。测试程序本身不得包含 DSH 引擎、Agent、聊天、账号、网络服务。

## 2. 复用 DSH Go 的实际 Live2D 渲染

DSH Go 的伙伴舞台实际是 **WebView + `stage.js` + Cubism Web Framework 5-r.5 + Core 6.0.1**，不是 Flutter 原生 Live2D 插件。验收器最省事、最忠实的复用方式是保留同一个 WebView 页面和同一份 JS/运行库/模型目录约定：

```
assets/
  companion/                 # 从 DSH Go v2.3.3 app/assets/companion 复制
    index.html
    stage.css
    scene.js
    stage.js
    bare.js
    float.js
  pack/
    character/               # 候选模型的 character/（model3/moc3/贴图/character.json）
    runtime/
      live2dcubismcore.min.js   # Core 6.0.1
      cubism-framework.js       # 由 DSH Go tooling/companion/framework-entry.ts 构建
      shaders/...               # Cubism Web Framework Shaders/WebGL
```

- `stage.js` 固定读取 `new URL('../pack/', location.href)`，即页面在 `assets/companion/index.html`、包在 `assets/pack/`；`character/` 和 `runtime/` 是相对路径。保持这个结构即可直接复用，无需修改 DSH Go 源码。
- **运行库不在 DSH Go 仓库里**。用官方 SDK 下载并在本机构建：
  - SDK：`https://cubism.live2d.com/sdk-web/bin/CubismSdkForWeb-5-r.5.zip`，SHA-256 `67064a7f…df06ba0`（与 DSH Go `tooling/companion/fixtures/live2d-core-sources-v1.json` 一致）。
  - Core 路径：`CubismSdkForWeb-5-r.5/Core/live2dcubismcore.min.js`（6.0.1）。
  - Framework 路径：`CubismSdkForWeb-5-r.5/Framework/`，用 DSH Go 的 `tooling/companion/build-pack.mjs`（需要 Node/npx esbuild）打包为 `runtime/cubism-framework.js`；`build-pack.mjs` 同时会复制 Shaders/WebGL 和 license。示例（在 DSH Go 源码的副本上，不提交到上游仓库）：

    ```sh
    node tooling/companion/build-pack.mjs \
      --core .../CubismSdkForWeb-5-r.5/Core/live2dcubismcore.min.js \
      --framework .../CubismSdkForWeb-5-r.5/Framework \
      --character <候选 character 目录> \
      --config <character.json> \
      --out /tmp/live2d-test-pack.zip
    ```

    解包后把 `runtime/` 与 `character/` 放到 `assets/pack/`。也可只复用 `runtime/`，模型由验收器的导入逻辑提供。
  - **不要把 Core/Framework 放进角色包/发布 ZIP**；它们只用于验收器私有构建，许可与 DSH Go 的 runtime 许可自行遵守（Core/Framework 是 Live2D 专有/Open Software License；DSH Go 仓库 AGPL-3.0，复用其 `stage.js` 的测试程序保持私有并附声明，不公开分发）。
- WebView 不能直接 `fetch` `file://` 的 shader/model。DSH Go 为此在本机 **loopback HTTP** 服务器上以每次随机 token 提供 `app/`（来自 assets）和 `pack/`（安装目录）。验收器可选：
  1. 最贴近实际：复用 `companion_server.dart` 的小型 **127.0.0.1 临时端口** 服务器（只监听回环、随机 token、只服务白名单文件），不是外部网络服务；或
  2. 用 AndroidX `WebViewAssetLoader` / `shouldInterceptRequest` 从 assets/内部存储提供 `https://appassets...` 页面和 pack（需要确认 WebView 里 `fetch` 和 shader 加载正常）。
  
  无论哪种，验收器不得访问外部网络。若选择 loopback 服务器，请在报告写明这是本地资源服务，不是 DSH 引擎/网络功能。
- 页面需要的事件桥：`stage.js` 向 `window.DshCompanion?.postMessage(...)` 发送 ready/mood/touch/error 等；测试页面可提供一个 stub 把事件记录到控制台或 UI，不必实现 DSH 的 Flutter 端。页面启动后 `window.stage.command({type, ...})` 就是 DSH Go 用的同一指令入口。

### 2.1 实际可用的指令/按钮

来自 `stage.js` 的 `commands`（v2.3.3）：

- `mood`: `{type:"mood", mood:"idle"|"listening"|"thinking"|"speaking"|"sleeping"}`
- `emotion`: `{type:"emotion", name:"calm"|"happy"|"shy"|"sad"|"angry"|"surprised"|"confused"|"smug"|"sleepy"|"worried"|"dizzy", hold?:ms, native?:true}`
- `action`: `{type:"action", name:"nod"|"nodSmall"|"shake"|"tilt"|"tiltLeft"|"lookUp"|"recoil"|"duck"|"sway"|"stretch"|"yawn"|"hop"|"tail"|<模型 motion 名>, native?:true}`；`hop` 是 JS 弹跳，不是模型 motion；`tail` 仅尾参数；`wave` 需作者提供 `character.json.actions.wave` 或模型 motion。
- `say`/`loudness`/`mouth`/`quiet`/`beat`：口型；`vitals`：valence/energy/closeness；`activity`：snack/play/rest；`adapter`：重新读 adapter；`pause`/`resume` 等。
- 测试按钮的“状态”标签请按**实际支持的** mood/emotion/action 做；`working/完成/异常` 不是 room 的官方自动状态，只能作为模型 motion/exp/作者 action 的试播按钮，并在 UI/报告注明“模型动作试播，不等于 DSH Go 自动状态”。`idle` 可对应自动待机；`thinking/listening/speaking/sleeping` 是 mood；`完成` 可试播 `happy`/`nod`/模型 motion；`异常` 可试播模型 motion/`confused`；不要伪造“宿主状态自动触发”。
- 眨眼、呼吸是舞台每帧自动驱动，没有 `stage.command` 直接开关；若验收器要有“眨眼/呼吸”测试按钮，可在**测试页**额外加一个参数覆盖/调试钩子（例如读取 `window.stage.debug().model`，它暴露 `core`、`set`/`add`/`has`/`range` 方法，可在测试页内直接设置标准参数并观察顶点/截图），并把这类测试标为“参数注入测试”，不要当作 DSH Go 的自动行为。口型用 `mouth`/`say` 测试。
- 表情/动作按钮还可调用模型自己的 `.exp3.json`/`.motion3.json` 名（`emotion`/`action` 的 `native:true` 或直接 `action` 的未知模型 motion 名）；清单来自 `ready` 事件的 `expressions`/`motions` 或直接读 model3。只列出真实加载到的资源。
- 触摸测试：在 WebView 内部模拟指针事件可能受实现影响；更直接的是 ADB 对页面点击/滑动（或测试页 JS 调用 `window.stage.command` 触发的 emotion/action 只能测命令，不测 DSH Go 的触摸分区）。如果需要测头/脸/身体分区，可在测试页加与原 `stage.js` 相同的 pointer 事件或直接对 canvas 使用 ADB 手势；记录测试方式与 DSH Go 正式触摸路径的差异。

## 3. 导入自定义模型

验收器要求“支持导入自定义 Live2D 模型”，最简可行路径：

- Android 端文件选择（SAF/ACTION_OPEN_DOCUMENT）选一个 ZIP；检查根/一层文件夹中 `character/` 或模型 `.model3.json`；解包到 app 内部目录（如 `files/character/`）。**不要解压到应用外或执行内容；拒绝 `..`、绝对路径、符号链接、脚本/HTML/未知扩展名**，只保留模型所需数据文件。大小范围可按 DSH Go 本地限制做最小检查（≤400MB/≤4000 文件；不要包含 `runtime/`，测试器运行时自带）。
- WebView 的页面加载逻辑需让 `pack/character/` 指向当前导入目录；可用 `WebViewAssetLoader`/`shouldInterceptRequest` 把内部目录映射到受控 URL，或用第 2 节的回环小服务器，禁止外部网络。
- 为 ADB 自动化，建议同时提供“通过 **已知路径** 或 **ADB push 到 Downloads** 后从应用内选择”的入口；文件选择器本身在 AVD 上可操作，但自动化脚本可能识别不到系统选择器文本。验收前先手工选定一次，或把候选 `character/` 直接预置到 assets 后以“重新加载”测渲染；报告需写明模型来源（预置 vs UI 选择）和是否覆盖真导入路径。
- 单页验收使用与 DSH Go 相同的 `character/` 数据文件（不能带 runtime），这样模型能同时用于两处验收；不要为了验收器加入 DSH Go 不接受的文件。

## 4. 构建 x86_64 APK

- 若验收器是 **Java/Kotlin + WebView**（推荐，最轻、无原生 ABI 依赖）：APK 内没有 `lib/` 原生库，本身即可在 x86_64 AVD 和 arm64 真机运行；核对 `unzip -l app.apk | grep '^lib/'` 为空（或只有 x86_64）。确保 `android:usesCleartextTraffic` 需要的本地回环（If used）与外网权限最小化；不申请网络权限更好（若回环服务器在本地 127.0.0.1 仍需要 INTERNET? Android 对 localhost 的 http 也受 usesCleartextTraffic/INTERNET 影响；优先用 WebViewAssetLoader/请求拦截以避免网络权限）。
- 若用 Flutter：`flutter build apk --release --target-platform android-x64`（或 `--split-per-abi` 取 `app-x86_64-release.apk`）；确认无 `lib/arm64-v8a`；Flutter 依赖的 WebView 插件和使用方式需最小化，不加 DSH 引擎/聊天/账号代码。
- APK 只做验收：不连网、不装 DSH Go、不写用户数据、不接付费服务。构建工具/版本、包名、Activity 名记录到操作记录。
- 许可：测试页/复用的 `stage.js` 来自 DSH Go（AGPL-3.0）——本测试程序保持私有、附来源与许可说明，不公开发布；Live2D Core/Framework 的许可随 SDK；不把 runtime 打包进角色交付 ZIP 或公开 Release。APK 如包含 Core，仅作为私有验收器，不上架。

## 5. ADB 自动化（已备脚本）

脚本：`research/avd/adb_acceptance.py`（Python 3 标准库，无第三方依赖；`--adb` 指定主机 ADB）。
示例计划：`research/avd/plan.example.json`（按钮文字按最终验收器 UI 修改；找不到文字时先看 `ui-last.xml` 或用 `tap_xy`）。

```powershell
python research\avd\adb_acceptance.py `
  --apk app-x86_64.apk `
  --package com.example.live2dverifier --activity .MainActivity `
  --plan research\avd\plan.json --out artifacts `
  --adb "$env:LOCALAPPDATA\Android\Sdk\platform-tools\adb.exe"
```

脚本会：检查 adb/ABI/Android/WebView 版本 → 检查 APK 原生 ABI → `adb install -r` → 启动（`am start` 或 monkey）→ 清 logcat → 按计划 `wait_text`/`tap_text`/`tap_desc`/`tap_xy`/`sleep`/`screenshot`/`dump`/`key` → 保存 `screenshots/*.png`、`run.json`、`logcat.txt`、`resumed-activity.txt`、UI XML；任何一步失败保存 `FAIL_*.png`/`.xml` 并非零退出。它不判断画面是否正确，也不声称通过；验收人需逐张看截图并与模型参数/动作对应。

- 如果按钮在 Android UI 树里不可见（WebView 常见），用 `tap_xy`（先截图/UI dump 定坐标）或让验收器把测试按钮做成原生 Android 控件；也可在测试页用 JS 暴露按钮。不要用脚本去操作/读取 DSH Go 自身界面。
- 如果验收器用 Chrome DevTools 远程调试（仅测试），可在报告写明端口/版本；不要求、不作为必要条件。不要在 APK 中留下调试端口到公开网络。
- ADB 操作仅限 AVD；测试前后确认 `adb devices` 的 serial 是 AVD，避免误操作真机/用户手机。

## 6. 验收记录模板

记录：AVD 名称、Android/API、ABI=`x86_64`、主机/虚拟化、GPU(-gpu 参数)、WebView 版本、APK 路径/大小/SHA-256/包名/Activity、测试模型 ZIP/character 哈希、来源（预置/导入）、是否使用本地回环服务、按钮/指令清单、各步骤截图、ADB 日志、成功/失败细节。**明确“单页验收 ≠ DSH Go 正式客户端验收”**；正式客户端的伙伴小屋导入/触摸/切回鲸娘仍需 `research/live2d-interaction-matrix.md` §6 的独立验收。

## 7. 当前我方可交付/待对方确认

- 已备：本技术支援说明、ADB 自动化脚本与示例计划。未在手机上运行 AVD（无 x86_64 主机/SDK），未构建 APK、未取得 AVD 测试截图。
- 需 GPT/听雨确认：AVD 宿主是否有硬件虚拟化与 Android SDK/系统镜像；验收器的包名/Activity/按钮文本/是否需要本地服务器；模型候选 `character/` 路径与是否已通过 Core 6.0.1 加载。收到这些后，我可在主机侧运行/调整 ADB 计划并整理截图/日志/验收记录交给听雨入库。
