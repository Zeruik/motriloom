![MotriLoom](motriloom.svg)

# MotriLoom Core · 融训 0.1.1

**MIT 源码预览 · MIT source preview**

用虚构的传感器和视觉特征表学习多模态数据检查与离线训练。示例按人员分组，方便教师演示为什么相邻窗口不能随机跨集。仅供离线观察，不连接设备或生成控制指令。

Teach offline analysis with synthetic sensor and visual feature tables. The lesson groups records by person before windowing. No hardware control or deployment.

## 从合成示例开始 · Start with a synthetic lesson

1. Windows 需本机已安装 Python 3.12、Tk 和 Python 启动器。下载并完整解压 [源码](https://github.com/Zeruik/motriloom/archive/refs/heads/main.zip)，进入 MotriLoom-Core，双击 Setup.cmd，再打开安装副本里的 MotriLoom.cmd。
   On Windows, provide Python 3.12 with Tk and the Python launcher. Extract the archive, open MotriLoom-Core, run Setup.cmd and launch MotriLoom.cmd from the installed copy.
2. 创建合成示例，选择 timestamp_ms 和 ms，核对标签后查看分组。基础版支持 CSV、TSV 和扁平 JSONL。视频请先转换为带时间戳的特征表。
   Create a synthetic lesson, select timestamp_ms and ms, then confirm the labels and inspect the split. Use CSV, TSV or flat JSONL with timestamped visual features.
3. [双语指南与可选 CPU 安装 / Guide and optional CPU setup](MotriLoom-Core/README.md) · [SBOM](MotriLoom-Core/SBOM.json) · [第三方说明 / Notices](MotriLoom-Core/NOTICE.md)

## 验证边界 · Evidence and limits

Windows 在中文路径用自动化 Tk 控件测试。GBK 宿主下检查结果及错误均可重定向为 UTF-8 JSON。独立安装的 PyTorch CPU 使用 12 组合成记录，第 1 轮暂停并停止，恢复到第 3 轮，留出评估后导出 safetensors。新进程回读固定探针最大绝对误差为 0。该结果只验证流程，不能证明真人表现或实时性。训练后仅更新说明与 pip 子进程 UTF-8 参数，最终包复验了安装与重定向。独立 Linux 和人工双击未验。

Windows tests used automated Tk controls, Chinese paths and UTF-8 JSON redirects on a GBK host. An optional CPU run on 12 synthetic groups paused and stopped after epoch one, resumed through epoch three, evaluated held-out groups and exported safetensors. A fresh process reproduced the fixed probe with zero maximum absolute difference. No human or real-time performance claims. Only documentation and a pip UTF-8 flag changed after training. Installation and redirects were checked on the final package. Linux and manual double-click launch remain unverified.

**校验 / Integrity** · MotriLoom-Core-0.1.1-source.zip SHA-256

`17040cf02056492a6c7c0323fbbef74e71c7233446f113434d7143f928e131a6`

该哈希仅适用于单独打包的源码 ZIP。GitHub 自动归档含外层说明和品牌文件，使用 [逐文件清单](MotriLoom-Core/core-files.json) 校验核心目录。未捆绑 Python、PyTorch、Qt 或视频库。
The hash applies only to the separately packaged ZIP. GitHub archives include this outer README and branding. Check the Core directory against the linked file manifest. Python, PyTorch, Qt and video libraries are not bundled.

© 2026 TechABJ · zeruik@qq.com · [MIT](LICENSE)

