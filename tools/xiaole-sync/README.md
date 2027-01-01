# 小乐绘本的 Google Drive 审阅副本

在 Windows 上运行以下命令。源路径指向已存在的绘本仓库，程序默认读取 Google Drive 官方应用登记的本地镜像位置。若登记了多个镜像，用 `--destination` 指定其中一处镜像根目录下「小乐」的绝对路径。

```powershell
xiaole-sync.exe --repository "C:/path/to/xiaole"
```

每轮通过固定 HTTP 代理 `http://127.0.0.1:7897` 获取 `origin/main`，从该提交读取插画、图片素材和原格式 Markdown。Robocopy 只复制内容有变化的文件。删除、改名及镜像中的额外项以同一提交为准，清理限于官方镜像下的「小乐」。源获取或清单检查失败时跳过当轮。Google Drive 官方应用将本地镜像与云端同步。

登录自启动从 Windows 用户启动文件夹以隐藏方式调用 `xiaole-sync.exe --background --repository "C:/path/to/xiaole"`。后台保持单实例，启动即同步，此后每十分钟同步一次。默认状态和日志位于 `%LOCALAPPDATA%/XiaoleDriveSync`。通过 `--state-dir` 可另选状态和暂存位置。后台 `sync.log` 仅记录有变化的增改删摘要及必要错误，连续同错合并，文件达 32 KiB 时从新记录开始。

Windows 构建使用 `cargo build --locked --release --manifest-path tools/xiaole-sync/Cargo.toml --target x86_64-pc-windows-gnu`。将生成的 `xiaole-sync.exe` 部署到独立本机目录。更新时停止该进程，替换部署副本后重新启动。
