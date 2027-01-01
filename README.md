# 融训 MotriLoom · KR12

**一份空窗口，能说明台灯没有读数吗？**  
**Does an empty window prove that a lamp had no readings?**

[下载独立练习 ZIP / Download the exercise](https://github.com/Zeruik/motriloom/archive/refs/heads/kr12-lesson.zip) · MIT · TechABJ

解压后用浏览器打开 **Read-first.html**。无需安装。先看 A，想想读者在截止时刻掌握了哪些证据，再展开逐行复核。对照 B 的第 4、5、6 条，分清缺确认时间、缺收件记录、来源可见时间未知。C 换成台秤，看看一份相符历史能说明什么。

Extract the ZIP and open **Read-first.html** locally. No installation is required to read it. In A, ask what the reader could know at the cutoff. Expand the row report. In B, compare rows 4–6 for absent confirmation times, missing receipts and unknown source visibility. In C, consider what a single matching scale history can establish.

| 窗口 / Window | 可用行 / Rows | 逐字节相符的历史 / Byte-identical matches |
|---|---:|---|
| A · 台灯 / Lamp | 0 | late, unwitnessed, withdrawn |
| B · 台灯 / Lamp | 2 | at, future, later-stamp, pending |
| C · 台秤 / Scale | 0 | original-before |

**空窗的原因未知。** A 的第 0 条可能遇到映射迟知 1 ns、缺收件记录或恰好撤回。C 在这八份历史中只有一个匹配，仍不能证明真实来源。时间是模拟相对时间。采集与来源可见用毫秒，截止和换算后的时间区间用纳秒。读者收件不能证明融训收件。

**An empty view alone cannot establish why.** In A, row 0 could involve a clock mapping learned 1 ns late, a missing receipt, or withdrawal at the cutoff. C is unique only among these eight histories. All clocks are simulated and relative. Capture and source visibility use ms. Cutoffs and converted intervals use ns. A reader receipt cannot establish delivery to MotriLoom.

## 离线复算 / Offline replay

有 Python 3.12 的读者可在解压目录运行以下命令。仅需标准库。  
With Python 3.12, run these commands in the extracted folder. Standard library only.

```sh
python3 -ISB trace.py A.json
python3 -ISB trace.py B.json --json
python3 -ISB trace.py C.json
python3 -ISB check.py
```

程序先核对 histories.json 的摘要，再从八份精简的合成记录、时钟映射和收件证据重建窗口。它逐字节比较窗口，忽略文件名。改动换行、单位、截止时间或补填缺失时间都可能导致拒绝。请从 ZIP 重新解压原件。check.py 用临时副本检查拒绝和重开，原件保持不变。

The reader verifies histories.json against its embedded digest, rebuilds views from eight reduced synthetic histories, clock mappings and receipts, then compares the exact bytes. The filename has no effect. Changed line endings, units, cutoffs or filled timestamps can cause refusal. Extract a fresh copy. The checks use temporary copies for rejection and recovery.

## 使用范围 / Scope

这是独立教学材料。仅支持随附的三个固定窗口。事后报告包含后来获知的事实，不得作训练输入。不能据此证明来源独立性、实际交付或模型性能。未包含桌面应用、通用 Kinet 导入器、训练环境或真实观测。已验证 Linux x86-64、CPython 3.12.16 命令行。其他平台与浏览器交互未实测。

Standalone teaching material for these three fixed windows only. Reports include later knowledge. Keep them out of model inputs. Matching cannot prove origin, source independence, actual delivery or model performance. No desktop application, general Kinet importer, training environment or physical measurements are included. CLI tested on Linux x86-64 with CPython 3.12.16. Other platforms and interactive browser use remain unverified.

文件许可与来源见 [NOTICE.md](NOTICE.md)。解压后可用 `sha256sum -c SHA256SUMS` 校验各文件。请从可信的固定提交取得清单。  
See [NOTICE.md](NOTICE.md) for licenses and provenance. Use `sha256sum -c SHA256SUMS` after extraction. Get the manifest from a trusted fixed commit. Individual file hashes do not apply to the ZIP itself.
