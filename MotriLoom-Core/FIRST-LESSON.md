# 融训第一课 · 用一套虚构记录完成离线分析

## 0.1.14 · 托盘练习 / First lesson

需要已有受维护的 Python 3.12、Tk，Windows 另需 Python 启动器。先用 Check 检查 Starter，再用 Setup 安装独立副本。保留旧版，项目放在程序外。无需训练组件。若缺少依赖，请维护者查看 Prepare.html 或 Core 的 CPU-LINKS.md。请勿自行安装来源不明的运行库。

首次使用向导 → 托盘练习 → 核对时间与分组 → 核对设置 → 确认并预览 → 练习总结 → 导出 TXT。时间单位选 ms，托盘选 subject。映射选错可修正和撤销。1 个空电压值因窗口重叠影响 2 个训练位置。保存的是计划，没有模型分数。重开项目后选复算计划，再核验 TXT。打印用文本编辑器，请保留原件。

Use maintained Python 3.12 with Tk and the Windows launcher where applicable. Keep each kit for removal. Install side by side and store projects elsewhere. Choose Get started → New lesson. Check clocks, settings and split, then open Worksheet. No training needed. Save TXT and reopen the same project to resume the plan and verify the text. Use Tab and Space for buttons. Escape closes the guide or worksheet.

Windows 自动 Tk 与 Debian CLI 已测。Linux GUI、人工双击安装、屏幕阅读器、实体打印和本版完整训练未验证。 / Tested with automated Windows Tk and Debian CLI. Linux GUI, manual installation, screen readers, physical printing and full training remain unverified.

## 合成小车与计划恢复 / Cart review and saved plans

本地源码预览。先准备受维护的 Python 3.12 和 Tk，Windows 还需要 Python 启动器。安装到新目录，项目另存。无需 PyTorch。打开「交换包」→「小车」，看 2/6。另存决策清单，退出重开，选「小车」→「复算清单」。选「过期」应为 0/6，不能通过小车清单。固定摘要和说明见 Core 内 lessons/README.md。

外部包须另行取得可信清单摘要。仅核对 Kinet 0.10.0 的 manifest.json 与 decisions.csv，限定 world_xy 平面加速度和视觉坐标。没有标签，不用于训练，不读取原始库。普通已确认且未执行的项目在第 2 步选「复算计划」，重新核验原件和设置后继续。旧草稿仍走单独入口。

Source preview. Supply maintained Python 3.12 and Tk plus the Windows launcher on Windows. Open Exchange → Cart, save a review outside the installation, restart and verify it against Cart. Expect 2/6 and zero for Expired. Use a separate trusted digest for external Kinet 0.10.0 research decisions. Only world_xy acceleration and visual coordinates are supported. No raw archives or training from decisions. Resume plan in step 2 rechecks a separate confirmed, unstarted project.

范围为 Windows 自动 Tk 与 Debian CLI。Linux GUI、Windows 人工双击及本版完整桌面训练未验。 / Windows automated Tk and Debian CLI only. Linux GUI, manual Windows double-click and full desktop training remain unverified.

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

课堂目标是看懂数据怎样分组、哪些观测在当时可用，以及怎样检查导出结果。不要导入学生档案或真实实验记录。练习不连接设备，不产生控制指令。

## 打开程序

- **公开源码预览**。下载 [固定 v0.1.14 ZIP](https://github.com/Zeruik/motriloom/archive/refs/tags/v0.1.14.zip)，选择「全部解压」。打开 MotriLoom-Core 文件夹，双击 Setup.cmd，选安装父目录，然后在新副本里打开 MotriLoom.cmd。Windows 需要预先装好 64 位 Python 3.12、Tk、Python 启动器，训练还需要 pip。可请管理员从 [PSF 3.12 安全维护说明](https://www.python.org/downloads/release/python-31211/) 确认适用版本与安全更新，检查安装程序的发行方和数字签名。不要关闭系统保护。没有符合要求的环境时先暂停。
- **Linux**。本版在 Debian 13 和 CPython 3.12.16 上检查了安装和命令行，图形界面待验。请管理员用系统认可的渠道提前准备好依赖。解压后在文件属性中允许执行 MotriLoom.sh，选择运行。文件管理器不提供运行选项时请管理员准备启动入口。图形会话、权限和字体会因发行版而异。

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

## 另一条路线 · 单表教学

1. 选「创建合成示例」，把练习保存在「我的练习」，记下新项目名。应看到合成标识和 1728 条主表记录。
2. 检查主表。时间列选 **timestamp_ms**，单位选 **ms**，人员选 **subject**，会话选 **session**。试着误选 terrain，点击「核对时间与分组」，确认程序提示纠正，再换回正确时间。主表应显示 20 Hz，视觉表 5 Hz，共有 12 条序列。若提示记录序号，从表头之后第一条数据开始计数。若实验重新计时，在两表中都指定实验组列。
3. 时间戳描述采集时刻。可见时间表示程序最早能拿到观测的时刻。内置例没有可靠可见时间，保持空白。自备双表时，两边要先使用共同时间轴。只有接收即可使用时才可选 received_ns。不得把采集列填两遍。
4. 在任务页选分类和地形标签 terrain。窗口行数保留 12，每次移动 2 行。保留示例预选输入，确认标签不在输入中。试着把已选作输入的 hip_left_deg 误选为分类目标，点「核对设置」，看到提示后把目标恢复为 terrain。再次核对，确认电流单位为 A、扭矩单位为 N·m。选择「保存清单」把 TXT 保存在本机，点击「确认并预览」。应看到 8 组训练、2 组验证、2 组测试，对应 536、134、134 个窗口。窗口可重叠，不代表独立人数。2136 条可见时间未知，不可以由此声称实时可用。项目中的 split-review.json 含本地标识，请勿上传。
5. 没有训练扩展时可先结束检查。可点「继续项目」重新打开 project.motriloom，再到任务页核对设置，与保存的清单比较。需要训练时，按 [官方文件下载表](CPU-LINKS.md) 准备同一平台的 13 个文件，再点「选择已核验的离线依赖文件夹」。只选存放文件的目录。若提示缺失或损坏，按提示核对文件名及版本。程序不会替你下载或改系统环境。
6. 点「开始新训练」。训练时查看损失和验证值。点「暂停或继续」后等到显示已暂停，再点一次继续。点「停止并保留检查点」后也可恢复。若内存不足，等待其他作业结束，再用「继续项目」打开项目中的 project.motriloom。点「继续原运行」。显示已保存 1 轮时，会从第 2 轮开头重算。已训练完成的项目直接进入导出页。
7. 确认不再调参后点「最终测试并导出」，再点「独立回读」。若导出被低内存保护中断，重新打开同一项目重试导出。若已导出，只重试独立回读。max_abs_error 为 0 代表固定检查输入的结果一致，不代表预测没有误差。查看 model-card.json 对照基线，保留整个 runs 子目录，单个权重文件不含全部预处理信息。

8. 下次点「继续项目」打开原项目，直接到第 5 步查看报告。勾选「计划、执行与对照」查看每个类别的样本数和混淆矩阵。行是真实类别，列是预测类别。查看已有报告无需重做最终测试，不会重新加载权重。

## 训练前先数窗口 · Check windows before training

第 3 步的「窗口行数」表示每个样本包含多少行连续观测，「每次移动」表示下一个窗口往后移几行。单位都是保留的观测行，范围为 1–256。默认每窗 12 行，每次移动 2 行。先隔离分组，再沿每条序列取窗。预测还需同段内的后续目标。修改后重新勾选确认，点「预览划分」。

例如，三个独立批次各有 5 行合成温度记录，标签冷暖交替。默认设置得到 0 / 0 / 0 个窗口。改为 2 行后，每次移动 2 行只会选到一种标签。每次移动 1 行才能看到两种标签，训练、验证、测试各有 4 个窗口。请按观察目的和采样周期选长度，保留独立分组。重叠窗口来自同一批记录，不能算作新增独立实验。

预览无需 CPU 扩展。项目中的 split-review.json 新增 window_review，记录可用窗口数、跨间断跳过数、缺目标跳过数、问题和全空训练输入在 inputs 中的下标（从 0 开始）。请勿上传项目报告。检查成功生成报告时命令返回 0，仍须检查 issues 是否为空。它不拟合模型，不计算测试分数。预览与训练准备都会拦截跨集合完全相同的输入窗口。请核对原始分组和特征列，不要为通过检查而随意修改数值。预览通过不保证内存足够。

## 近似记录怎么处理？

第 3 步点「核对设置」，先看跨集合实际比较了多少对。两段记录走势相同不一定来自同一次采集。比如两条温度曲线的最大值与最小值相差 10，每行相差 0.005 时会提示，差 0.2 时不会。请按原始记录核对人员、实验和导出批次。若确认是同一来源，请保留原件，在工作副本里统一分组后另建项目。提示不会识别人员、删除样本或改变划分。

只比较对齐后等长、连续、无缺失且至少 12 行的整段输入。相对首行的时刻逐行相差不超过 1 微秒。每列最大绝对差不超过两段较小极差的 0.1%，常量须相同，整段至少一处不同。局部复制、变速或较大扰动可能漏检。超过 512 段、50 万个输入值或预计 100 万次成对数值比较时，整项跳过。未检查或没有命中都不能证明分组独立。跨集合完全相同的输入窗口仍会阻止确认。

「保存清单」保存的是训练前核对 TXT，含列名。项目 JSON 另含分组标识，请留在本机。v0.1.7 预览草稿会在打开时重算近似提示，仍需重新确认。

## 核对旧报告的权重

第 5 步第一行显示权重文件与本机导出摘要的比对结果。不符时请停用这个副本，核对同一次导出的可信备份。缺少权重仍可查看历史报告。摘要损坏、读取失败或文件大小达到 50,000,000 字节时无法核对。历史回读误差即使为零，也只描述过去对固定输入的比较。打开报告不会运行推理。摘要一致不能证明来源、配置或分数可信，也不能识别权重和摘要被一起替换。换文件后请重开项目。

## 修改设置后想回到原运行

已有运行时，在任务页改动设置并打开清单，可以看到变更前后的目标、单位或窗口。点「返回修改」不会保存预览。「确认并预览」会在项目内更新一份草稿，草稿需要重新核对。下次在导入页选「打开预览草稿」或「继续项目」，两者都选择原来的 project.motriloom。要续训或找回原报告，请用「继续项目」。保留完整项目，不要上传清单或分组信息。

## 结束练习

关闭程序前等当前操作完成。源码版没有图形卸载器。项目保存在其他位置后，可保留旧程序目录用于回退。请管理员只移除已确认的程序文件，保留项目和新增文件。不要把含人员标识的检查报告发给其他人。

**支持范围**　Windows 独立桌面使用合成数据和历史报告自动操作 Tk 控件。人工双击、Debian 本版图形界面与本版完整训练待验。合成结果不代表实际效果。

© 2026 TechABJ · zeruik@qq.com

## 首次使用向导 / Get started


开发树首屏显示当前解释器、Tk 与可用内存估计。选择「首次使用向导」可刷新检查，用 Escape 返回。仅检测当前运行环境，不搜索其他 Python，不联网，不运行训练库。图形界面本身需要已有 Python 3.12 和 Tk，Windows 启动脚本还需要 Python 启动器。若已有 Python 但不能显示窗口，可请维护者运行 python -ISB -X utf8 core.py doctor。发现 Tk 模块不保证能显示窗口。看到扩展文件也不保证训练可用。

1. 选「托盘练习」，在程序目录外选择保存位置。每个合成托盘 24 条观测，共 6 组。时间戳与可用时刻均用毫秒。将单位误选为秒会被拦截，改回 ms 后点「核对时间与分组」。
2. 点「核对设置」。质量 mass_g 与电压 signal_V 用于分类，label 是设计的合成类别。一个空电压出现在两个重叠训练窗口中，保留缺失掩码。每个托盘只属于一个集合。默认 4 行窗口，步长 2，训练/验证/测试各有 44/11/11 个窗口。确认预览只保存设置和划分证据。
3. 下次在向导点「继续项目」，选 project.motriloom，再点「复算计划」。3 轮、30 秒、种子 42 是预算。没有训练就不会产生分数或权重。低内存或缺依赖不影响复算。需要训练时请维护者按发行包 CPU-LINKS.md 准备并核验离线文件。内存估计只是当时快照，资源充足后再检查。检查不会自动转为训练。

Choose Get started → New lesson. Select a local folder outside the app. Verify ms and available_ms, then Check clocks and Check settings. The synthetic tray exercise uses mass and voltage, including one missing voltage, with 44/11/11 windows split by tray. Confirm to save a plan. Reopen project.motriloom and choose Resume plan to verify it without training. The CPU check inspects files only. Use a maintained Python 3.12 and Tk setup and have a maintainer check any optional offline wheels. The two Kinet examples remain separate, read-only decision reviews.

### 纠错和打印练习总结 / Correct and print a worksheet

1. 在内置合成托盘项目的第 2 步核对时间与分组。每个托盘从零计时，漏选 subject 会把不相干的时钟当成重复记录。不要删行。点「修正映射」恢复整套练习字段，可用同一按钮撤销。只改当前选择，未写入原件或保存新计划。外部表格不提供这个快捷修正。
2. 核对设置，确认预览。第 4 步点「练习总结」即可查看未训练的分类计划。一个空电压值在默认重叠窗口里影响两个训练位置。改变窗口或特征会改变计数。验证与留出只列窗口数，预算不表示已执行。
3. 选「导出 TXT」，保存在项目之外，用文本编辑器的打印功能输出。保留原 TXT 不重新保存。Escape 返回。下次重开项目，选「复算计划」并继续，在「练习总结」中选「核验 TXT」。错误计划、已开始运行、原件变化或 TXT 字节变化都会阻止通过。核验说明内容一致，不能证明作者身份。
4. 维护者可运行 python -ISB -X utf8 core.py worksheet PROJECT 查看内容，或用 worksheet-check PROJECT FILE.txt 核验 GUI 导出的原始 UTF-8 BOM 文件。终端输出重定向可能改变编码，不用于代替导出。

Each tray starts at zero. Keep all records and choose Fix to restore the built-in mapping, or Undo to reverse it before saving. Confirm the preview, open Worksheet in step 4 and save TXT outside the project. Print from a text editor without resaving. Reopen the project, resume the plan and verify the original TXT. The worksheet describes an unstarted plan only. Holdout values, row identifiers and scores are excluded.
