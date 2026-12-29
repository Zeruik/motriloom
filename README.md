# 融训 · MotriLoom 0.1.15rc2

MIT · TechABJ · zeruik@qq.com

**源码预览，解压即可使用已有环境。** 需要维护者准备好的 Python 3.12、Tk，Windows 还需要 Python 启动器。没有这些组件请先联系维护者。无需下载训练库。

1. 完整解压到新目录。进入 Core，Windows 打开 MotriLoom.cmd，Linux 图形桌面运行 sh MotriLoom.sh。Templates 是构建材料。源码无需运行 Setup。
2. 首次使用向导 → 托盘练习 → 新建项目。保留默认设置，确认 ms、available_ms 和 subject。确认预览后应见 44 / 11 / 11 个窗口。
3. 打开 Receive.cmd 或 sh Receive.sh，选择 Tray.mlplan 和刚创建的 project.motriloom。将核验 JSON 另存至项目外。详见 [入门指南](Core/START-HERE.txt)。
4. 仅完整 Kit.zip 使用 Setup。缺少 Core.zip 请重新解压 Kit 或直接使用源码。摘要不符请停止，核对同版原包。保留旧副本和各自的 Kit 以便回退。

Windows 独立 Tk 自动化与 Debian CLI 范围。两端缺训练扩展，接收仅核对来源、计划、预处理，无训练或评估。Linux GUI、人工双击、读屏、Windows 符号链接及完整训练未验。

## English

Source preview. Extract fully. Use a maintained Python 3.12 with Tk and the Windows launcher where applicable. Open Core/MotriLoom.cmd or run sh MotriLoom.sh inside Core on a Linux desktop. Templates contains build inputs only. Choose Get started → New lesson. Keep defaults and check ms, available_ms and subject. Expect 44 / 11 / 11 windows. Use Receive to pair Tray.mlplan with project.motriloom. Save JSON outside your project. See the [guide](Core/START-HERE.txt).

Only run Setup from a fully extracted Kit.zip. If Core.zip is missing, extract again or use Core directly. Stop on mismatch. Retain each kit for removal. Automated isolated Windows Tk and Debian CLI only. Neither host had the training extension. Receipt verification checks source, plan and preprocessing only. Linux GUI, manual double-click, screen readers, Windows symlinks and full training remain unverified.

## 维护者 / Maintainers

在全新源码目录运行 / From a fresh source directory run python -ISB rebuild.py with Python 3.12. Extract Kit.zip separately and open START.html. Verify GitHub source archives by file using SHA256SUMS. 以下摘要仅适用于重建的 Kit.zip / Rebuilt Kit.zip only.

SHA-256 0264014e514b7f474aa6260180f14944fc2710a37dcb4b567c3d1b2e49c0de70
