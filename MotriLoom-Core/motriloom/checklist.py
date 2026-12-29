"""Read-only teaching summary. Never include data rows, file paths or held-out scores."""
import json
from .common import check, identity, local_file, new_id
from .tables import TIME_SCALES, unit_of, clock_unit, candidates, clock_basis

WINDOW_HINTS = {
    'empty': '有集合没有窗口。请在第 3 步缩短窗口，检查间断和目标。 / Empty split. Check window, gaps and targets in step 3.',
    'classes': '训练窗口需覆盖 2–128 类，请检查标签和步长。 / Check labels and stride. Training requires 2–128 classes.',
    'unseen': '训练窗口未覆盖所有类别，请核对标签或补充独立训练记录。 / Check labels or add independent training data.',
    'missing_input': '某输入在训练窗口中全为空，请核对字段及可见时间。 / Check inputs and visibility in training windows.',
    'duplicate': '不同集合有完全相同的输入窗口。请核对重复记录、分组和输入列。 / Duplicate window across splits. Check copies, groups and inputs.',
    'budget': '窗口总量过大，请增大步长或缩短窗口。 / Increase stride or shorten the window.',
}


STREAMS = {'primary':'主表 Primary', 'secondary':'视觉 Visual'}
ROLES = {'time':'采集列 Clock', 'time_unit':'时间单位 Unit', 'visible':'可见列 Visible',
         'person':'人员列 Person', 'session':'会话列 Session', 'experiment':'实验列 Experiment',
         'features':'输入列 Inputs'}
FIELDS = {'target':'目标列 Target', 'task':'任务 Task', 'group':'隔离依据 Group',
          'window':'窗口行数 Window', 'stride':'移动行数 Stride', 'model':'模型 Model',
          'device':'设备 Device', 'epochs':'轮数 Epochs', 'budget_seconds':'预算 Seconds'}


def display(value):
    """Keep a field name on one line even if it contains control or bidi marks."""
    if value is None or value == '':
        return '—'
    text = json.dumps(value,ensure_ascii=False)
    return ''.join(ch if ch.isprintable()
                   else ascii(ch)[1:-1] for ch in text)


def changes(previous, candidate):
    """Compare the fields editable by Core, keeping input order significant."""
    for key, label in FIELDS.items():
        if previous[key] != candidate[key]:
            yield f'{label}    {display(previous[key])} → {display(candidate[key])}'
    for role, title in STREAMS.items():
        old, new = previous[role] or {}, candidate[role] or {}
        for key, label in ROLES.items():
            if old.get(key,'') != new.get(key,''):
                yield f'{title} · {label}    {display(old.get(key))} → {display(new.get(key))}'


def trace_notice(report):
    review = report['trace_review']
    if review['limited']:
        return '近似检查超出预算，未比对。 / Similarity check skipped for size.'
    if review['matches']:
        return (f"跨集合近似 {review['matches']} 对，请核对来源。 / "
                "Similar traces across splits. Check sources.")
    return ''


def trace_lines(review):
    yield '近似记录提示 / Similarity screen · trace-v1'
    if review['limited']:
        yield '未比较任何序列，请人工核对。 / No comparisons. Review sources manually.'
    else:
        yield (f"符合条件的序列 Eligible {review['eligible']} / {review['sequences']} · "
               f"等长跨集合对 Pairs {review['pairs']} · 同时序已比 Compared {review['compared']} · "
               f"近似 Near {review['matches']}")
    yield '比较对齐后整段输入，至少 12 行、无缺失和间断、等长、相对时刻相差不超过 1 微秒。'
    yield 'Whole aligned inputs only. At least 12 rows, complete, continuous, equal length, relative times within 1 µs.'
    yield '每列最大差不超过两段较小极差的 0.1%，至少一处不同。常量列须相同。'
    yield 'Each maximum difference ≤ 0.1% of the smaller column range. Constants must match. Exact copies excluded.'
    yield '重复工况也会相似。对照原始记录核对人员、实验和导出批次。如属同一来源，请统一分组再预览。'
    yield 'Similar conditions can match. Check subjects, experiments and export batches. Group shared sources together.'
    yield '提示不认定身份，不删样本。可能漏掉局部复制或变速记录。 / No identity inference or deletion. Partial or retimed copies can be missed.'


def delivery_notice(report):
    modes = report['delivery']['basis'].values()
    if 'capture_only' in modes:
        return '缺可用时间，仅离线采集配对。 / Offline capture-only pairing.'
    if 'receipt_proxy' in modes:
        return '接收代替可用，需确认无处理延迟。 / Receipt proxy. Confirm zero processing delay.'
    return '按映射的可用时刻核对，未验证实时性。 / Mapped readiness. Real-time use unverified.'


def delivery_lines(report):
    yield delivery_notice(report)
    for key, mode in report['delivery']['basis'].items():
        yield STREAMS[key]+' · '+{
            'capture_only':'未映射，按采集时刻离线配对 / Capture time only',
            'receipt_proxy':'仅当接收即完成才可用接收列 / Receipt must equal readiness',
            'mapped':'映射列空值不可用 / Blank ready times excluded',
        }[mode]
    q = report['delivery']['pairing']
    if q is not None:
        yield f"按主表采集时刻计数，筛选前 Primary instants before filtering {report['rows']}"
        yield f"匹配最新帧 Latest {q['current']} · 沿用较早帧 Earlier {q['previous']}"
        yield f"未匹配时看最近采集帧 / When unmatched, classify the latest capture"
        yield f"尚无同组采集 No capture {q['no_capture']} · 超龄 Expired {q['expired']}"
        yield f"等待完成 Pending {q['awaiting_ready']} · 可用时刻未知 Unknown ready time {q['unknown_ready']}"
        yield '请核对两表共同时间基准和复位分段。 / Verify the shared clock and reset boundaries.'


def baseline_text(task):
    if task == 'forecast':
        return '对照：训练目标均值，同一留出集比较 MAE 和 RMSE，越低越好。 / Training mean · lower MAE and RMSE.'
    return '对照：训练集多数类，同一留出集比较准确率和宏 F1，越高越好。 / Training majority · higher accuracy and macro F1.'


def teaching_plan(project,c):
    """Header candidates only. Never rank inputs by outcomes or fit on holdout data."""
    lines=['仅为建议，未训练。请核对数据说明。 / Suggestions only. No training.',
           '第 2 步改分组和时钟，第 3 步改目标与输入。 / Edit groups and clocks in step 2, target and inputs in step 3.']
    lines.append(f"当前 Current · {c['epochs']} 轮 / epochs · {c['budget_seconds']} 秒 / s")
    for role,title in STREAMS.items():
        m=c[role]
        if not m:
            continue
        tab=project.table(m['file'])
        lines.append(title)
        blocked={m.get(k) for k in ('person','session','experiment','time','visible')}
        for k in ('person','session','experiment','time','visible','receipt','target'):
            options=candidates(tab.fields,k)
            blocked.update(options)
            if k=='target' and role!='primary':
                continue
            if options:
                caption={'receipt':'接收 Receipt','target':'目标 Target'}.get(k,ROLES.get(k))
                lines.append(caption+' · 候选 Candidates '+', '.join(map(display,options)))
        lines.append('按人员隔离，同人会话不拆开。 / Keep subjects together.' if m['person']
                     else '未选人员列，无法确认人员隔离。 / Subject isolation unverified.')
        lines.append(f"时间 Clock {display(m['time'])} [{m['time_unit'] or '?'}] · {clock_basis(m)}")
        lines.append('仅按采集配对。 / Offline capture only.' if not m.get('visible') else
                     '核对处理完成时刻和共同时间原点。 / Verify readiness and shared origin.')
        if role=='primary':
            blocked.add(c['target'])
            lines.append('所选目标 Target '+display(c['target']) if c['target'] else
                         '尚未选目标，不能训练。 / Choose a target before training.')
        stats=tab.stats()
        lines.append('数值候选，按表头显示单位。排除未来值与标签副本。 / Numeric candidates. Exclude future data and label copies.')
        for f in tab.fields:
            if f in blocked or f=='source':
                continue
            q=stats[f]
            if q['numeric'] or q['missing']==len(tab.rows):
                lines.append(f"  {display(f)} [{display(unit_of(f)) if unit_of(f) else '未知 Unknown'}] · 数值 Numeric {q['numeric']} · 缺失 Missing {q['missing']}")
    lines.extend([baseline_text(c['task']),
                  '建议 CPU 线性模型先试 8 轮、45 秒。在轮次之间检查，可能超时。 / CPU linear trial, 8 epochs, 45 s checked between epochs.',
                  '先检查窗口和验证指标。未达基线先查单位、标签与分组，勿反复查看测试集。 / Check validation first. Avoid tuning on the test set.'])
    return '\n'.join(lines)+'\n'


def checklist(project, c, report):
    check(report['config_sha256']==identity(c) and c['dataset']==project.dataset_id,
          '设置已更改，请重新核对。','Settings changed. Review again.')
    plan = report['window_review']
    counts = plan['counts']
    forecast = c['task']=='forecast'
    origin = {'synthetic':'内置合成示例 / Synthetic demo',
              'declared-synthetic':'文件声明合成 / Declared synthetic',
              'unclassified':'来源未核实 / Unverified source'}[report['origin']]
    lines = ['融训 · 训练前核对 / MotriLoom · Before training', origin,
             '仅供本地检查，含列名。没有运行模型。 / Local review with column names. No model run.',
             '', '1   要预测什么？ / What is the target?']
    if forecast:
        unit = c['primary']['units'].get(c['target'],unit_of(c['target']))
        lines.append(f"预测 Forecast · {display(c['target'])} [{display(unit) if unit else '未知 Unknown'}]"
                     f" · 向后 {plan['horizon']} 个保留行 / retained rows ahead")
    else:
        lines.append(f"分类标签 Class label · {display(c['target'])} · 取窗口末行 / last row in each window")
    lines.append(f"没有目标的候选窗 Skipped missing targets {plan['dropped_targets']} · 不补标签 / no invented labels")
    if project.meta.get('latest'):
        lines.extend(['','与原运行相比 / Changes from saved run'])
        diffs = list(changes(project.meta['config'],c))
        lines.extend(diffs or ['任务页与时钟设置相同 / Same task and clock settings'])
        lines.append('原配置 / Prior SHA-256   '+identity(project.meta['config']))

    lines.extend(['','2   单位和时间对吗？ / Check units and clocks'])
    for key, title in STREAMS.items():
        mapping = c[key]
        if not mapping:
            continue
        hz = report['rates'][key]['hz']
        rate = f'{hz:g} Hz' if hz else '频率未知 / Rate unknown'
        unit = mapping['time_unit']
        lines.append(f"{title} · {display(mapping['time'])} [{unit}] · 估算 Estimated {rate}")
        if clock_unit(mapping['time']) not in TIME_SCALES and unit in TIME_SCALES:
            lines.append('  表头未注明时间单位。请和记录说明核对秒或毫秒等单位。 / No clock unit in header. Check the source.')
        if hz:
            lines.append(f'  相邻行典型间隔 Typical interval ≈ {1000/hz:.5g} ms')
        lines.append(f"  可见列 Visible {display(mapping.get('visible'))} · 未知 Unknown {report['visibility']['unknown'][key]}"
                     f" · 迟到 Late {report['visibility']['late'][key]}")
        if key=='secondary':
            lines.append(f"  偏移 Offset {mapping['offset_ms']} ms · 最大帧龄 Max age {mapping['max_age_ms']} ms"
                         f" · 未查询 Unqueried {report['unqueried']}")
        for col in report['inputs']:
            if col['stream']==key:
                u = '未知 Unknown' if col['unit']=='unknown' else display(col['unit'])
                lines.append(f"  输入 Input   {display(col['field'])} [{u}]")
    replay=report.get('replay')
    if replay:
        lines.extend(['','配对与滑窗后的可用量 / Usable inputs after matching and windowing',
                      '按窗口内位置计数，重叠行重复计。 / Overlap counts repeatedly. Train | Validation | Test',
                      '缺失位置送入 0，另附有效标记。全空行会断开窗口。 / Missing: zero with presence mask. Empty rows break windows.'
                      if c['missing']=='mask' else '任一输入缺失即断开窗口。 / Any missing input breaks the window.',
                      f"最小保留间隔 Minimum spacing {c['sample_ms']} ms · 跳行，不插值 / No interpolation"])
        for j,col in enumerate(report['inputs']):
            values=[]
            for part in ('train','validation','test'):
                n,total=replay['present'][part][j],replay['slots'][part]
                values.append(f'{n}/{total}' if total else '—')
            lines.append(f"{col['stream']} · {display(col['field'])}   "+' | '.join(values))
            if not replay['present']['train'][j] and replay['slots']['train']:
                lines.append('训练窗没有此输入，请查配对时刻和缺失值。 / No training observations. Check readiness and blanks.')
        for role,digest in replay['sources'].items():
            lines.append(f'原件 Source {role} SHA-256  {digest}')
        lines.append('处理快照 Window replay SHA-256  '+identity(replay))
    lines.extend(['单位仅作说明，不转换输入数值。 / Input units are descriptive. No conversion.',
                  '可见时间未知时不能判断实时性。 / Unknown visibility cannot establish real-time availability.',
                  '', *delivery_lines(report),
                  '', '3   如何隔离？ / How are groups separated?'])
    primary=c['primary']
    isolation=c['group']
    lines.append(f"按 {ROLES[isolation]} {display(primary[isolation])} · 独立组 Groups {report['groups']} · split-v1")
    for role,title in STREAMS.items():
        mapping=c[role]
        if mapping:
            lines.append(title+' · '+' · '.join(ROLES[k]+' '+display(mapping.get(k))
                                                for k in ('person','session','experiment')))
    if not primary['person']:
        lines.append('没有人员列，无法验证人员隔离。 / No person column. Subject separation is unverified.')
    lines.extend([f"每窗 {plan['window']} 行，每次移动 {plan['stride']} 行 / Rows per window and stride",
                  f"训练 / 验证 / 测试窗口 Train / Val / Test    {counts['train']} / {counts['validation']} / {counts['test']}",
                  '先分组再取窗。重叠窗口不增加独立组数。 / Split first. Overlap adds no independent groups.',
                  '完全相同的跨集合窗口会拦截预览。 / Exact windows across splits block confirmation.',
                  '', *trace_lines(report['trace_review']),
                  '', '4   训练会怎样进行？ / What will training do?',
                  baseline_text(c['task']),
                  f"更新次数上限 Update ceiling {((counts['train']+c['batch']-1)//c['batch'])*c['epochs']} · 仅按训练窗口估算 / training windows only",
                  f"模型 Model {display(c['model'])} · 设备 Device {display(c['device'])} · 种子 Seed {c['seed']}",
                  f"最多 {c['epochs']} 轮，每轮遍历训练窗口。 / Up to {c['epochs']} passes over training windows.",
                  f"每批最多 {c['batch']} 个窗口，更新一次权重。 / Up to {c['batch']} windows per update.",
                  f"学习率 Learning rate {c['learning_rate']} · 控制每次更新幅度 / controls update size",
                  f"验证连续 {c['patience']} 轮无改善会早停。 / Early stop after {c['patience']} unimproved validation rounds.",
                  f"时间预算 {c['budget_seconds']} 秒，在轮次边界检查。 / Budget in seconds, checked between epochs.",
                  '仅用训练集拟合标准化。 / Standardize from training data only.' if c['scale']=='standard'
                  else '不做标准化。 / No standardization.',
                  '最终测试留到模型选定后。 / Reserve the test set until model selection.',
                  '', '配置 / Config SHA-256   '+report['config_sha256']])
    notice = trace_notice(report)
    if notice:
        lines[0:0] = [notice, '']
    if plan['issues']:
        lines[0:0] = [WINDOW_HINTS[code] for code in plan['issues']]+['']
    return '\n'.join(lines)+'\n'


def export_text(folder, text, prefix="MotriLoom-check"):
    check(not str(folder).startswith(('\\\\','//')) and not folder.is_symlink() and
          not folder.is_junction() and folder.is_dir(),
          '请选择本地目录。','Select a local directory.')
    path=local_file(folder,new_id(prefix)+'.txt')
    with path.open('x',encoding='utf-8-sig',newline='\n') as out:
        out.write(text)
    return path
