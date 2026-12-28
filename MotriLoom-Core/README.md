# MotriLoom Core · 融训基础版

先打开 First-Lesson.html 阅读离线指南。 / Open First-Lesson.html for the offline guide.

**本机需要 Python 3.12 和 Tcl/Tk。** 这是只含源码和原创资源的轻量发行路径。安装包没有内置 Python。首次使用请让管理员确认本机有带 Tk 的官方 Python 3.12 和 Windows Python 启动器。普通用户无需编辑脚本、创建环境或输入命令。
**Requires local Python 3.12 with Tcl/Tk.** This source-only edition does not include Python. On Windows, ask your administrator to provide Python 3.12 with Tk and the Python launcher. No manual package configuration is needed for import and review.

## 本地开始 · Start locally

1. 将整个 ZIP 解压到可写目录。Windows 双击 Setup.cmd，选安装父目录，再打开安装副本里的 MotriLoom.cmd。也可以直接从解压目录运行。Linux 可直接运行 MotriLoom.sh。
   Extract the whole ZIP. Choose Setup.cmd, select the parent folder, then run MotriLoom.cmd in the new copy. You can also run directly after extraction. Run MotriLoom.sh on a Linux desktop.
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

## 内存不足时 · If memory runs low

等程序显示已停止，再关闭窗口。等内存充足后，点「继续项目」选择原来的 project.motriloom，再点「开始或恢复线性基线」。例如显示已保存 1 轮，第 2 轮会从头计算。若已完成训练，只需重试尚未完成的导出或回读。请保留整个项目文件夹。

Wait for the stopped status. When memory is available, reopen the original project.motriloom and choose Start or resume. With one saved epoch, training repeats epoch two from the beginning. After training, retry only the pending export or verification. Keep the whole project folder.

启动 CPU 工作前要求至少 1.25 GiB 可用内存。训练时检查 512 MiB 余量，大数组分配前另计窗口空间。1 MiB 预算仅限制归一化的两块主要临时数组，完整输入和结果仍占内存。解析和单批计算期间停止可能需要等待。

CPU operations require at least 1.25 GiB available at startup. Training checks a 512 MiB reserve plus space for upcoming window allocations. The 1 MiB scratch budget covers the two main normalization buffers only. Input and output arrays still consume memory. Parsing and individual batches can delay cancellation.

## 核对双表时间 · Check both clocks

点「核对时间与分组」后，先看提示中的主表或视觉表，再核对记录序号。序号从第 1 条数据算起，不含表头。举例来说，视觉表第 3 条可见时间无效时，核对选中的列和单位，再检查原始副本的第 3 条数据。时间列名带有明确的单位时，请选相同单位。不要为通过检查而删除未知时间或补造时间戳。

Check the table and record number in the message. Records start at 1 after the header. For an invalid visibility time in visual record 3, check the selected column, its unit and the third data record. Match any explicit time unit in the header. Keep unknown times unknown.

如果每次实验都从零计时，请在两张表上都选择实验组列。人员、会话和实验组共同识别一条序列。共同序列只表示两张表有相同的分组编号，是否有可用视觉记录还要在任务页确认后查看。每条序列只有一帧时无法估计频率。一个人有多次实验仍只算一个独立人员组。

When clocks reset between experiments, select the experiment column in both tables. A shared sequence means the group keys match. Review actual frame matches after confirming the task. A single frame per sequence has no measurable rate. Multiple experiments from one person still count as one independent person.

## 核对设置和保存草稿 · Check settings and keep a draft

1. 第 3 步选好输入列和目标，点「核对设置」。先看目标、可见时间和单位，再核对预计频率、窗口数和训练预算。列名没有时间单位时，请查记录说明。例如相邻读数相差 20，选毫秒时约为 50 Hz，选秒时约为 0.05 Hz。程序无法自动判断哪一个正确。
   In Task select inputs and a target, then Check settings. Review the target, clock units, estimated rates, windows and training budget. With a time increment of 20, milliseconds give 50 Hz and seconds give 0.05 Hz. Check the source if the header omits units.
2. 选「保存清单」可把文字留在本机。清单含列名，保存前请检查隐私。保存 TXT 不会启动训练，也不会替你确认预览。需要纠错点「返回修改」。设置无误时点「确认并预览」。若导入副本在检查期间被改动，请从可信原件另建项目。
   Save TXT creates a local copy with column names. Check privacy before saving. Choose Back to edit, or Confirm to preview. A saved checklist cannot start a run. If a project copy changes, create a new project from trusted originals.
3. 「继续项目」打开最近一次运行或首次运行前的预览。有运行后再点预览，修改会写入单独的 review-draft.json。点「打开预览草稿」选同一个 project.motriloom 即可查看改动。每个项目保留一份可替换草稿。草稿需要重新确认，并会开始新运行。不要同时在两个窗口编辑项目。
   Reopen project returns to the last run or initial preview. After a run exists, each new preview replaces one separate draft. Choose Open draft and select the same project file. Check changes before starting a separate run. Edit in one window at a time.

预览与训练准备都拦截不同集合之间完全相同的输入窗口。常量或重复测量也可能触发，请核对记录和输入列。此检查无法排除近似重复、错误身份或因果关系不明确的特征。先前项目仍以对应运行目录的 config.json 为准，根目录 split-review.json 可能只反映早期预览。配置摘要不能证明来源可信。

Preview and training preparation block exact input windows repeated across splits. Constant features may also trigger this check. Review near copies, subject identity and causal availability independently. Use the run’s config.json for historical settings. The root split-review.json can describe an earlier preview. Checksums do not authenticate the source.

## 训练前先数窗口 · Check windows before training

第 3 步的「窗口行数」表示每个样本包含多少行连续观测，「每次移动」表示下一个窗口往后移几行。单位都是保留的观测行，范围为 1–256。默认每窗 12 行，每次移动 2 行。先隔离分组，再沿每条序列取窗。预测还需同段内的后续目标。修改后重新勾选确认，点「预览划分」。

例如，三个独立批次各有 5 行合成温度记录，标签冷暖交替。默认设置得到 0 / 0 / 0 个窗口。改为 2 行后，每次移动 2 行只会选到一种标签。每次移动 1 行才能看到两种标签，训练、验证、测试各有 4 个窗口。请按观察目的和采样周期选长度，保留独立分组。重叠窗口来自同一批记录，不能算作新增独立实验。

预览无需 CPU 扩展。检查结果中的 window_review，记录可用窗口数、跨间断跳过数、缺目标跳过数、问题和全空训练输入在 inputs 中的下标（从 0 开始）。请勿上传项目报告。检查成功生成报告时命令返回 0，仍须检查 issues 是否为空。它不拟合模型，不计算测试分数。预览通过不保证内存足够。

In Task, set the window length and stride in retained rows (1–256, defaults 12 and 2). Confirm and preview again after each edit. Groups are isolated before windowing. Forecasts need a later target in the same continuous segment. With five rows per independent batch and alternating classes, width 12 gives no windows. Width 2 and stride 2 sample only one class. Stride 1 gives four windows per batch. Overlap does not create independent experiments.

The preview needs no CPU extension. In the JSON review check window_review.issues even on exit 0. Counts exclude gaps and missing targets. Missing training inputs use zero-based indices into inputs. No fitting or test scoring takes place. Preview cannot guarantee available memory.

管理员可在 core.py 后使用 checklist 或 checklist-draft 加项目目录，查看已保存设置或草稿的文本清单。需要 JSON 时用 inspect 或 inspect-draft。退出码 0 表示生成检查结果，仍需核对 window_review.issues。丢失或过期的草稿会返回 2。原始 JSON 含分组标识，不要上传。

Administrators can run core.py with checklist or checklist-draft and a project directory for a text report. Use inspect or inspect-draft for local JSON. Check window_review.issues even on exit 0. Invalid drafts return 2. Keep raw JSON private.

## 重开已有报告 · Read saved results

点「继续项目」打开已完成导出的 project.motriloom。第五步自动显示最近一次运行中保存的留出测试和基线。看报告无需 CPU 扩展，也无需再次测试。勾选「指标明细」查看分类样本数、精确率、召回率、F1 和混淆矩阵，或查看预测误差说明。历史回读差只描述导出时固定输入的输出差异。查看报告不会加载权重或重新核验当前权重。请使用自己保存的完整项目，文件一致性检查不能证明来源可信。

Reopen the original project.motriloom after export. Step five reads the latest run’s saved test and baseline without the CPU extension. Select Metric details for class counts, precision, recall, F1 and the confusion matrix, or a forecast error guide. A saved reload difference describes a previous probe. Opening a report does not run inference or verify current weights. Use trusted project copies.

## 实测与限制 · Evidence and limits

- Windows 检查了合成数据、命令行、源码复制安装及预览逻辑。当前 Windows 图形流程和人工双击待验。
  Windows checks cover synthetic data, command-line review, source installation and preflight logic. Windows GUI and manual launch remain unverified.
- Debian 13 虚拟显示下以自动化 Tk 控件检查安装、第一课、双表映射、草稿与 TXT 回读，文件选择由测试提供。测试使用合成数据和已有合成报告，没有重新训练。本版没有验收完整安装副本训练、物理屏幕或运行库分发。
  Debian 13 tests use Tk controls on a virtual display, supplied file selections, synthetic records and an existing synthetic report. No new training, physical screen check or complete installed training workflow. No bundled runtime.

[0.1.4 的低内存对照记录 / Earlier memory and recovery tests](https://github.com/Zeruik/motriloom/tree/v0.1.4)
