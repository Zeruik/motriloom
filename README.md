![MotriLoom](motriloom.svg)

# MotriLoom Core · 融训 0.1.7

**MIT 源码预览 · MIT source preview**

先核对时间单位、目标列和可用窗口，再决定是否训练。可以保存核对清单，打开草稿对照原运行。仅用于离线观察，不连接设备。

Review units, labels and usable windows before training. Save a checklist and compare a draft with the original run. Offline observations only. No device control or bundled runtime.

## 第一课 · Start here

[固定版本 ZIP](https://github.com/Zeruik/motriloom/archive/refs/tags/v0.1.7.zip) · [tar.gz](https://github.com/Zeruik/motriloom/archive/refs/tags/v0.1.7.tar.gz) · [中文教师指南](MotriLoom-Core/FIRST-LESSON.md) · [Bilingual guide](MotriLoom-Core/README.md)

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

点「继续项目」打开已完成导出的 project.motriloom。第五步自动显示最近一次运行中保存的留出测试和基线。看报告无需 CPU 扩展，也无需再次测试。勾选「指标明细」查看分类样本数、精确率、召回率、F1 和混淆矩阵，或查看预测误差说明。历史回读差只描述导出时固定输入的输出差异。查看报告不会加载权重或重新核验当前权重。请使用自己保存的完整项目，文件一致性检查不能证明来源可信。

Reopen the original project.motriloom after export. Step five reads the latest run’s saved test and baseline without the CPU extension. Select Metric details for class counts, precision, recall, F1 and the confusion matrix, or a forecast error guide. A saved reload difference describes a previous probe. Opening a report does not run inference or verify current weights. Use trusted project copies.

## 实测与限制 · Evidence and limits

- Windows 检查了合成数据、命令行、源码复制安装及预览逻辑。当前 Windows 图形流程和人工双击待验。
  Windows checks cover synthetic data, command-line review, source installation and preflight logic. Windows GUI and manual launch remain unverified.
- Debian 13 虚拟显示下以自动化 Tk 控件检查安装、第一课、双表映射、草稿与 TXT 回读，文件选择由测试提供。测试使用合成数据和已有合成报告，没有重新训练。本版没有验收完整安装副本训练、物理屏幕或运行库分发。
  Debian 13 tests use Tk controls on a virtual display, supplied file selections, synthetic records and an existing synthetic report. No new training, physical screen check or complete installed training workflow. No bundled runtime.

[0.1.4 的低内存对照记录 / Earlier memory and recovery tests](https://github.com/Zeruik/motriloom/tree/v0.1.4)

## 校验与许可 · Verification and licensing

按 [SHA256SUMS](SHA256SUMS) 核对解压后的每个文件，清单本身除外。核心安装时使用 [core-files.json](MotriLoom-Core/core-files.json)。GitHub 可能重新压缩归档，不能套用其他 ZIP 的整包哈希。
Verify extracted files against SHA256SUMS, excluding the checksum list itself. On Linux, run `sha256sum -c SHA256SUMS` from the extracted root. GitHub archives can be recompressed.

[MIT](LICENSE) · [第三方说明 / Notices](MotriLoom-Core/NOTICE.md) · [SBOM](MotriLoom-Core/SBOM.json)

© 2026 TechABJ · zeruik@qq.com
