![MotriLoom](motriloom.svg)

# MotriLoom Core · 融训 0.1.2

**MIT 源码预览 · MIT source preview**

用虚构的传感器和视觉特征表学习多模态数据检查与离线训练。示例按人员分组，方便教师演示为什么相邻窗口不能随机跨集。仅供离线观察，不连接设备或生成控制指令。

Teach offline analysis with synthetic sensor and visual feature tables. The lesson groups records by person before windowing. No hardware control or deployment.

## 从合成示例开始 · Start with a synthetic lesson

1. Windows 需本机已安装 Python 3.12、Tk 和 Python 启动器。下载并完整解压 [源码](https://github.com/Zeruik/motriloom/archive/refs/tags/v0.1.2.zip)，进入 MotriLoom-Core，双击 Setup.cmd，再打开安装副本里的 MotriLoom.cmd。
   On Windows, provide Python 3.12 with Tk and the Python launcher. Extract the archive, open MotriLoom-Core, run Setup.cmd and launch MotriLoom.cmd from the installed copy.
2. 创建合成示例，选择 timestamp_ms 和 ms，核对标签后查看分组。基础版支持 CSV、TSV 和扁平 JSONL。视频请先转换为带时间戳的特征表。
   Create a synthetic lesson, select timestamp_ms and ms, then confirm the labels and inspect the split. Use CSV, TSV or flat JSONL with timestamped visual features.
3. [双语指南与可选 CPU 安装 / Guide and optional CPU setup](MotriLoom-Core/README.md) · [SBOM](MotriLoom-Core/SBOM.json) · [第三方说明 / Notices](MotriLoom-Core/NOTICE.md)

## 两表检查 · Two-table review

依次选择观测表和视觉特征表，核对采集与可见时间的共同时间轴和单位。确认后检查迟到、未知与分组。split-review.json 包含组标识，请留在本机。跨工具比较前逐组核对，不能直接复用评估结果。

Select observations first and visual features second. Confirm both clock mappings. Keep split-review.json private and compare assignments before using external evaluations.

Windows 安装副本通过自动化 Tk 控件验证。使用[固定合成轨迹](https://github.com/Zeruik/Kinet/blob/41ad33527303bb91d1bd7285a3f1f6a3f241a5f9/examples/figure-eight.csv)离线转换为共同时钟双表。F01 与 F02 设为同一虚构主体，其余各自独立。405 条编码器观测、205 条视觉记录、400 次匹配。主表可见时间清空后未知从 0 变为 405。独立进程回读一致。内置 12 组示例划分为 8 / 2 / 2。未在本版重训，旧版 CPU 合成结果仅说明旧版流程。Linux 与人工双击未验。CPU 训练另需本地审核的 wheel 目录和 pip。

Automated Windows Tk tests used two converted tables on a shared clock with four fictional subjects across five trajectories. All 205 visual records missed their first eligible tick but later reuse produced 400 matches across 405 observations. Removing the primary visibility mapping raised the unknown count from zero to 405. An independent process reproduced the report. No new model training, Linux validation or manual double-click test. Optional CPU training requires pip and separately reviewed offline wheels.

## 校验 · Integrity

GitHub 自动归档请解压后按 [core-files.json](MotriLoom-Core/core-files.json) 逐项核对核心目录的 SHA-256。旧版请使用 [v0.1.1 固定下载](https://github.com/Zeruik/motriloom/archive/refs/tags/v0.1.1.zip) 及[对应清单](https://github.com/Zeruik/motriloom/blob/v0.1.1/MotriLoom-Core/core-files.json)。单独构建的 ZIP 仅用其同名 .sha256 文件核验，整包哈希不适用于 GitHub 自动归档。

Verify GitHub archives against the matching tag’s per-file manifest after extraction. A separately built ZIP uses its own .sha256 sidecar. No standalone installer, runtime or wheels are included.

© 2026 TechABJ · zeruik@qq.com · [MIT](LICENSE)
