# 小乐绘本的 Google Drive 审阅副本

在 Windows 上运行以下命令。源路径指向已存在的绘本仓库，程序默认读取 Google Drive 官方应用登记的本地镜像位置。若登记了多个镜像，用 `--destination` 指定其中一处镜像根目录下「小乐」的绝对路径。

```powershell
xiaole-sync.exe --repository "C:/path/to/xiaole"
```

每轮通过固定 HTTP 代理 `http://127.0.0.1:7897` 获取 `origin/main`，从该提交读取插画、图片素材和原格式 Markdown。文件内容以 Git blob 的原始字节复制和计算 SHA-256，Markdown 的原编码与字节顺序标记也随原件同步。Robocopy 只复制内容有变化的文件。删除、改名及镜像中的额外项以同一提交为准，清理限于官方镜像下的「小乐」。源获取或清单检查失败时跳过当轮。Google Drive 官方应用将本地镜像与云端同步。

登录自启动由 Windows 用户启动文件夹中的 WScript 入口以隐藏方式调用 `xiaole-sync.exe --background --repository "C:/path/to/xiaole"`。后台保持单实例，启动即同步，此后每十分钟同步一次。默认状态和日志位于 `%LOCALAPPDATA%/XiaoleDriveSync`。通过 `--state-dir` 可另选状态和暂存位置。后台 `sync.log` 仅记录有变化的增改删摘要及必要错误，连续同错合并，文件达 32 KiB 时从新记录开始。

Git 路径和对象清单按 Git 的 UTF-8 接口解析。Git 诊断默认按 UTF-8 解码，遇到本机 Git 输出旧编码时可用 XIAOLE_GIT_OUTPUT_ENCODING 指定实际编码。Robocopy 诊断采用其 Unicode 日志。同步状态兼容带 BOM 的 UTF-8、UTF-16 LE/BE；本程序新写的无 BOM UTF-8 状态有内部编码标记，可在不同环境设置下直接重读。旧的无标记状态默认按 UTF-8 读取；可用 XIAOLE_TEXT_ENCODING 显式指定 UTF-16LE、UTF-16BE、GBK 或 GB18030。BOM 和内部编码标记优先于该设置。更新状态保留原编码。无法解码时报告错误，新建状态及日志均用 UTF-8 无 BOM。

Windows 构建使用 `cargo build --locked --release --manifest-path tools/xiaole-sync/Cargo.toml --target x86_64-pc-windows-gnu`。将生成的 `xiaole-sync.exe` 部署到独立本机目录。更新时停止该进程，替换部署副本后重新启动。
