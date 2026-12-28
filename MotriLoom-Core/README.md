# MotriLoom Core · 融训基础版

先打开 First-Lesson.html 阅读离线指南。 / Open First-Lesson.html for the offline guide.

**本机需要 Python 3.12 和 Tcl/Tk。** 这是只含源码和原创资源的轻量发行路径。安装包没有内置 Python。首次使用请让管理员确认本机有带 Tk 的官方 Python 3.12 和 Windows Python 启动器。普通用户无需编辑脚本、创建环境或输入命令。
**Requires local Python 3.12 with Tcl/Tk.** This source-only edition does not include Python. On Windows, ask your administrator to provide Python 3.12 with Tk and the Python launcher. No manual package configuration is needed for import and review.

## 本地开始 · Start locally

1. 将整个 ZIP 解压到可写目录。Windows 双击 Setup.cmd，选安装父目录，再打开安装副本里的 MotriLoom.cmd。也可以直接从解压目录运行。Linux 可直接运行 MotriLoom.sh。0.1.2 在 Debian 13 虚拟显示下通过源码启动测试，Linux 训练未验。
   Extract the whole ZIP. Choose Setup.cmd, select the parent folder, then run MotriLoom.cmd in the new copy. You can also run directly after extraction. MotriLoom.sh ran on Debian 13 with a virtual display in 0.1.2. Linux training is unverified.
2. 点击「创建合成示例」，将项目存放在应用目录以外。示例包含 12 个虚构分组的传感表和视觉特征表。没有采集人体数据，也没有视频文件。
   Create a synthetic lesson outside the application folder. It contains 12 fictional groups, sensor measurements and visual features. It has no human data or video.
3. 核对时间列 timestamp_ms、单位 ms、人员 subject 和会话 session。如时间列误选 terrain，请按提示改回。任务页确认标签和输入后，预览分组和缺失信息。可见时钟未知时不能据此证明实时性。
   Check the clock, units and groups. In Task, confirm labels and inputs before reviewing the split. Unknown availability times prevent real-time claims.
4. 导入自己的单张表时请选择 CSV、TSV 或扁平 JSONL，最多 12 MiB。需要至少三个独立分组。标签不能作为分类输入。数据只保留在本机项目目录，不执行数据文件。不要导入未获授权的记录。
   Use a CSV, TSV or flat JSONL table up to 12 MiB with at least three independent groups. Never choose the classification target as an input. Only use authorized records.
5. 如需回退，保留旧文件夹。更新会新建目录。卸载时先确认项目在其他位置，关闭程序后移除对应程序目录。不同版本的 CPU 扩展单独安装。
   Upgrades use separate folders. Keep the old copy for rollback. Before removing an application directory, close the app and confirm projects live elsewhere.

## 可选训练 · Optional training

基础导入和检查仅依赖 Python 标准库。未安装扩展时不会显示虚构训练指标。训练页可选择已审核的本地 wheel 目录。仅支持匹配的 64 位 CPython 3.12 及 pip，按系统锁校验每个文件后在应用目录内隔离安装，不联网、不更改系统 Python。CPU 路径提供线性基线、检查点、最终留出评估及安全权重回读，须在目标设备另行验收。确认模型后再做最终评估。未提供 GPU、原始视频、Excel、Qt 或 ONNX 组件。
Base review uses the standard library. No simulated progress is shown. For the optional CPU path, an administrator supplies a reviewed local wheel folder matching 64-bit CPython 3.12 and pip. Installation verifies locked hashes and writes only an isolated application subdirectory. CPU training and held-out evaluation require independent acceptance. No GPU, raw video, Excel, Qt or ONNX runtime is included.

管理员可在单独的获准联网环境中检查 locks 目录的官方来源与哈希，并使用匹配平台的清单准备 wheel 目录。不要运行数据提供方附带的脚本。Windows 管理员示例命令如下。该命令仅供管理员手工准备，不会由程序自动执行。
Administrators may review the exact URLs and hashes and prepare the wheel folder on an authorized networked machine. This Windows example is never run automatically.

    py -3.12 -m pip download --no-deps --only-binary=:all: --require-hashes -r locks/win-core-cpu.txt -d wheels

本版本仅用于离线教学和观察。不得将合成数据结果外推到救援、安全或人体控制。未连接设备，不能下发指令。
Offline education only. No deployment, hardware connections or actuator instructions. Synthetic results do not establish field performance.

Copyright © 2026 TechABJ · zeruik@qq.com

## 0.1.1 · 离线检查 / Offline inspection

管理员可用 `py -3.12 -I -S -B core.py inspect "项目目录"` 检查记录。重定向到文件的结果使用无 BOM 的 UTF-8 JSON。成功返回 0，项目错误返回 2，错误对象写入标准错误。旧版使用的 Python 字典文本已改为 JSON。此命令不会启动训练。
Administrators can inspect a project without training. Redirected output uses UTF-8 JSON without a BOM. Exit 0 writes the report to stdout. Invalid project input returns 2 and writes an error object to stderr. Consumers of 0.1.0 dictionary text should switch to JSON.

## 0.1.2 · 双表检查 / Two-table review

1. 选择「导入主表和视觉特征表」，先选观测表，再选视觉特征表。每张表选采集时间、单位、人员、会话和可见时间。只有唯一匹配的常用列名才会建议。received_ns 仅在接收即为可用时才合适。不同设备本地时钟必须先换算到共同时间轴，不能直接将 source_ns 与收到时间比较。
   Choose the primary table first, then visual features. Check both capture and visibility columns, units and group keys. Use received_ns only if receipt means availability. Convert clocks to one time base before import.
2. 任务页分别选择两表的数值特征，选择主表目标，确认后预览分组。可见列未选时仅按采集时间离线配对，计为未知。已映射列中的空值无法作为可用输入。迟到按主表观测时刻或视觉记录首次遇到的主表时刻计算，每条只计一次。迟到的视觉记录可在以后可见时使用，默认时限 240 ms。未查询行另计。匹配次数可多于视觉行数。
   Select numeric inputs from both lists and a primary target, then confirm. Without a visibility column, capture-only matches remain unverified. Missing mapped visibility excludes that observation. Late means unavailable at the first eligible primary tick. A later tick can reuse a visible frame within 240 ms. Unqueried rows are separate.
3. 项目目录的 split-review.json 包含本地组标识，不要公开。split-v1 按人员隔离，无人员时按会话隔离，同一个人的会话不跨集。按分组成员的稳定摘要排序，验证和测试各取独立组数的 20% 四舍到最近整数（恰好一半取偶数），各至少一组，其余训练。至少三组。外部评估前逐一核对人员、会话和集合，不能直接复用其他工具划分。
   Keep split-review.json private. Review the local membership list before comparing tools. The wizard groups by person, falling back to session, before windowing. Stable component hashes order the groups. Validation and test each take max(1, round(0.2 × groups)) with ties to even. At least three groups are required.

内置教学例的主表选择 timestamp_ms、ms、subject、session。未提供可见时钟时保持空白，不得将采集列重复指定为可见列。
For the built-in lesson use timestamp_ms, ms, subject and session. Leave visibility blank when unavailable.
