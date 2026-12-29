# 小车决策复算 / Cart decision review

离线练习，已有 Python 3.12 和 Tk 即可。Windows 另需 Python 启动器。仅合成小车，未提供标签或独立训练组。无需联网、PyTorch 或 Kinet 软件。

1. 打开「交换包 / Exchange · Kinet 0.10」，点最上方「小车」。程序按固定摘要核对两个文件。对照下表和独立发布的 [SDK 文档](https://github.com/Zeruik/Kinet/blob/v0.10.0/docs/SDK.md)。外部摘要栏只供手动选取的外部文件使用。
2. 核对 world_xy、加速度 m/s²、坐标 m、年龄上限 55 ms、偏差上限 3 ms 和提前量 4 ms。索引 0 和 5 配对，1 不确定，2 超差，3 缺确认，4 被过滤。点「另存决策清单」，保存到程序目录外的新文件。
3. 退出后重开「交换包」，点「小车」再点「复算清单」，选上次的 .mlreview。也可先点「过期」再选小车清单，应拒绝。过期样例本身 0/6 有效，不要填零。复算需原件。不要向他人发送私有清单。
4. 已保存且尚未运行的普通训练项目可在「继续项目」打开。回第 1 步核对小车，关掉交换窗口，再回第 2 步「复算计划」，核对原设置、分组和预算，确认后进入训练页。审核不会写入项目、导入标签或开始训练。

| Synthetic case | Published manifest SHA-256 | Expected |
|---|---|---|
| cart | 926bcade295760a824d544e4678322d1f80c662caa8ed3bbebcb8e78d7553884 | 2/6 |
| expired | 28ffbc39a5e09635431b78f217c83730f44839f05e0b7d945875bdc8326508e0 | 0/6 |

Open Exchange → Cart, check the independent pin above against the linked release documentation and inspect the four measurements at rows 0 and 5. Save review outside the installation. Restart, select Cart again, then Verify review. Expired must reject the Cart review. To use a different pair, supply its own trusted digest and select manifest.json alongside decisions.csv. No label, training or raw database import. Resume plan rechecks a separate confirmed project without changing it.

The original fixture pairs from Kinet 0.10.0 SDK exchange.pyz samples/cart and samples/expired are synthetic. © 2026 TechABJ <zeruik@qq.com>, MIT, see LICENSE. No SDK executable is bundled. A matching digest checks integrity only. It does not prove authorship, rights, group identity or the original sensor evidence.
