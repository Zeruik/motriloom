![MotriLoom](motriloom.svg)

[下载 Starter / Get Starter](https://github.com/Zeruik/motriloom/releases/download/v0.1.14/MotriLoom-Starter-0.1.14.zip) · 解压打开 START.html。卸载请用同版外层 Setup。 / Extract and open START.html. Keep this kit to remove its own copies.

**独立练习 · 同一份窗口能对应几段历史？ / Standalone lesson · How many histories fit one window?**

[双语指南 / Guide](https://github.com/Zeruik/motriloom/blob/39bb7e8e91da95669fc7731640b95f4f66db8bea/README.md) · [练习源码 ZIP / Lesson ZIP](https://codeload.github.com/Zeruik/motriloom/zip/39bb7e8e91da95669fc7731640b95f4f66db8bea) · [Windows/Linux 教学检查 / Lesson CI](https://github.com/Zeruik/motriloom/actions/runs/53260845003)

解压后打开 `Read-first.html`，无需安装。复算合成样例只需已安装的 Python 3.12 或 3.13。练习不包含桌面软件或训练工具，CI 仅验证练习命令行。

Extract and open `Read-first.html` without installing anything. Replay the synthetic examples with Python 3.12 or 3.13 alone. The lesson includes no desktop app or training tools. CI covers only the lesson CLI.

## 0.1.14 · 托盘练习 / First lesson

需要已有受维护的 Python 3.12、Tk，Windows 另需 Python 启动器。先用 Check 检查 Starter，再用 Setup 安装独立副本。保留旧版，项目放在程序外。无需训练组件。若缺少依赖，请维护者查看 Prepare.html 或 Core 的 CPU-LINKS.md。请勿自行安装来源不明的运行库。

首次使用向导 → 托盘练习 → 核对时间与分组 → 核对设置 → 确认并预览 → 练习总结 → 导出 TXT。时间单位选 ms，托盘选 subject。映射选错可修正和撤销。1 个空电压值因窗口重叠影响 2 个训练位置。保存的是计划，没有模型分数。重开项目后选复算计划，再核验 TXT。打印用文本编辑器，请保留原件。

Use maintained Python 3.12 with Tk and the Windows launcher where applicable. Keep each kit for removal. Install side by side and store projects elsewhere. Choose Get started → New lesson. Check clocks, settings and split, then open Worksheet. No training needed. Save TXT and reopen the same project to resume the plan and verify the text. Use Tab and Space for buttons. Escape closes the guide or worksheet.

Windows 自动 Tk 与 Debian CLI 已测。Linux GUI、人工双击安装、屏幕阅读器、实体打印和本版完整训练未验证。 / Tested with automated Windows Tk and Debian CLI. Linux GUI, manual installation, screen readers, physical printing and full training remain unverified.

[托盘练习指南 / Tray worksheet](MotriLoom-Core/FIRST-LESSON.md)

## 合成小车与计划恢复 / Cart review and saved plans

本地源码预览。先准备受维护的 Python 3.12 和 Tk，Windows 还需要 Python 启动器。安装到新目录，项目另存。无需 PyTorch。打开「交换包」→「小车」，看 2/6。另存决策清单，退出重开，选「小车」→「复算清单」。选「过期」应为 0/6，不能通过小车清单。固定摘要和说明见 Core 内 lessons/README.md。

外部包须另行取得可信清单摘要。仅核对 Kinet 0.10.0 的 manifest.json 与 decisions.csv，限定 world_xy 平面加速度和视觉坐标。没有标签，不用于训练，不读取原始库。普通已确认且未执行的项目在第 2 步选「复算计划」，重新核验原件和设置后继续。旧草稿仍走单独入口。

Source preview. Supply maintained Python 3.12 and Tk plus the Windows launcher on Windows. Open Exchange → Cart, save a review outside the installation, restart and verify it against Cart. Expect 2/6 and zero for Expired. Use a separate trusted digest for external Kinet 0.10.0 research decisions. Only world_xy acceleration and visual coordinates are supported. No raw archives or training from decisions. Resume plan in step 2 rechecks a separate confirmed, unstarted project.

范围为 Windows 自动 Tk 与 Debian CLI。Linux GUI、Windows 人工双击及本版完整桌面训练未验。 / Windows automated Tk and Debian CLI only. Linux GUI, manual Windows double-click and full desktop training remain unverified.

[小车练习 / Offline lesson](MotriLoom-Core/lessons/README.md) · [重建 / Rebuild](Starter/README.md)

## 先核对，再复算 / Review and verify

运行需已有受维护的 Python 3.12、Tk 和 Windows 上的 Python 启动器。以下练习无需 PyTorch。选择外层 Setup 安装到新目录。项目留在程序外。回退请重开旧副本，用各自版本的外层 Setup 移除对应安装。

第一步选「交换包」→「生成练习」。选择空文件夹，复制温湿度摘要到上方，点温湿度并打开 climate.mlpair。train 有 1/4 对通过。点「另存决策清单」保存到新文件。重开交换包，用原摘要选回原包，再点「复算清单」。分拣 sorting.mlpair 应为 0/3，先查证据迟到和采集区间差。请看安装目录的 EXCHANGE.md。

留出只列总数。交换包只读，不训练。单独的 Kinet 0.8 Replay 入口限固定 0.8.0 合成双表及原版 SDK ZIP 摘要检查，不含 SDK，不支持原生研究档案。普通表跨批次复用时，在第 2 步选已确认的参照项目，核对单位、可用时间和采样跨度。只复用字段，重新确认划分与预算。原权重和结果不继承。

Use a maintained local Python 3.12 with Tk and the Windows launcher where applicable. Use the outer Setup for a separate copy. Keep projects outside it and retain each kit for removal. To roll back, reopen the earlier copy. No PyTorch needed for this exercise.

Open Exchange → Examples. Copy the expected climate digest, choose Climate and open climate.mlpair. Expect 1/4 training proposals to pass. Save a review under a new name. Reopen the original package with its independent digest and verify the review. Sorting correctly yields 0/3. Check timing bounds and late evidence. See EXCHANGE.md inside Core.

Only holdout totals are shown. No training from exchange files. Kinet Replay is limited to fixed 0.8.0 synthetic examples and SDK ZIP inspection. No native research archive import. For ordinary batches choose Reuse fields in step 2, review timing and units, then confirm the new split and budget. No weights or results transfer.

未验 Linux 图形界面、Windows 人工双击与完整桌面训练。 / Linux GUI, manual Windows double-click and full Windows desktop training remain unverified.

## 从确认到回读 · Replay

第 3 步打开「核对设置」，检查每列在训练、验证和留出窗口中的有效位置。窗口重叠会重复计数。输入缺失先核对实际可用时间、帧龄和空值。保留清单，确认后再预览。第 5 步展开详情，对照处理快照、各组窗口数和逐类错误。另存 TXT 含字段及类别名，请保存在项目外，分享前检查隐私。

同一对象的多段记录仍属同组。旧报告缺少逐组证据或超过 256 组时不推算。无预测时精确率未知，无真值时召回率未知。两者都无时 F1 显示横线，宏平均按零计。只用验证集选参。评估后可另存草稿，新评估另用独立组。迁移请保留整个项目，包括空的 runs 目录。

开发副本的合成釉面双表在 Windows 确认后，用 Debian CPU 固定种子 42 训练 3 轮。6 组共 60 / 15 / 15 窗，单个留出组模型判对 12 个，多数类基线 9 个。哑光类 6 个漏判 3 个。固定输入独立回读最大差为 0。不可外推，不与下方烘箱反例横比。此包未重训。

In step 3 check availability after matching. Overlapping windows count positions repeatedly. Inspect readiness, age and blanks. Keep the checklist. In step 5 compare the saved snapshot, group counts and per-class errors. Save TXT outside the project and check field names before sharing.

Group counts are unavailable for older reports or above 256 groups. Precision needs predictions and recall needs actuals. When both are absent, F1 displays a dash and contributes zero to macro F1. Tune on validation only. Use fresh groups for new evaluations. Copy all project folders including empty runs.

In one synthetic tile development trial, Windows confirmation and three Debian CPU epochs yielded 12/15 correct vs 9/15 for majority on one held-out group. Three of six matte windows were missed. The independent export probe matched exactly. No field claims or retraining on this kit.

离线重放 / Offline replay from the Core folder with Python 3.12 · python -ISB core.py replay PROJECT

PROJECT 指向项目目录。该操作核对原件、窗口与确认记录。历史页面只核对已保存证据。 / Use the project folder. Replay checks originals and rebuilds windows. History reads saved evidence only.

## 计划与结果 · Plan and evidence

第 2 步核对分组、采集时间和单位。多列候选时查记录说明。收到数据不代表处理完成。没有可用时间证据请留空，仅离线配对。单位冲突时先核对原始说明，在副本里同时修正数值与单位。不要把同一对象的不同会话当成独立对象。

第 3 步点「建议与预算」。逐列确认目标与输入，排除标签副本和未来信息。可先选 8 轮、45 秒试算，点「应用预算」，重新核对设置再预览。时间在轮次之间检查。预览不训练。修改已有运行时草稿另存。

第 4 步需可选 CPU 扩展。暂停后等本轮保存，再停止。重开核对轮数后继续。第 5 步展开「计划、执行与对照」。旧报告缺少计划快照时，不能追认一致。历史回读不重新评估。重复导出打开原报告。

合成烘箱反例仅用于教学。开发副本在 Debian CPU 按 6 轮、40 秒计划运行。4 个独立组，窗口 52 / 26 / 26。线性模型把测试样本全判成同一类，准确率 46.15%，宏 F1 0.316。多数类基线为 53.85%、0.350。不推荐此模型。先核对标签含义、时间和分组，在训练与验证集检查遗漏类别，下一次评估应使用新的独立组。没有在此发行包上重新训练。

Review clock units and subject grouping in step 2. Receipt may precede readiness. In step 3 use Plan, edit the budget, check settings and preview. Save projects outside the application. Pause at a checkpoint in step 4. In step 5 compare the saved plan, actual epochs and baseline. Earlier reports may lack a plan snapshot.

A synthetic development run on Debian CPU resumed after epoch one and completed six epochs. Accuracy 46.15% and macro F1 0.316 were below training majority at 53.85% and 0.350 on 26 held-out windows. Do not recommend this model. Review labels and missed classes on training and validation data. Reserve fresh groups for evaluation. No retraining on this package.

Python 3.12.10 是 PSF 最后提供二进制安装器的 3.12 版本。之后的 3.12 安全修订只发布源码。不要为新电脑安装旧版或自行编译。请维护者核验有安全维护的本地 64 位 Python 3.12、Tk 和 Windows 启动器。没有合适环境时先离线阅读。练习和报告无需 PyTorch。训练需另备 pip 与对应系统的 13 个锁定文件。

PSF stopped 3.12 binary installers after 3.12.10. Later security releases are source-only. Ask a maintainer to validate a supported local 3.12 environment with Tk and the Windows launcher where applicable. No runtime is bundled. Training wheels are optional.

# MotriLoom Core · 融训 0.1.14

**MIT 源码预览 · MIT source preview**

先核对时间单位、目标列和可用窗口，再决定是否训练。可以保存核对清单，打开草稿对照原运行。仅用于离线观察，不连接设备。

Review units, labels and usable windows before training. Save a checklist and compare a draft with the original run. Offline observations only. No device control or bundled runtime.

## 第一课 · Start here

[固定版本 ZIP](https://github.com/Zeruik/motriloom/archive/refs/tags/v0.1.14.zip) · [tar.gz](https://github.com/Zeruik/motriloom/archive/refs/tags/v0.1.14.tar.gz) · [中文教师指南](MotriLoom-Core/FIRST-LESSON.md) · [Bilingual guide](MotriLoom-Core/README.md)

1. 完整解压，打开 MotriLoom-Core 里的 First-Lesson.html。离线阅读无需 Python。运行应用需要本机已有 CPython 3.12 和 Tk。Windows 还需 Python 启动器。
   Extract the entire archive. Open First-Lesson.html in a browser for offline instructions. The application requires local CPython 3.12 and Tk, plus the Python launcher on Windows.
2. Windows 使用 Setup.cmd 复制到自选目录，再运行 MotriLoom.cmd。Linux 桌面可在解压目录运行 MotriLoom.sh，或用 Setup.sh 建立单独副本。把项目放在程序目录之外。
   On Windows use Setup.cmd then MotriLoom.cmd. On Linux use MotriLoom.sh in the extracted folder or Setup.sh for a separate copy. Store projects separately.
3. 先选「创建合成示例」。核对 timestamp_ms、ms、subject、session 和 terrain，保持可见时间为空。应得到 8/2/2 个分组。真实可见时间未知，不能推断实时性能。
   Start a synthetic lesson. Check timestamp_ms, ms, subject, session and terrain. Leave visibility blank. Expect 8/2/2 groups. Unknown visibility cannot establish real-time performance.
4. 需要训练时才使用 [可选 CPU 下载表](MotriLoom-Core/CPU-LINKS.md)。仅在授权联网时自行下载对应平台 13 个文件，保存到同一文件夹，再在训练页选取。需要 pip。程序按锁定哈希检查并在副本内离线安装。无自动下载或系统级安装。
   For optional training, choose the 13 wheels for your platform and keep them together. Select the folder in Train. Installation uses pip, checks pinned hashes and stays inside the application copy.

## 双表练习 · Clock lesson

01　导入页点「双表练习与模板」。选一个新的本地文件夹。程序生成标记为 SYNTHETIC_ONLY 的两张虚构表格、Blank 空白模板及 Read-me.txt，自动打开练习。模板和练习分开放。离线核对无需训练扩展。
Choose Clock lesson and a writable local folder. The app creates and opens the synthetic exercise. Keep Blank templates separate. No training extension is needed for review.

02　核对两表的 subject、session、experiment、capture_ms、ms 和 available_ms。视觉帧在 100 ms 采集，120 ms 收到，160 ms 才处理完。140 ms 不可用，180 ms 在同组且帧龄未超限时可用。已映射列中的空值不可用。遇到多个候选列，先返回核对处理完成时间。无证据时取消映射，只能按采集时间离线配对。时钟重置后两表同步更换实验段。
Use available_ms on both tables. Receipt may precede readiness. A mapped blank is unavailable. With no readiness mapping only offline capture pairing is possible. Keep a shared clock and start a new segment after each reset.

03　点「核对时间与分组」后核对下一行预测。目标 hip_angle_deg，单位度。主表输入为加速度、角速度、电流、扭矩，视觉输入为坡度。窗口 4、步长 1。点「核对设置」。5 段序列只有 3 个独立对象。同一对象不同会话保持同组。应有 13 / 13 / 39 个训练、验证、测试窗口，85 个主表时刻匹配 50 次，其中 40 次沿用早帧。若匹配 70 次，请检查视觉表可用时间。
Check the next retained hip angle in degrees, window 4 and stride 1. Expect 3 groups, 5 sequences and 50 matches. Save TXT, confirm the preview and reopen project.motriloom to check your settings.

04　点「保存清单」再「确认并预览」。可在此结束。保留整个项目目录，重开时选 project.motriloom。需要训练时先准备对应平台的 13 个锁定文件。点「开始新训练」，暂停后等检查点保存再停止。重开原项目点「继续原运行」。仅在参数确定后做最终测试并导出，再独立回读。
Stop after review or prepare the 13 pinned CPU wheels. Wait for a saved checkpoint before stopping. Resume the same run. Finalize settings before testing and exporting, then verify independently.

05　报告页选「计划、执行与对照」。预测误差越小越好，模型减基线为正表示更差。分类准确率和 Macro F1 越高越好，方向相反时逐类看召回率。只用训练和验证组调整。旧测试组不能拿来选参数。回读差为零只说明固定输入结果一致。
Open Plan, execution and comparison. Lower forecast errors are better. Higher classification scores are better. Check class recall when the scores disagree. Tune using training and validation only. Never infer accuracy from matching export probes.

## 内存不足时 · If memory runs low

等程序显示已停止，再关闭窗口。等内存充足后，点「继续项目」选择原来的 project.motriloom，再点「继续原运行」。例如显示已保存 1 轮，第 2 轮会从头计算。若已完成训练，只需重试尚未完成的导出或回读。请保留整个项目文件夹。

Wait for the stopped status. When memory is available, reopen the original project.motriloom and choose Resume saved run. With one saved epoch, training repeats epoch two from the beginning. After training, retry only the pending export or verification. Keep the whole project folder.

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

用「继续项目」打开已完成导出的表格项目。勾选「计划、执行与对照」查看分类指标和混淆矩阵或预测误差说明。第 5 步第一行显示权重文件与本机导出摘要的比对结果。不符时请停用这个副本，核对同一次导出的可信备份。缺少权重仍可查看历史报告。摘要损坏、读取失败或文件大小达到 50,000,000 字节时无法核对。历史回读误差即使为零，也只描述过去对固定输入的比较。打开报告不会运行推理。摘要一致不能证明来源、配置或分数可信，也不能识别权重和摘要被一起替换。换文件后请重开项目。

Reopen a table project after export. Step 5 shows the saved evaluation and baseline. Use Plan, execution and comparison for the confusion matrix or forecast error guide. The first line compares weights.safetensors with the local SHA-256 in probe.json. If they differ, stop using the copy and check a trusted backup. Missing weights allow historical review. Invalid records, read errors or files of 50,000,000 bytes or more prevent comparison. Even a zero historical probe error cannot verify the current files. No inference runs. Matching hashes cannot authenticate the source, settings or scores, or detect simultaneous replacement. Reopen after changing files.

## 实测与限制 · Evidence and limits

Windows 在独立桌面自动操作 Tk 安装与练习控件，测试提供目录和对话框选择。Debian 13 使用 CPython 3.12 验证源码安装和命令行。未验 Windows 人工双击、Linux 新版图形界面及完整桌面训练。无内置运行库、权重或训练扩展。
Windows coverage uses automated Tk controls with supplied paths. Debian coverage is installation and CLI only. Manual Windows launch, Linux GUI and full desktop training remain untested. No runtime, weights or training extension included.

开发副本曾以 Debian CPU 完成双表三轮训练、暂停停止、续训、导出及独立回读。角度预测 MAE 16.325°，训练均值基线 2.505°，模型更差。另一项十站点气温偏差练习固定四轮，MAE 0.372°C，基线 0.629°C，仅该留出集有改善。合成练习任务不同，不能横向排名。桌面默认最多 32 轮。最终源码归档没有重训。
Earlier Debian development builds ran two synthetic CPU checks. The angle exercise paused, stopped and resumed. After three epochs it underperformed the training mean. A separate four-epoch temperature exercise improved only on its own holdout. These tasks are not comparable. Desktop defaults to at most 32 epochs. No retraining on the final archive.

[0.1.4 的低内存对照记录 / Earlier memory and recovery tests](https://github.com/Zeruik/motriloom/tree/v0.1.4)

## 校验与许可 · Verification and licensing

按 [SHA256SUMS](SHA256SUMS) 核对解压后的每个文件，清单本身与 Starter 目录除外，后者按 Starter/SOURCE-SHA256SUMS 核对。核心安装时使用 [core-files.json](MotriLoom-Core/core-files.json)。GitHub 可能重新压缩归档，不能套用其他 ZIP 的整包哈希。
Verify extracted files against SHA256SUMS, excluding the list and Starter folder. Verify Starter separately using Starter/SOURCE-SHA256SUMS. On Linux, run `sha256sum -c SHA256SUMS` from the extracted root. GitHub archives can be recompressed.

[MIT](LICENSE) · [第三方说明 / Notices](MotriLoom-Core/NOTICE.md) · [SBOM](MotriLoom-Core/SBOM.json)

© 2026 TechABJ · zeruik@qq.com
