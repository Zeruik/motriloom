# 融训合成交换包 v1 / Synthetic exchange v1

在第一步选择「交换包」，点「生成练习」，选择一个本地目录。程序会新建文件夹并显示两份练习的预期摘要。复制对应的 64 位摘要到上方，按类型选择同名文件。重新打开时仍要提供摘要。外部合成包只使用可信来源另行交付的摘要，不能从待验文件中取。摘要不证明身份、时钟同步或内容真实性。

In step 1 open Exchange, choose Examples and select a local parent folder. Copy the expected digest for one exercise into the field and click the corresponding profile to open its file. Reopen with the same digest. For other synthetic packages require a trusted, separately delivered digest. Never derive trust from the file under review.

| 文件 / File | 预期 SHA-256 / Expected SHA-256 | train |
|---|---|---|
| climate.mlpair | 9592795abde455e010e6668e800a976580ae21fc0b763a80c14b01d93de67714 | 1/4 |
| sorting.mlpair | c03fecc776f9ca876556a9fff425dea23365c8bf42e1169a88290384ca6694d6 | 0/3 |

温湿度例有一对确认未知、一对超龄、一对提前量不足。分拣例有一对确认迟到、两对采集差超限。首对采集区间 [90,91] 和 [70,71] 的最大差为 21 ns，超过 20 ns。先核对时钟误差和证据交付，不能凭覆盖率放宽科学要求。数值和时间为构造的边界练习，无真实物理性能含义。留出仅显示总数，不训练，不修改项目。

These are constructed edge cases. The first sorting pair differs by up to 21 ns despite a 20 ns start-time difference. Inspect uncertainties and delivery before interpreting coverage. No forecast, training, fallback search or model score. Only holdout totals are reported. Source files remain unchanged.

## Strict producer contract

Use one regular local .mlpair file, UTF-8 JSON without BOM, at most 1 MiB. The independent lowercase SHA-256 covers **all raw bytes**. No unknown, duplicate or missing fields. Arrays contain 1–4096 records each. All numeric fields are JSON integers in [0, 2^53−1], except value may also be negative down to −(2^53−1). Numeric magnitudes are not calibrated or validated for physical plausibility.

- Exact top-level fields are schema = "motriloom.exchange/1", synthetic = true, profile, units, clock = "segment-relative", time_unit = "ns", policy, main, aux, log, decisions, digests. Declare a shared clock per segment. Use a new segment on reset.
- The operator must explicitly select profile. climate units must equal ["temperature","m°C","humidity","0.001%"]. sorting requires ["mass","mg","width","µm"]. The first field and unit belong to main, the second pair to aux.
- policy contains max_age_ns, max_skew_ns, min_lead_ns. Limits are inclusive.
- Every row has group, session, segment matching [A-Z][A-Z0-9]{0,15}. Group codes are stable across sessions. Pseudonyms cannot establish real independence.
- main and aux rows additionally contain n, lo, hi, received, ready, value. Use unique counters within sequence and stream. Require lo ≤ hi ≤ received ≤ ready. The closed interval [lo,hi] bounds capture.
- log rows additionally contain source ("main" or "aux"), n, visible (predictor delivery), known (evidence confirmation). Exactly one entry per sample. Either time may be explicitly null, excluding this proposal. Known delivery must be at or after ready. Confirmation cannot precede a known delivery.
- decisions rows additionally contain split ("train", "validation" or "holdout"), tick, main and aux. Reference one counter per stream within the same sequence. Every sample must be referenced. No duplicate sequence/tick and no group in more than one partition. Counts refer to proposals, not independent observations.
- digests contains exactly main, aux, log, decisions. Each lowercase SHA-256 covers the corresponding array in original order serialized as UTF-8 JSON, sorted keys, literal Unicode, compact separators and one trailing LF. Embedded checksums detect inconsistent sections. The external digest pins the entire bundle including policy.
- First applicable reason wins. Reject the proposal for a future upper bound, excessive age from the earliest lower bound, unknown evidence, late evidence, insufficient lead from the latest delivery or confirmation, then excessive worst-case skew max(hiA−loB,hiB−loA). All other proposals match. Only non-holdout decisions among the first 30 receive detail.

Maintainers can generate examples with `python -ISB motriloom/exchange_examples.py NEW_DIRECTORY` and recompute with `python -ISB core.py exchange PROFILE FILE SHA256`. Invalid packages exit 2. A valid zero-match report exits 0.

## 与 Kinet 的边界 / Scope

参考 [Kinet v0.9.0 公开配对规范](https://github.com/Zeruik/Kinet/blob/ed0a77f1a9234dbad44874a3c547d2c900c0c7aa/docs/PAIR-POLICY.md) 的保守时间边界。融训只核验包内指定的一对候选，不重建目录前缀或时钟证明，不读 Kinet 0.9 的原生记录。旧 0.8 固定样例仍用原入口。

This independent format shares timing concepts only. It does not validate Kinet catalogs, recover checkpoints or implement kinet.pair-record/1. No upstream runtime or example files are included.

## 另存与复算决策清单 / Save and verify a decision review

选定合成包并通过上方核验后，点「另存决策清单」，选择未使用的 .mlreview 文件名。清单包含非留出组的匿名代号和通过配对的测量值，请保存在本地。保留原包和另行取得的摘要。重开交换包窗口，按原类型和摘要重新选择原包，再点「复算清单」。换包或改摘要后须重新核验。若清单不一致，保留原件，核对来源和版本，再另存新文件。不要将清单当作训练表或凭它恢复原始证据。

After verifying the source choose **Save review** with an unused .mlreview filename. To verify later, select the original package again with its independent pin and profile, then choose **Verify review**. The app regenerates the complete review from the original bytes and compares it byte for byte. Keep the source, trusted digest and local review together under your control. The review contains non-holdout aliases and accepted measurements. It cannot authorize a source, reconstruct missing evidence or run training.

- `python -ISB core.py exchange-save PROFILE SOURCE.mlpair SOURCE_SHA256 NEW.mlreview`
- `python -ISB core.py exchange-check PROFILE SOURCE.mlpair SOURCE_SHA256 EXISTING.mlreview`

The output is canonical UTF-8 JSON using the same serialization as section digests. Schema `motriloom.decision-review/1` binds source schema and raw SHA-256, four section digests, profile, units, time base, policy, mapping rules, holdout total, non-holdout rows and their digest. The terminal reports a separate SHA-256 of the full review. Whole-source digests can change when later samples change. Never feed these, IDs or diagnostics into a model.

每条非留出决策保留分组、会话、段、集合、决策纳秒、主辅序号与结果。仅 matched 写入两项原始整数测量和双方可见与确认的最晚时刻。其他决策保留在分母，测量与联合可用时间均为 null。留出只给总数。单位、区间和日志要回查原包。文件采用独占新建，若写入中断，请使用新文件名重新生成。

## 研究表对照 / Research table boundary

只读核对 [Kinet 开发提交 38c26f5](https://github.com/Zeruik/Kinet/blob/38c26f526015f280974f51f82a894c78277f5cad/docs/RESEARCH.md)。该提交描述的 9/12 是上游合成演示结果，融训没有从原档独立复现。下表为接口对照，不提供原生导入。请勿重命名 CSV、补齐猜测值或用普通单表预览代替证据核验。

| Kinet research field | MotriLoom v1 boundary |
|---|---|
| subject, session, experiment | Conceptually group, session, segment. Preserve identity across sessions. Never truncate or fold aliases. An explicit split by subject is absent and must not be inferred. |
| run_id, seq, predictor, reference, epoch, device, clock | Preserve these scope keys in a future native adapter. A shared relative segment cannot prove their equivalence. |
| decision_ns, capture bounds, source_ns | Tick is a decision only. Keep integer reference intervals. Never subtract local clock readings across streams. |
| received_ns, predictor_visible_ns, evidence_known_ns | Receipt, predictor delivery and evidence differ. The research header lacks v1 ready time. Do not infer it. Joint visibility uses the latest delivery or confirmation only for a verified match. |
| ax, ay, cx, cy, frame | Four planar quantities in m/s² and m cannot map to either v1 scalar profile. No label or prediction horizon. |
| missing_confirmed, filtered, outside, uncertain | Preserve a gap. A status alone cannot distinguish missing, unknown and late receipts. Never fabricate v1 source counters, timestamps, reasons or zeros. |
| policy, catalog, checkpoint and record digests | Require a separately trusted plan, table receipt, prefix membership and original evidence verification. Section digests cannot replace them. |

A future adapter requires a stable producer contract, permitted fixtures with original proofs, independent trusted pins and explicit grouping. This preview neither executes Kinet tools nor accepts research plans or CSV as exchange packages.
