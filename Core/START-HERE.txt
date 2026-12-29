# 融训 · 本地接收练习 / MotriLoom offline review

0.1.15rc2 离线源码预览，兼容上一版托盘练习。使用维护者提供的 Python 3.12 和 Tk，Windows 另需 Python 启动器。先完整解压到新目录，保留旧版，项目和报告另存到程序目录外。无需训练扩展。

**已有交接材料**　打开 Receive.cmd 或在 Linux 图形桌面运行 sh Receive.sh。选「选择交接单和项目」，先选 .mlplan，再选配套项目副本里的 project.motriloom。请保留 raw、空 runs 和划分记录。只有交接单无法还原任意项目。已运行的项目请回主窗口查看历史，勿删除记录。

**第一次练习**　打开 MotriLoom.cmd 或 sh MotriLoom.sh，在「首次使用向导」选择「托盘练习」。选本机空目录，核对毫秒、available_ms 和 subject。保持默认质量、电压、分类标签和预算不变，点「核对设置」和「确认并预览」。看到 44 / 11 / 11 个窗口即可停止。返回第 1 步 → 首次使用向导 → 接收计划，选择随包的 Tray.mlplan 和新生成的项目。也可从第 4 步「训练前审核」核对交接单。

**怎样读结论**　交接单相符表示本地复算与计划匹配。只有已获得可信本地文件时才点「核对离线包」。缺件时仍可预览。文件字节相符不能证明训练库已安装或能加载。窗口不会安装、联网或启动训练。

**怎样保留原件**　「另存核验」在项目外生成新的 JSON。仅内置、未运行的托盘练习可另存干净副本。关闭接收窗口，回到主窗口打开新副本再试改。第 2 步「复算计划」可撤销未保存的修改。接收窗口不会替换主窗口中的项目。

## English

Offline source preview 0.1.15rc2. Extract separately. Requires maintained Python 3.12 with Tk and the Python launcher on Windows. Open Receive.cmd or run sh Receive.sh on a Linux desktop. Choose the receipt, then project.motriloom from a complete unused local copy. For a first exercise open MotriLoom, choose Get started → New lesson, keep the defaults and confirm the preview. Pair that project with Tray.mlplan. Choose Files only for an existing trusted local wheel directory. Save JSON outside the project. Copy creates a separate synthetic tray lesson with no runs. Training remains untested.

Without a display use python3.12 -ISB core.py plan-receive PROJECT FILE.mlplan [WHEELS] [--out NEW.json]. A successful report can still say the host is blocked. See OFFLINE-RECEIVE.md.

仅供离线核验。接收成功只表示来源、计划与预处理复算相符。训练扩展未安装。Linux 图形界面、人工双击、读屏、Windows 链接保护和完整训练未验。
Offline review only. Source, plan and preprocessing checks do not establish training readiness. No training extension installed. Linux GUI, manual double-click, screen reader, Windows symlinks and full training unverified.
