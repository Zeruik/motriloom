"""Read a completed run locally. No training extension, weight load or new evaluation."""
import math
from .common import Problem, check, hash_file, identity, local_file, read_json


def require(value):
    if not value:
        raise ValueError('Inconsistent saved report')


def score(value, upper=1):
    require(type(value) in (int, float) and math.isfinite(value) and 0 <= value <= upper)
    return value


def count(value):
    require(type(value) is int and 0 <= value <= 8_000_000)
    return value


def classification(metrics, labels, total):
    mat = metrics['confusion']
    require(len(mat) == len(labels) and all(len(row) == len(labels) for row in mat))
    require(sum(count(n) for row in mat for n in row) == total)
    require(set(metrics['classes']) == set(labels))
    f1s = []
    details = ['分类明细 / Class details', '样本数 N · 精确率 P · 召回率 R · F1']
    for i, label in enumerate(labels):
        row = mat[i]
        support = sum(row)
        precision = row[i] / max(1, sum(r[i] for r in mat))
        recall = row[i] / max(1, support)
        f1 = 2 * precision * recall / max(1e-12, precision + recall)
        f1s.append(f1)
        saved = metrics['classes'][label]
        require(count(saved['support']) == support)
        for key, expected in [('precision', precision), ('recall', recall), ('f1', f1)]:
            require(math.isclose(score(saved[key]), expected, abs_tol=1e-9))
        p_text = f'{precision:.1%}' if any(r[i] for r in mat) else '—'
        r_text = f'{recall:.1%}' if support else '—'
        f_text = f'{f1:.3f}' if support or p_text != '—' else '—'
        details.append(f'{i+1}. {label}   N {support}   P {p_text}   R {r_text}   F1 {f_text}')
    accuracy = sum(row[i] for i, row in enumerate(mat)) / total
    macro = sum(f1s) / len(labels)
    require(math.isclose(score(metrics['accuracy']), accuracy, abs_tol=1e-9))
    require(math.isclose(score(metrics['macro_f1']), macro, abs_tol=1e-9))
    details.extend(['', '混淆矩阵 / Confusion matrix',
                    '行是真实类别，列是预测类别，顺序同上。 / Actual rows, predicted columns in the order above.'])
    details.extend(f'{i+1}    ' + '  '.join(map(str,row)) for i,row in enumerate(mat))
    return f'准确率 Accuracy {accuracy:.1%}   ·   Macro F1 {macro:.3f}', details


def class_review(data, card):
    """Compare validated counts, without inferring causes or selecting new parameters."""
    from .checklist import display
    labels = data['labels']
    matrix = card['test']['confusion']
    baseline = card['baseline']['confusion']
    support = [sum(row) for row in matrix]
    predicted = [sum(column) for column in zip(*matrix)]
    total = sum(support)
    hits = sum(row[i] for i,row in enumerate(matrix))
    base_hits = sum(row[i] for i,row in enumerate(baseline))
    delta = hits-base_hits
    lines = ['逐类对照 / Correct windows by class',
             f'判对 Correct · 模型 Model {hits}/{total} · 基线 Baseline {base_hits}/{total} · 差 Net {delta:+d}']
    occupied = [i for i,n in enumerate(predicted) if n]
    if len(occupied)==1:
        label = display(labels[occupied[0]])
        lines.append(f'模型把所有窗口都判为 {label}。 / All predictions were {label}.')
    dist = data.get('distribution')
    if dist is None:
        lines.append('没有训练和验证类别计数，无法核对覆盖情况。 / Training and validation coverage unknown.')
    else:
        require(type(dist) is dict)
        for part in ('train','validation','test'):
            freq = dist[part]
            require(type(freq) is dict and set(freq)<=set(labels))
            require(sum(count(n) for n in freq.values())==count(data['counts'][part]))
        require([dist['test'].get(label,0) for label in labels]==support)
        train = [dist['train'].get(label,0) for label in labels]
        require(min(train)>0)
        majority = train.index(max(train))
        require(all(row[majority]==n for row,n in zip(baseline,support)))
        lines.append('训练集多数类 / Training majority · '+display(labels[majority]))
    for i,label in enumerate(labels):
        n = support[i]
        row = matrix[i]
        b = baseline[i][i]
        name = str(i+1)+'. '+display(label)
        if dist is not None:
            lines.append(f"{name} · 训练/验证/测试 Train/Val/Test {train[i]}/{dist['validation'].get(label,0)}/{n}")
        else:
            lines.append(name)
        if not n:
            lines.append('  测试无此类，召回率未知。 / No actual examples. Recall unknown.')
        else:
            lines.append(f'  判对 Model {row[i]}/{n} · Baseline {b}/{n} · 差 Net {row[i]-b:+d} · 漏判 Missed {n-row[i]}')
            if row[i]<n:
                worst = max(v for j,v in enumerate(row) if j!=i)
                tied = [j for j,v in enumerate(row) if j!=i and v==worst]
                # Use matrix indices to avoid repeating large or sensitive label strings.
                refs = ', '.join(str(j+1) for j in tied)
                lines.append(f'  最常误判为第 {refs} 类，每类 {worst} 窗。 / Top errors to class numbers {refs}, {worst} each.')
        if not predicted[i]:
            lines.append('  没有预测为此类，精确率未知。 / No predictions. Precision unknown.')
    lines.extend(['— 表示分母为零。沿用历史计分规则，未定义的 F1 在宏平均中按零计。 / Undefined F1 counts as zero in saved macro F1.',
                  '这是错误分布，不能确定原因。先核对标签和时间对齐，再用训练和验证记录检查类别覆盖。 / Counts cannot establish a cause. Check labels, timing and coverage.',
                  '第 3 步修改后核对并预览，可另存草稿。原测试集已用，请在新项目中预留独立组。 / Preview edits in step 3 as a draft. Use fresh groups for evaluation.', ''])
    return lines


def forecast(metrics):
    mae, rmse = (score(metrics[key], math.inf) for key in ('mae','rmse'))
    require(rmse >= mae or math.isclose(rmse,mae,rel_tol=1e-5))
    return f'MAE {mae:.5g}   ·   RMSE {rmse:.5g}'


MAX_WEIGHT_BYTES = 50_000_000


def weight_status(run):
    """Compare only current file bytes and the local export digest. Never load weights."""
    unavailable = '无法核对权重摘要，请检查导出文件。 / Weight hash unavailable. Check the export files.'
    try:
        weights = local_file(run, 'weights.safetensors')
        if not weights.exists():
            return '未找到导出权重，仅可查看历史结果。 / Weights missing. Historical results only.'
        if not weights.is_file() or not 0 < weights.stat().st_size < MAX_WEIGHT_BYTES:
            return unavailable
        probe = read_json(local_file(run, 'probe.json'))
        expected = probe['sha256']
        if type(expected) is not str or len(expected) != 64 or any(c not in '0123456789abcdef' for c in expected):
            return unavailable
        if hash_file(weights) != expected:
            return '权重与导出摘要不符。请停用此副本，核对原件。 / Weight hash mismatch. Check the original before use.'
        return '权重与本地导出摘要一致。 / Weight hash matches the local export record.'
    except (KeyError, TypeError, ValueError, OSError, OverflowError, RecursionError):
        return unavailable


def compare_scores(card, classification_task):
    """Describe two saved metrics, without inferring significance or generalization."""
    keys = ('accuracy', 'macro_f1') if classification_task else ('mae', 'rmse')
    names = ('Accuracy', 'Macro F1') if classification_task else ('MAE', 'RMSE')
    signs, changes = [], []
    for key, name in zip(keys, names):
        model, base = card['test'][key], card['baseline'][key]
        delta = model - base
        if math.isclose(model, base, rel_tol=1e-7, abs_tol=1e-9):
            signs.append(0)
            changes.append(name+' ≈ 0')
        else:
            signs.append(1 if (delta > 0) == classification_task else -1)
            changes.append(name+(f' {delta*100:+.4g} pp' if classification_task else f' {delta:+.4g}'))
    if min(signs) < 0 < max(signs):
        verdict = '两项指标各有优劣，不能判定整体更好。 / Mixed results.'
    elif min(signs) < 0:
        verdict = '模型未超过基线，至少一项更差。 / Below baseline on at least one metric.'
    elif max(signs) == 0:
        verdict = '两项指标近似持平。 / Near tie on both metrics.'
    else:
        verdict = '仅本次留出集有改善，不能证明泛化。 / Improvement on this holdout only.'
    return verdict, '模型减基线 / Model minus baseline · '+' · '.join(changes)


def reading_guide(config, data, card):
    classification_task = bool(data['labels'])
    verdict, difference = compare_scores(card, classification_task)
    advice = [difference]
    if classification_task:
        advice.append('百分点 pp，越高越好。逐类看漏判和召回率。 / Higher is better. Check recall for each class.')
        if any(not sum(row) for row in card['test']['confusion']):
            advice.append('测试集缺少部分类别，不能判断这些类别。 / Some classes have no test examples.')
    else:
        advice.append('误差越低越好。先核对目标单位、预测间隔和特征完成时间。 / Lower is better. Check target units, horizon and readiness.')
    groups = data.get('independent_groups')
    if groups is not None:
        require(count(groups) >= 3)
        advice.append(f'划分前独立组数 Groups before windowing {groups} · 窗口数不是独立样本数。 / Windows can overlap.')
        if groups == 3:
            advice.append('仅三组，每集只有一组。请补充独立组再做新评估。 / One group per split. Collect more independent groups.')
    else:
        advice.append('旧记录缺少独立组数。 / Independent group count unavailable.')
    if not (config.get('primary') or {}).get('person'):
        advice.append('缺少对象列，不能确认跨对象效果。 / No subject column. Cross-subject performance is unknown.')
    if data['unknown'] or data['late']:
        advice.append('有未知或迟到记录。检查两个时钟是否同步及缺失段。 / Check clock alignment and gaps.')
    advice.extend(['只在训练和验证集上调整。已有测试结果不能用于选参数。 / Tune on training and validation only.',
                   '改动后须另留未用过的独立测试组。 / Reserve fresh test groups after changes.',
                   '回读一致只检查固定输入，不能说明预测准确。 / Matching probes do not establish accuracy.', ''])
    return verdict, advice


def match_review(run,c,data):
    path=local_file(run,'reviewed.json')
    if not path.exists():
        return None
    receipt=read_json(path)
    expected=dict(schema='motriloom.reviewed/1',config=identity(c),dataset=c['dataset'],
                  inputs=identity(data['columns_input']),split=identity(data['split']),
                  groups=data['independent_groups'],counts=data['counts'],rule='split-v1')
    if receipt.get('schema')=='motriloom.reviewed/2':
        check(data.get('replay') and receipt.get('replay')==identity(data['replay']),
              '处理结果与确认时不同，请核对来源、缺失值和配对后重新预览。',
              'Preprocessing changed. Check sources, missing inputs and matches before reviewing again.')
        expected.update(schema='motriloom.reviewed/2',replay=identity(data['replay']))
    check(receipt==expected,'实际输入或分组与计划不符，请保留记录，检查原项目。',
          'Inputs or split differ from the saved plan. Check the original project.')
    return identity(receipt)


def execution_text(project,run):
    from .checklist import display,baseline_text
    from .core_local import current_config
    c=current_config(project)
    require(run==project.run())
    project.verify()
    if not local_file(run,'reviewed.json').exists():
        if local_file(run,'state.json').exists():
            require('reviewed' not in read_json(local_file(run,'state.json')))
        return '无独立计划快照，无法核对执行。 / No saved plan snapshot. Execution unverified.'
    receipt=read_json(local_file(run,'reviewed.json'))
    require(receipt['config']==identity(c) and receipt['dataset']==project.dataset_id)
    lines=['已确认计划 / Confirmed plan · '+run.name,
           f"{c['task']} · {display(c['target'])} · {c['model']} · {c['group']} · seed {c['seed']}",
           f"上限 Limits {c['epochs']} epochs · {c['budget_seconds']} s · 轮间检查 / between epochs",
           baseline_text(c['task']), '配置 SHA-256 '+identity(c), '数据 SHA-256 '+project.dataset_id]
    if not local_file(run,'state.json').exists():
        return '\n'.join(lines+['尚无已保存轮次。 / No committed epoch yet.'])
    data=read_json(local_file(run,'data-card.json'))
    state=read_json(local_file(run,'state.json'))
    model=read_json(local_file(run,'model.json'))
    require(state['config']==identity(c) and state['reviewed']==match_review(run,c,data))
    require(state['data_hash']==identity(data) and state['model_hash']==identity(model))
    if receipt['schema']=='motriloom.reviewed/2':
        lines.append('运行与确认的处理快照一致 / Matched window snapshot SHA-256 '+receipt['replay'])
    require(model['model']==c['model'] and model['task']==c['task'] and state['device']=='cpu')
    history=state['history']
    n=len(history)
    require(1<=n<=c['epochs'] and 1<=state['best_epoch']<=n)
    elapsed=0
    for i,h in enumerate(history,1):
        require(h['epoch']==i and elapsed<=score(h['elapsed'],math.inf))
        elapsed=h['elapsed']
    counts=data['counts']
    reason='未完成，保留检查点 / Incomplete checkpoint'
    if state['finished']:
        if n==c['epochs']:
            reason='达到轮数 / Epoch limit'
        elif n-state['best_epoch']>=c['patience']:
            reason='验证早停 / Early stopping'
        elif elapsed>=c['budget_seconds']:
            reason='达到时间预算 / Time budget'
        else:
            raise ValueError('Unexplained completion')
    lines.append('输入 Inputs · '+', '.join(display(col['field'])+' ['+display(col['unit'])+']'
                                        for col in data['columns_input']))
    lines.extend(['实际记录 / Recorded execution · CPU · '+reason,
                  f"已保存 Committed {n}/{c['epochs']} · {elapsed:.4g} s · 最佳轮 Best {state['best_epoch']}",
                  '计时不含准备和已暂停等待。 / Excludes preparation and paused waits.',
                  f"计划一致 Matched split-v1 · {receipt['groups']} groups · Train/Val/Test {counts['train']}/{counts['validation']}/{counts['test']}",
                  '输入列 SHA-256 '+receipt['inputs'],'分组 SHA-256 '+receipt['split'],
                  '仅核对本地记录一致性。 / Local consistency only.'])
    return '\n'.join(lines)


def group_review(data,card):
    lines=['独立组的有效窗口数 / Usable windows by independent group',
           '同组窗口可重叠。仅用验证集选参，不能反复用留出集选参。 / Windows may overlap. Tune on validation only.']
    labels=data['labels']
    if labels:
        lines.append('无预测时精确率未知，无真值时召回率未知。两者都无时 F1 未定义，宏平均仍计零。 / No predictions: P unknown. No actuals: R unknown. Neither: F1 undefined, counted as zero in macro F1.')
    if 'coverage' not in card:
        return lines+['旧记录未保存逐组计数，覆盖未知。 / Group counts unknown in this report.']
    info=card['coverage']
    n=count(data['independent_groups'])
    require(n>=3 and type(info) is dict and type(info['version']) is int and info['version']==1)
    rows=info['rows']
    check(info['digest']==identity([identity(data),info['version'],rows]),
          '组计数或数据卡已变化。请核对同一次运行的原始报告和数据卡。',
          'Group counts or data card changed. Check both original cards from the same run.')
    if n>256:
        require(rows is None)
        return lines+['超过 256 组，未保存逐组计数。 / Group counts omitted above 256 groups.']
    require(type(rows) is list and len(rows)==n)
    if labels:
        lines.append('各列对应下方分类明细的编号。 / Class numbers follow Class details.   '+'  '.join('C'+str(i+1) for i in range(len(labels))))
    k=max(1,round(.2*n))
    for part,title,start,end in [('train','训练',0,n-2*k),('validation','验证',n-2*k,n-k),('test','留出',n-k,n)]:
        totals=[0]*(len(labels) or 1)
        lines.append(f'{title} {part} · {end-start} 组 / groups')
        for j in range(start,end):
            row=rows[j]
            require(type(row) is list and len(row)==len(totals))
            for i,value in enumerate(row):
                totals[i]+=count(value)
            lines.append(f'G{j+1:03}   N {sum(row)}'+('   |   '+'  '.join(map(str,row)) if labels else ''))
        require(sum(totals)==count(data['counts'][part]))
        if labels:
            require(totals==[data['distribution'][part].get(label,0) for label in labels])
    return lines


def saved_report(project, run):
    """Return summary and details for the selected run, or None before first export."""
    def load(name):
        return read_json(local_file(run, name+'.json'))
    try:
        require(run == project.run())
        if not local_file(run, 'model-card.json').exists():
            return None
        config, state = load('config'), load('state')
        require(state['finished'] is True and state['config'] == identity(config))
        require(config['dataset'] == project.dataset_id)
        meta = read_json(project.file, 2_000_000)
        require(meta['latest'] == run.name and meta['holdouts'].get(project.dataset_id) == run.name)
        require(identity(meta['config']) == state['config'])
        data, card = load('data-card'), load('model-card')
        origin = card['origin']
        require(origin == data['origin'] and origin in ('synthetic','declared-synthetic','unclassified'))
        require((origin == 'synthetic') == project.synthetic)
        total = count(data['counts']['test'])
        require(total > 0)
        labels = data['labels']
        require(type(labels) is list and len(labels) <= 128)
        require(all(type(v) is str and v.isprintable() and 0 < len(v) <= 8192 for v in labels))
        require(len(set(labels)) == len(labels))
        if labels:
            require(config['task'] == 'classification' and len(labels) >= 2)
            model, details = classification(card['test'], labels, total)
            base, _ = classification(card['baseline'], labels, total)
            require([sum(row) for row in card['test']['confusion']] ==
                    [sum(row) for row in card['baseline']['confusion']])
            note = '基线始终预测训练集最多的类别。 / Baseline predicts the most frequent training class.'
        else:
            require(config['task'] == 'forecast')
            model, base = forecast(card['test']), forecast(card['baseline'])
            note = '基线使用训练集均值，误差越低越好。 / Baseline uses the training mean. Lower errors are better.'
            details = ['MAE · 平均绝对误差 / Mean absolute error',
                       'RMSE · 均方根误差，对大误差更敏感。 / Root mean square error gives larger errors more weight.']
        synthetic = origin != 'unclassified'
        source = '合成示例 / Synthetic' if synthetic else '来源未核实 / Unverified source'
        verdict, guidance = reading_guide(config, data, card)
        if 'reviewed' in state or 'execution' in card or local_file(run,'reviewed.json').exists():
            require(card['execution']==identity(state) and 'reviewed' in state)
            record=execution_text(project,run)
        else:
            record='旧报告未保存独立计划，无法核对实际执行。 / No saved plan snapshot. Execution unverified.'
        comparison = class_review(data,card) if labels else []
        details = comparison + group_review(data,card) + guidance + [record] + details
        summary = [weight_status(run), verdict, f'{source}   ·   留出测试 / Held-out test   ·   {total} 个窗口 / windows',
                   '本次只读历史结果，未运行推理。 / Saved results. No new inference.',
                   '模型 Model   '+model, '基线 Baseline   '+base, note,
                   '仅限离线观察，不能据此推断实机表现。 / Offline only. No field performance claims.']
        if local_file(run,'verification.json').exists():
            try:
                error = score(load('verification')['max_abs_error'], math.inf)
                summary.append(f'历史回读最大差 / Saved reload difference   {error:.6g}')
                summary.append('历史误差只比较固定输入，未绑定当前权重。 / Historical probe error is not bound to the current weights.')
            except (KeyError, TypeError, ValueError, OSError, OverflowError, RecursionError):
                summary.append('回读记录不可用 / Reload record unavailable')
        else:
            summary.append('未找到独立回读记录 / No saved reload check')
        details.extend(['','摘要只核对权重与本地 probe.json，不能证明来源或评估结果。 / A local hash cannot authenticate the source or metrics.',
                        f"可见时间未知 Unknown {count(data['unknown'])}   ·   迟到 Late {count(data['late'])}",
                        '报告来自本地记录，本次没有重新评估。 / Saved results only. No new evaluation.'])
        if card.get('fixture') is True:
            summary.insert(0,'构造示例，未训练 / Constructed fixture, no training')
        return '\n'.join(summary), '\n'.join(details)
    except (KeyError, TypeError, ValueError, OSError, OverflowError, RecursionError, IndexError) as exc:
        raise Problem('报告缺失、损坏或与项目不符。请核对原项目的 runs 文件夹。',
                      'Report incomplete or inconsistent. Check the original runs folder.') from exc
