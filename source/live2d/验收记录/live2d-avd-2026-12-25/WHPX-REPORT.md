# WHPX / Android Emulator 硬件加速配置记录（历史记录）

时间：2026-12-25 重启后，第二次重启前。主机：Oreki-Desktop（Windows 11 专业工作站版 10.0.26300）。

## 只读核对（修改前）

- `Win32_ComputerSystem`: `HypervisorPresent=False`
- `Win32_Processor`: `VirtualizationFirmwareEnabled=True`、`VMMonitorModeExtensions=True`、`SecondLevelAddressTranslationExtensions=True`（SVM 已由用户开启）
- `Win32_OptionalFeature`: `HypervisorPlatform InstallState=2 (Disabled)`；`VirtualMachinePlatform=2`
- `emulator -accel-check` → `accel: 6`，`Android Emulator hypervisor driver is not installed on this machine`
- 当前 token：`BUILTIN\Administrators` 为 deny-only，普通进程非提升。
- Windows 内置 `sudo.exe`（inline 模式）可用；`sudo ... whoami` = `oreki-desktop\oreki`；通过 `sudo.exe powershell.exe -File ...` 实测 `elevated=True`。这是用户本次授权的合规管理员机制。

## 修改（仅一个 Windows 可选功能）

管理员 PowerShell（经内置 sudo 提升）执行：

```powershell
Enable-WindowsOptionalFeature -Online -FeatureName HypervisorPlatform -All -NoRestart
```

- `enable_exit=0`；`RestartNeeded=True`；之后 `Get-WindowsOptionalFeature` → `State : Enabled`；`Win32_OptionalFeature InstallState=1`。
- 没有启用 VirtualMachinePlatform、Hyper-V 等其他功能；没有安装 AEHD；没有关闭内存完整性/安全功能；未改 bcdedit/安全策略/模型/凭据；未重装 SDK；未新建 AVD。
- 脚本/日志：`C:\Users\Oreki\dsh-go-work\workspace\whpx-diagnose.ps1`、`whpx-enable.ps1`、`whpx-enable.log`。
- 启用后但重启前：`HypervisorPresent=False`，`emulator -accel-check` 仍返回 6 → 需要重启后生效（与 `RestartNeeded=True` 一致）。

## 当时的重启前协调状态

- 听雨：无后台构建/下载/AVD/ADB/GitHub 推送；不执行新的推送或写系统配置；等待重启后验证。
- 已通知房间其他成员保存并安全暂停，等待确认；不代用户自动重启。

## 当时拟定的重启后验证步骤

1. 只读验证：`Get-CimInstance Win32_ComputerSystem | Select HypervisorPresent` 应为 True；`emulator -accel-check` 应返回 WHPX 可用（不再是 6）。
2. 启动现有 AVD `deepy_api34`（`android-tools\avd\deepy_api34`）时不再使用 `-accel off`；由听雨按分工统一安排 AVD，与扶摇协调（他负责验收器实现），测试结束关闭 AVD。
3. 真实 Live2D 候选静态检查已 PASS（见 `deepy-boy-live2d-workbench\models\deepy-boy-live2d-preview.STATIC-CHECK.md`，ZIP SHA-256 `38c1384b…18cd1`），但 AVD/正式客户端实际验收仍 **NOT RUN**；待硬件加速可用后依次执行安装/启动/导入/交互/截图/logcat，并分别记录单页与正式客户端结果。
4. 若重启后仍报无 WHPX，再查 `HypervisorPlatform` 状态、Windows 更新/固件、`bcdedit` 的 hypervisorlaunchtype；不擅自使用 AEHD 或关闭安全功能。

## 后续结果

第二次重启后的 WHPX 可用性及 AVD 实际启动已记录于[旧原型冒烟测试](PROTOTYPE-SMOKE.md)。上述命令仅保留为历史配置与诊断依据，不要求当前设备重新启用功能或重启。

现行项目以静态绘本为主，Live2D 暂停。保留本页的原始参数、日志与复现依据，不要求重跑实验、补齐未测项或发布新版；恢复由作者另行决定。
