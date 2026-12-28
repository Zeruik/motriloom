![MotriLoom](motriloom.svg)

# MotriLoom Core · 融训 0.1.8

**MIT 源码预览 · MIT source preview**

先核对时间单位、目标列和可用窗口，再决定是否训练。可以保存核对清单，打开草稿对照原运行。仅用于离线观察，不连接设备。

Review units, labels and usable windows before training. Save a checklist and compare a draft with the original run. Offline observations only. No device control or bundled runtime.

## 第一课 · Start here

[固定版本 ZIP](https://github.com/Zeruik/motriloom/archive/refs/tags/v0.1.8.zip) · [tar.gz](https://github.com/Zeruik/motriloom/archive/refs/tags/v0.1.8.tar.gz) · [中文教师指南](MotriLoom-Core/FIRST-LESSON.md) · [Bilingual guide](MotriLoom-Core/README.md)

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

## 0.1.8 · 近似记录怎么处理？ / Review similar traces

第 3 步点「核对设置」，先看跨集合实际比较了多少对。两段记录走势相同不一定来自同一次采集。比如两条温度曲线的最大值与最小值相差 10，每行相差 0.005 时会提示，差 0.2 时不会。请按原始记录核对人员、实验和导出批次。若确认是同一来源，请保留原件，在工作副本里统一分组后另建项目。提示不会识别人员、删除样本或改变划分。

只比较对齐后等长、连续、无缺失且至少 12 行的整段输入。相对首行的时刻逐行相差不超过 1 微秒。每列最大绝对差不超过两段较小极差的 0.1%，常量须相同，整段至少一处不同。局部复制、变速或较大扰动可能漏检。超过 512 段、50 万个输入值或预计 100 万次成对数值比较时，整项跳过。未检查或没有命中都不能证明分组独立。跨集合完全相同的输入窗口仍会阻止确认。

「保存清单」保存的是训练前核对 TXT，含列名。项目 JSON 另含分组标识，请留在本机。v0.1.7 预览草稿会在打开时重算近似提示，仍需重新确认。

In step 3, choose Check settings and read the number of pairs actually compared. For two temperature traces each spanning 10 units, a uniform difference of 0.005 triggers an advisory and 0.2 does not. Similar conditions can also match. Check subject assignments, experiments and export batches. If the source is shared, preserve the originals and correct grouping in a working copy before reimporting. The advisory never identifies people, removes samples or changes splits.

Only complete, continuous, equal-length aligned sequences of at least 12 rows across splits qualify. Relative times must agree within 1 µs. Each maximum absolute column difference must be within 0.1% of the smaller range. Constants must match and at least one value must differ. Partial, retimed or noisier copies may be missed. Above 512 sequences, 500,000 input values or 1,000,000 pairwise value comparisons, the whole screen is skipped. Neither a skipped check nor zero matches proves independence. Exact duplicate windows still block confirmation.

Save TXT contains the pre-training checklist with column names. Project JSON also contains group identifiers. Keep both local. Opening a v0.1.7 draft recomputes the advisory and requires confirmation again.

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

## 重开已有报告 · Read saved results

用「继续项目」打开已完成导出的表格项目。勾选「指标明细」查看分类指标和混淆矩阵或预测误差说明。第 5 步第一行显示权重文件与本机导出摘要的比对结果。不符时请停用这个副本，核对同一次导出的可信备份。缺少权重仍可查看历史报告。摘要损坏、读取失败或文件大小达到 50,000,000 字节时无法核对。历史回读误差即使为零，也只描述过去对固定输入的比较。打开报告不会运行推理。摘要一致不能证明来源、配置或分数可信，也不能识别权重和摘要被一起替换。换文件后请重开项目。

Reopen a table project after export. Step 5 shows the saved evaluation and baseline. Use Metric details for the confusion matrix or forecast error guide. The first line compares weights.safetensors with the local SHA-256 in probe.json. If they differ, stop using the copy and check a trusted backup. Missing weights allow historical review. Invalid records, read errors or files of 50,000,000 bytes or more prevent comparison. Even a zero historical probe error cannot verify the current files. No inference runs. Matching hashes cannot authenticate the source, settings or scores, or detect simultaneous replacement. Reopen after changing files.

## 实测与限制 · Evidence and limits

- Windows 在独立桌面自动操作安装副本的 Tk 控件，用合成表格核对近似提示、反例、完全重复拦截、TXT、草稿和历史权重状态。测试预设文件选择，未验人工双击。
  Windows tests used Tk controls on an isolated desktop with supplied file selections. They covered similarity, a negative control, exact blocking, TXT, drafts and saved weight status. Manual launch remains untested.
- Debian 13 仅验本版源码复制安装及命令行检查，图形界面待验。此次没有重新训练或做新推理，历史报告来自旧合成项目。没有捆绑运行库、权重或训练扩展。
  Debian 13 coverage for this version is limited to source installation and CLI review. GUI validation is pending. Historical results come from synthetic projects. No new training or inference. No bundled runtimes, weights or training extensions.

[0.1.4 的低内存对照记录 / Earlier memory and recovery tests](https://github.com/Zeruik/motriloom/tree/v0.1.4)

## 校验与许可 · Verification and licensing

按 [SHA256SUMS](SHA256SUMS) 核对解压后的每个文件，清单本身除外。核心安装时使用 [core-files.json](MotriLoom-Core/core-files.json)。GitHub 可能重新压缩归档，不能套用其他 ZIP 的整包哈希。
Verify extracted files against SHA256SUMS, excluding the checksum list itself. On Linux, run `sha256sum -c SHA256SUMS` from the extracted root. GitHub archives can be recompressed.

[MIT](LICENSE) · [第三方说明 / Notices](MotriLoom-Core/NOTICE.md) · [SBOM](MotriLoom-Core/SBOM.json)

© 2026 TechABJ · zeruik@qq.com
