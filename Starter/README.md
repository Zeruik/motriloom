# MotriLoom Starter · 融训入门助手

[下载入门包 / Download Starter ZIP](https://github.com/Zeruik/motriloom/releases/download/starter-0.1.9/MotriLoom-Starter-0.1.9.zip) · 205115 bytes · SHA-256
`c5db02b96b4d38ee2ba516a8d4540b334b763118edeb6f30b74d819b22c9fbd0`

解压后先打开 **START.html**。基础练习需要本机 Python 3.12 和 Tk 图形环境，Windows 还需要 x64 版与 py 启动器。先用 Check 检查，再用 Setup 选择目录。缺组件时看 Prepare.html，按需手动获取官方文件。校验器只核对大小和摘要，不能验证发布者签名。3.12.10 仅供核对旧存档。请使用仍有安全维护的可信环境。无静默下载、全局设置、自启、附带运行库或模型。合成练习不需要 PyTorch。训练另备 pip 和对应平台的 CPU 文件。

Windows 使用 Check.cmd 和 Setup.cmd，Linux 在解压目录运行 `sh Check.sh` 和 `sh Setup.sh`。项目另存。关闭程序后，用外层 Setup 移除自己安装的副本。修改过的文件、项目和另装的训练扩展保留。Windows 独立桌面 Tk 自动化与 Debian 命令行已验。人工双击、Linux 图形界面及本包完整训练未验。

Extract and open **START.html**. Bring Python 3.12 with Tk and a desktop (Windows x64 also needs the Python launcher). Run Check, then Setup to choose a location. Prepare.html lists optional, manually selected official files. Offline checks compare size and SHA-256 only. The historical 3.12.10 reference is for archived copies. Use a maintained environment. No runtime, weights, automatic downloads, startup or global changes. Lessons need no PyTorch. CPU training requires separate pip and platform wheels. Close the app and use outer Setup to remove unchanged managed files. Projects, edits and optional dependencies stay. Tested via Windows Tk automation and Debian CLI. Manual double-click, Linux GUI and full training with this kit remain unverified.

GitHub 自动源码归档含构建源码，摘要与入门包不同。根目录 SHA256SUMS 仅覆盖原 Core 发行清单。GitHub source archives include the builder. The digest above applies only to the Starter asset. From the source root verify Starter/SOURCE-SHA256SUMS and rebuild with CPython 3.12 as follows.

```
python3.12 -ISB Starter/build/starter_build.py . MotriLoom-Starter-0.1.9.zip
```

MIT · TechABJ · zeruik@qq.com
