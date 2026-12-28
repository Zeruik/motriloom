![MotriLoom](motriloom.svg)

# MotriLoom Core · 融训 0.1.3

**MIT 源码预览 · MIT source preview**

用虚构的传感器和视觉特征表练习分组、时间对齐、离线训练和模型回读。软件不连接设备，不下发控制指令。这个版本新增第一课、官方依赖下载表、内存不足时的恢复步骤和校验清单。训练算法沿用 0.1.2。

Learn grouped splits, timing and offline model evaluation with fictional sensor and visual feature tables. No device control. This documentation-focused preview adds a first lesson, pinned dependency links, memory recovery steps and checksums. Training code is unchanged from 0.1.2.

## 第一课 · Start here

[固定版本 ZIP](https://github.com/Zeruik/motriloom/archive/refs/tags/v0.1.3.zip) · [tar.gz](https://github.com/Zeruik/motriloom/archive/refs/tags/v0.1.3.tar.gz) · [中文教师指南](MotriLoom-Core/FIRST-LESSON.md) · [Bilingual guide](MotriLoom-Core/README.md)

1. 完整解压，打开 MotriLoom-Core 里的 First-Lesson.html。离线阅读无需 Python。运行应用需要本机已有 CPython 3.12 和 Tk。Windows 还需 Python 启动器。
   Extract the entire archive. Open First-Lesson.html in a browser for offline instructions. The application requires local CPython 3.12 and Tk, plus the Python launcher on Windows.
2. Windows 使用 Setup.cmd 复制到自选目录，再运行 MotriLoom.cmd。Linux 桌面可在解压目录运行 MotriLoom.sh，或用 Setup.sh 建立单独副本。把项目放在程序目录之外。
   On Windows use Setup.cmd then MotriLoom.cmd. On Linux use MotriLoom.sh in the extracted folder or Setup.sh for a separate copy. Store projects separately.
3. 先选「创建合成示例」。核对 timestamp_ms、ms、subject、session 和 terrain，保持可见时间为空。应得到 8/2/2 个分组。真实可见时间未知，不能推断实时性能。
   Start a synthetic lesson. Check timestamp_ms, ms, subject, session and terrain. Leave visibility blank. Expect 8/2/2 groups. Unknown visibility cannot establish real-time performance.
4. 需要训练时才使用 [可选 CPU 下载表](MotriLoom-Core/CPU-LINKS.md)。仅在授权联网时自行下载对应平台 13 个文件，保存到同一文件夹，再在训练页选取。需要 pip。程序按锁定哈希检查并在副本内离线安装。无自动下载或系统级安装。
   For optional training, choose the 13 wheels for your platform and keep them together. Select the folder in Train. Installation uses pip, checks pinned hashes and stays inside the application copy.

## 实测与限制 · Evidence and limits

- **Windows**　0.1.3 源码的安装入口和合成示例使用自动化 Tk 控件验收。0.1.2 的本地测试副本曾用 6 个合成主体完成 CPU 三轮训练、暂停与恢复。低内存拦截导出后，重新打开项目完成留出评估、导出及独立回读。固定探针差为 0，仅说明回读一致。没有人工双击或干净虚拟机验收。
- **Debian 13 x86-64**　0.1.2 源码在托管虚拟显示下使用 CPython 3.12.16、Tk 9.0.5，验证了用户目录安装、MotriLoom.sh 窗口、内置例与独立检查。手工按清单移除时保留了独立项目和新增文件。Linux 便携包、CPU 训练和实体机均未验。
- **跨工具**　0.1.2 用 [Kinet 合成样例](https://github.com/Zeruik/Kinet/blob/41ad33527303bb91d1bd7285a3f1f6a3f241a5f9/examples/figure-eight.csv) 转换为共同时钟双表，405 条观测与 205 条视觉记录产生 400 次匹配。比较前必须逐组核对，不能直接沿用分数。

Windows 0.1.3 checks used automated Tk controls. Earlier Windows 0.1.2 synthetic tests covered CPU checkpoint recovery and export after a low-memory stop. The matching probe only verifies reload consistency. The Debian 13 test used 0.1.2 source on a virtual display, with manual removal. No new training, manual double-click, clean Windows VM, Linux training or portable Linux validation. Check split membership before comparing evaluations across tools.

## 校验与许可 · Verification and licensing

按 [SHA256SUMS](SHA256SUMS) 核对解压后的每个文件，清单本身除外。核心安装时使用 [core-files.json](MotriLoom-Core/core-files.json)。GitHub 可能重新压缩归档，不能套用其他 ZIP 的整包哈希。
Verify extracted files against SHA256SUMS, excluding the checksum list itself. On Linux, run `sha256sum -c SHA256SUMS` from the extracted root. GitHub archives can be recompressed.

[MIT](LICENSE) · [第三方说明 / Notices](MotriLoom-Core/NOTICE.md) · [SBOM](MotriLoom-Core/SBOM.json)

© 2026 TechABJ · zeruik@qq.com
