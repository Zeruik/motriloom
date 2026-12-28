![MotriLoom](motriloom.svg)

# MotriLoom Core · 融训 0.1.4

**MIT 源码预览 · MIT source preview**

用合成的传感器和视觉特征表练习分组、时间对齐、训练和模型回读。0.1.4 分块准备窗口，训练中可检查内存和停止请求。打开原项目就能看到已保存的轮数。全程离线分析，不连接设备。

Practice grouping, alignment and offline training with synthetic sensor and visual features. Version 0.1.4 prepares windows in blocks, checks for low memory and stop requests during training, and shows completed epochs when you reopen a stopped project. No device control or bundled runtime.

## 第一课 · Start here

[固定版本 ZIP](https://github.com/Zeruik/motriloom/archive/refs/tags/v0.1.4.zip) · [tar.gz](https://github.com/Zeruik/motriloom/archive/refs/tags/v0.1.4.tar.gz) · [中文教师指南](MotriLoom-Core/FIRST-LESSON.md) · [Bilingual guide](MotriLoom-Core/README.md)

1. 完整解压，打开 MotriLoom-Core 里的 First-Lesson.html。离线阅读无需 Python。运行应用需要本机已有 CPython 3.12 和 Tk。Windows 还需 Python 启动器。
   Extract the entire archive. Open First-Lesson.html in a browser for offline instructions. The application requires local CPython 3.12 and Tk, plus the Python launcher on Windows.
2. Windows 使用 Setup.cmd 复制到自选目录，再运行 MotriLoom.cmd。Linux 桌面可在解压目录运行 MotriLoom.sh，或用 Setup.sh 建立单独副本。把项目放在程序目录之外。
   On Windows use Setup.cmd then MotriLoom.cmd. On Linux use MotriLoom.sh in the extracted folder or Setup.sh for a separate copy. Store projects separately.
3. 先选「创建合成示例」。核对 timestamp_ms、ms、subject、session 和 terrain，保持可见时间为空。应得到 8/2/2 个分组。真实可见时间未知，不能推断实时性能。
   Start a synthetic lesson. Check timestamp_ms, ms, subject, session and terrain. Leave visibility blank. Expect 8/2/2 groups. Unknown visibility cannot establish real-time performance.
4. 需要训练时才使用 [可选 CPU 下载表](MotriLoom-Core/CPU-LINKS.md)。仅在授权联网时自行下载对应平台 13 个文件，保存到同一文件夹，再在训练页选取。需要 pip。程序按锁定哈希检查并在副本内离线安装。无自动下载或系统级安装。
   For optional training, choose the 13 wheels for your platform and keep them together. Select the folder in Train. Installation uses pip, checks pinned hashes and stays inside the application copy.

## 内存不足时 · If memory runs low

等程序显示已停止，再关闭窗口。等内存充足后，点「继续项目」选择原来的 project.motriloom，再点「开始或恢复线性基线」。例如显示已保存 1 轮，第 2 轮会从头计算。若已完成训练，只需重试尚未完成的导出或回读。请保留整个项目文件夹。

Wait for the stopped status. When memory is available, reopen the original project.motriloom and choose Start or resume. With one saved epoch, training repeats epoch two from the beginning. After training, retry only the pending export or verification. Keep the whole project folder.

启动 CPU 工作前要求至少 1.25 GiB 可用内存。训练时检查 512 MiB 余量，大数组分配前另计窗口空间。1 MiB 预算仅限制归一化的两块主要临时数组，完整输入和结果仍占内存。解析和单批计算期间停止可能需要等待。

CPU operations require at least 1.25 GiB available at startup. Training checks a 512 MiB reserve plus space for upcoming window allocations. The 1 MiB scratch budget covers the two main normalization buffers only. Input and output arrays still consume memory. Parsing and individual batches can delay cancellation.

## 实测与限制 · Evidence and limits

以下测试使用与此预览相同的四个改动模块和合成数据。结果只验证流程。 / Tests used the same four updated modules and synthetic records. They measure workflow correctness only.

- **Windows**　12 组合成记录、64 步窗口、步长 1，按旧新新旧顺序各用独立进程。968 个窗口的特征、标签、引用和划分摘要一致。准备阶段平均进程峰值工作集从 53.51 降至 47.38 MiB。第 2 轮第 8 批后注入低内存读数，Tk 自动重开确认第 1 轮已保存。Windows 本机续训、人工双击与干净虚拟机待验。
  Two fresh processes per version averaged 53.51 and 47.38 MiB peak working set during preparation. All 968 windows matched across versions. These small runs do not measure training memory. Automated Tk reopening confirmed one epoch saved after an injected low-memory reading in epoch two. Windows continuation, manual launch and clean VM checks remain pending.
- **Debian 13 x86-64**　用户目录安装、虚拟显示下启动与 Tk 示例通过。独立源码副本使用锁定 CPU 扩展，种子 42，批量 32，3 轮。第 2 轮中断后重算与连续训练的逐轮损失、验证值和导出权重一致，独立回读最大绝对差均为 0。12 人员组隔离为 8/2/2，2136 条可见时间未知。未验证安装副本完整图形训练流程或实体 Linux 桌面。
  User installation and Tk review ran on a virtual display. Separate source workers used locked CPU dependencies, seed 42 and batches of 32. Restarting after simulated pressure during epoch two matched all three epochs of uninterrupted training, including validation losses and exported weights. Both reload probes had zero absolute error. Visibility was unknown for 2,136 records. Full installed GUI training and physical Linux desktops remain unverified.

## 校验与许可 · Verification and licensing

按 [SHA256SUMS](SHA256SUMS) 核对解压后的每个文件，清单本身除外。核心安装时使用 [core-files.json](MotriLoom-Core/core-files.json)。GitHub 可能重新压缩归档，不能套用其他 ZIP 的整包哈希。
Verify extracted files against SHA256SUMS, excluding the checksum list itself. On Linux, run `sha256sum -c SHA256SUMS` from the extracted root. GitHub archives can be recompressed.

[MIT](LICENSE) · [第三方说明 / Notices](MotriLoom-Core/NOTICE.md) · [SBOM](MotriLoom-Core/SBOM.json)

© 2026 TechABJ · zeruik@qq.com
