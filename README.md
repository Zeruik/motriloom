# 融训 MotriLoom · KR12

**一份空窗口，能说明台灯没有读数吗？**  
**Does an empty window prove that a lamp had no readings?**

[下载独立练习 ZIP / Download the exercise](https://github.com/Zeruik/motriloom/archive/refs/heads/lesson-handoff.zip) · MIT · TechABJ

解压后用浏览器打开 **Read-first.html**。无需安装。先看 A，想想读者在截止时刻掌握了哪些证据，再展开逐行复核。对照 B 的第 4、5、6 条，分清缺确认时间、缺收件记录、来源可见时间未知。C 换成台秤，看看一份相符历史能说明什么。

Extract the ZIP and open **Read-first.html** locally. No installation is required to read it. In A, ask what the reader could know at the cutoff. Expand the row report. In B, compare rows 4–6 for absent confirmation times, missing receipts and unknown source visibility. In C, consider what a single matching scale history can establish.

| 窗口 / Window | 可用行 / Rows | 逐字节相符的历史 / Byte-identical matches |
|---|---:|---|
| A · 台灯 / Lamp | 0 | late, unwitnessed, withdrawn |
| B · 台灯 / Lamp | 2 | at, future, later-stamp, pending |
| C · 台秤 / Scale | 0 | original-before |

**空窗的原因未知。** A 的第 0 条可能遇到映射迟知 1 ns、缺收件记录或恰好撤回。C 在这八份历史中只有一个匹配，仍不能证明真实来源。时间是模拟相对时间。采集与来源可见用毫秒，截止和换算后的时间区间用纳秒。读者收件不能证明融训收件。

**An empty view alone cannot establish why.** In A, row 0 could involve a clock mapping learned 1 ns late, a missing receipt, or withdrawal at the cutoff. C is unique only among these eight histories. All clocks are simulated and relative. Capture and source visibility use ms. Cutoffs and converted intervals use ns. A reader receipt cannot establish delivery to MotriLoom.

## 保存与重开 / Save and reopen

只阅读请打开 **Read-first.html**。要复算，请完整解压到可写的新文件夹，在该目录打开终端，选择一条命令。需要已有 Python 3.12 或 3.13，不联网安装任何内容。  
To read, open **Read-first.html**. For replay, extract into a fresh writable folder. Open a terminal there and choose one command. Requires an existing Python 3.12 or 3.13. No downloads.

| 平台 / Platform | 启动 / Start |
|---|---|
| Linux | `python3 -ISB trace.py` |
| Windows（需 Python 启动器 / launcher required） | `py -3.12 -ISB trace.py` 或 / or `py -3.13 -ISB trace.py` |

1. 选 **B**，回车，再选 **1**。两条读数与四份历史相符。菜单每次完成一项后退出。  
   Choose **B**, press Enter, then **1**. Two rows match four histories. Each action exits.
2. 再启动，选 **B → 2**。练习目录新增 `saved-B.json`。有同名文件时会拒绝覆盖。  
   Restart and choose **B → 2** to create `saved-B.json` beside the lesson. Existing files are preserved.
3. 重新启动，选 **B → 3** 核对。**Q** 取消。若报告缺失或已变更，保留原件，重新解压到另一目录再试。不要把残留的 .partial 文件当作报告。  
   Restart with **B → 3** to verify. **Q** cancels. For missing or changed reports keep the originals and retry in a fresh extraction. Ignore leftover .partial files.

菜单使用旧版已发布的固定窗口摘要。匹配仅说明本练习的窗口与复算报告一致。保存需要同目录硬链接支持。若无法保存，请用 1 查看。旧版原始 JSON 报告可复制到空目录内相应的 saved-A.json、saved-B.json 或 saved-C.json 位置核对，保留 UTF-8 和 LF。回退请单独解压 [原版 KR12](https://github.com/Zeruik/motriloom/archive/c8938f3ba2368c5d320e69572e740c1070771eaa.zip)，它只支持旧命令。

The menu uses fixed digests from the original lesson. A match confirms consistency within the exercise only. Saving needs local hard links. Use 1 if unavailable. To check a previous raw JSON report, copy it into an unused saved-A.json, saved-B.json or saved-C.json slot in a fresh extraction. Preserve UTF-8 and LF. For rollback extract the linked KR12 snapshot separately. It supports the earlier commands only.

## 离线复算 / Offline replay

有 Python 3.12 或 3.13 的读者可在解压目录运行以下命令。仅需标准库。  
With Python 3.12 or 3.13, run these commands in the extracted folder. Standard library only.

```sh
python3 -ISB trace.py A.json
python3 -ISB trace.py B.json --json
python3 -ISB trace.py C.json
python3 -ISB check.py
```

程序先核对 histories.json 的摘要，再从八份精简的合成记录、时钟映射和收件证据重建窗口。它逐字节比较窗口，忽略文件名。改动换行、单位、截止时间或补填缺失时间都可能导致拒绝。请从 ZIP 重新解压原件。check.py 用临时副本检查拒绝和重开，原件保持不变。

The reader verifies histories.json against its embedded digest, rebuilds views from eight reduced synthetic histories, clock mappings and receipts, then compares the exact bytes. The filename has no effect. Changed line endings, units, cutoffs or filled timestamps can cause refusal. Extract a fresh copy. The checks use temporary copies for rejection and recovery.

## 使用范围 / Scope

这是独立教学材料。仅支持随附的三个固定窗口。事后报告包含后来获知的事实，不得作训练输入。不能据此证明来源独立性、实际交付或模型性能。未包含桌面应用、通用 Kinet 导入器、训练环境或真实观测。

Standalone teaching material for these three fixed windows only. Reports include later knowledge. Keep them out of model inputs. Matching cannot prove origin, source independence, actual delivery or model performance. No desktop application, general Kinet importer, training environment or physical measurements are included.

### 历史验证 / Historical checks

[提交 805c995 / Commit 805c995](https://github.com/Zeruik/motriloom/commit/805c99587c5a77861b03d423ecce3b41512c49a5) · [GitHub Actions #53257914736](https://github.com/Zeruik/motriloom/actions/runs/53257914736)

| x64 平台 / Platform | 通过的 CPython 版本 / Passed |
|---|---|
| Ubuntu | 3.12.3, 3.13.18 |
| Windows | 3.12.10, 3.13.17 |

该提交的四组命令行测试均通过，覆盖 A/B/C、菜单保存与重开、错误拒绝、重定向 UTF-8 输出及测试前后原件校验。未验证 Windows 启动器、人工双击、浏览器交互、ARM 或模型训练。

All four CLI jobs at that commit passed. They checked A/B/C, menu save and reopen, rejection cases, redirected UTF-8 output and file integrity before and after testing. The Windows launcher, manual double-clicks, browser interaction, ARM and model training were outside the test scope.

文件许可与来源见 [NOTICE.md](NOTICE.md)。解压后可用 `sha256sum -c SHA256SUMS` 校验各文件。请从可信的固定提交取得清单。  
See [NOTICE.md](NOTICE.md) for licenses and provenance. Use `sha256sum -c SHA256SUMS` after extraction. Get the manifest from a trusted fixed commit. Individual file hashes do not apply to the ZIP itself.
