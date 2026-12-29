"""Strict, read-only consumer of MotriLoom synthetic pairing proposals v1."""
from collections import Counter
import hashlib
import re

from .common import Problem, check, encoded, identity, loads, local_file

SCHEMA = 'motriloom.exchange/1'
UNITS = {'climate': ('temperature', 'm°C', 'humidity', '0.001%'),
         'sorting': ('mass', 'mg', 'width', 'µm')}
PARTS = ('train', 'validation', 'holdout')
LIMIT = 1_048_576


def exact(obj, keys):
    check(type(obj) is dict and set(obj) == set(keys.split()),
          '字段缺失或多余，请按交换规范 v1 重新导出。', 'Unexpected or missing v1 fields.')


def natural(n):
    check(type(n) is int and 0 <= n <= 2**53-1,
          '时刻、序号和策略须为非负安全整数。', 'Expected a non-negative safe integer.')
    return n


def group(row):
    names = (row['group'], row['session'], row['segment'])
    check(all(isinstance(s, str) and re.fullmatch('[A-Z][A-Z0-9]{0,15}', s) for s in names),
          '分组、会话和段须使用大写匿名代号。', 'Use uppercase group/session/segment codes.')
    return names


def index(rows, kind):
    check(type(rows) is list and 1 <= len(rows) <= 4096,
          '数据源为空或过大。', 'Expected 1–4096 records per source.')
    result = {}
    for row in rows:
        if kind == 'log':
            exact(row, 'group session segment n source visible known')
            check(row['source'] in ('main','aux'), '交付来源不明。', 'Unknown delivery source.')
            for k in ('visible','known'):
                if row[k] is not None:
                    natural(row[k])
        else:
            exact(row, 'group session segment n lo hi received ready value')
            check(natural(row['lo']) <= natural(row['hi']) <= natural(row['received']) <= natural(row['ready']),
                  '采集区间、接收或完成顺序错误。', 'Check capture bounds, receipt and readiness.')
            check(type(row['value']) is int and abs(row['value']) <= 2**53-1,
                  '测量值须为安全整数。', 'Expected a safe integer measurement.')
        key = (*group(row),row.get('source', kind),natural(row['n']))
        check(key not in result, '同段来源序号重复。', 'Duplicate source counter within segment.')
        result[key] = row
    return result


def assess(doc, profile):
    exact(doc, 'schema synthetic profile units clock time_unit policy main aux log decisions digests')
    check(doc['schema'] == SCHEMA and doc['synthetic'] is True,
          '仅接收明确标注的 v1 合成包。', 'Only v1 synthetic packages are supported.')
    check(profile in UNITS and doc['profile'] == profile and doc['units'] == list(UNITS[profile]),
          '输入类型或单位不符，请核对来源，不能自动换算。', 'Check profile and exact units.')
    check(doc['clock'] == 'segment-relative' and doc['time_unit'] == 'ns',
          '仅接受同段共同时间基准和纳秒。', 'Shared segment clock in ns required.')
    exact(doc['digests'], 'main aux log decisions')
    for name, pin in doc['digests'].items():
        check(identity(doc[name]) == pin, '来源摘要不符，请保留原件并重新核对。', 'Source digest mismatch: '+name)
    policy = doc['policy']
    exact(policy, 'max_age_ns max_skew_ns min_lead_ns')
    age, skew, lead = (natural(policy[k]) for k in ('max_age_ns','max_skew_ns','min_lead_ns'))
    samples = {**index(doc['main'],'main'), **index(doc['aux'],'aux')}
    log = index(doc['log'],'log')
    check(samples.keys() == log.keys(), '交付日志缺件或来源错配。', 'Delivery keys must exactly match the samples.')
    for key, row in samples.items():
        event = log[key]
        check(event['visible'] is None or event['visible'] >= row['ready'],
              '交付早于完成，请检查时钟。', 'Delivery precedes readiness.')
        check(not (event['visible'] is not None and event['known'] is not None
                   and event['known'] < event['visible']),
              '确认早于交付。', 'Evidence precedes delivery.')
    decisions = doc['decisions']
    check(type(decisions) is list and 1 <= len(decisions) <= 4096,
          '决策列表为空或过大。', 'Expected 1–4096 decisions.')
    assignments, seen, referenced = {}, set(), set()
    counts = {part: Counter() for part in PARTS}
    details, rows = [], []
    for i, decision in enumerate(decisions,1):
        exact(decision, 'group session segment split tick main aux')
        seq = group(decision)
        part = decision['split']
        check(part in PARTS and assignments.setdefault(seq[0],part) == part,
              '分组跨集合或划分未知。同一组的所有会话必须留在同一集合。', 'Unknown split or group leakage.')
        t = natural(decision['tick'])
        check((seq,t) not in seen, '同段决策时刻重复。', 'Duplicate decision tick.')
        seen.add((seq,t))
        keys = [(*seq,s,natural(decision[s])) for s in ('main','aux')]
        check(all(k in samples for k in keys), '找不到同组同段的候选记录。', 'Unmatched sample in this sequence.')
        referenced.update(keys)
        a,b = (samples[k] for k in keys)
        gap = max(a['hi']-b['lo'], b['hi']-a['lo'])
        evidence = [log[k][f] for k in keys for f in ('visible','known')]
        tally = counts[part]
        tally['total'] += 1
        if max(a['hi'],b['hi']) > t:
            reason = 'future'
        elif t-min(a['lo'],b['lo']) > age:
            reason = 'old'
        elif None in evidence:
            reason = 'unknown'
        elif max(evidence) > t:
            reason = 'late'
        elif t-max(evidence) < lead:
            reason = 'lead'
        elif gap > skew:
            reason = 'skew'
        else:
            reason = 'matched'
        tally[reason] += 1
        if part == 'holdout':
            continue
        # Non-matches keep a decision and a reason, never measurements or a joint gate.
        matched = reason == 'matched'
        rows.append(dict(group=seq[0],session=seq[1],segment=seq[2],split=part,
                         decision_ns=t,main_n=a['n'],aux_n=b['n'],outcome=reason,
                         joint_visible_ns=max(evidence) if matched else None,
                         measurements=[a['value'],b['value']] if matched else None))
        if i <= 30:
            details.append(f'#{i} {part} @ {t} ns · {reason} · Δ ≤ {gap} ns')
    check(referenced == samples.keys(), '存在无决策引用的记录。', 'Unreferenced samples.')
    return counts, details, rows


def _verified(path, profile, pin):
    check(path.suffix == '.mlpair' and
          re.fullmatch('[0-9a-f]{64}', pin) is not None,
          '请选择 .mlpair 并提供独立来源的 64 位小写 SHA-256。', 'Choose .mlpair and an independent lowercase SHA-256.')
    path = local_file(path.parent,path.name)
    check(path.is_file(), '缺少交换包。', 'Missing exchange package.')
    with path.open('rb') as stream:
        raw = stream.read(LIMIT+1)
    check(len(raw) <= LIMIT and hashlib.sha256(raw).hexdigest() == pin,
          '原件摘要不符或超过 1 MiB，请向来源核对。', 'Wrong package digest or larger than 1 MiB.')
    try:
        doc = loads(raw.decode('utf-8'))
        return doc, assess(doc,profile)
    except Problem:
        raise
    except (ValueError,RecursionError,TypeError,OverflowError):
        raise Problem('交换包格式异常，请核对 UTF-8 JSON 与字段。','Invalid UTF-8 JSON or field type.') from None


def conversion(path, profile, pin):
    if profile == 'kinet':
        from .kinet_exchange import audit
        return encoded(audit(path,pin))
    doc,(counts,_,rows) = _verified(path,profile,pin)
    return encoded(dict(schema='motriloom.decision-review/1',synthetic=True,
                        scope='review-only',source_schema=SCHEMA,source_sha256=pin,
                        sections=doc['digests'],profile=profile,units=doc['units'],
                        clock=doc['clock'],time_unit=doc['time_unit'],policy=doc['policy'],
                        mapping=dict(decision_ns='tick',measurements=['main.value','aux.value'],
                                     joint_visible_ns='max(main.visible,main.known,aux.visible,aux.known)',
                                     excluded='null',holdout='count-only'),
                        holdout_total=counts['holdout']['total'],rows_sha256=identity(rows),rows=rows))


def review_file(path,profile,pin,target,*,create=False):
    check(target.suffix == '.mlreview','请选择 .mlreview 清单。','Choose a .mlreview file.')
    target = local_file(target.parent,target.name)
    data = conversion(path,profile,pin)
    if create:
        try:
            with target.open('xb') as out:
                out.write(data)
        except FileExistsError:
            raise Problem('已有同名文件，请换一个名称。','Choose an unused filename.') from None
    check(target.is_file(),'找不到核验清单。','Review file missing.')
    with target.open('rb') as stream:
        check(stream.read(len(data)+1) == data,
              '清单与原件复算不符，请核对包、摘要和版本。','Recomputed review differs. Check source and version.')
    return '复算一致 / Verified · SHA256 '+hashlib.sha256(data).hexdigest()


def report(path, profile, pin):
    if profile == 'kinet':
        from .kinet_exchange import audit, render
        return render(audit(path,pin))
    doc,(counts,details,_) = _verified(path,profile,pin)
    lines = ['融训 v1 · 合成候选对核验 / Synthetic proposals · '+profile,
             '只核验指定配对，不搜索替代帧，不训练。留出仅列总数。摘要不证明发送者身份。',
             'Read only. No fallback matching or training. Holdout totals only. Digests do not prove authorship.',
             ' / '.join(UNITS[profile]), 'SHA256 '+pin,
             ' · '.join(f'{k}={v}' for k,v in sorted(doc['policy'].items())),
             'future 采集未结束 · old 超龄 · unknown 未知 · late 迟到 · lead 提前量不足 · skew 采集差过大']
    for part,c in counts.items():
        if part == 'holdout':
            lines.append(f'holdout · total={c["total"]}')
        else:
            lines.append(f'{part} · matched={c["matched"]}/{c["total"]} · '+
                         ' '.join(f'{k}={c[k]}' for k in ('future','old','unknown','late','lead','skew')))
    return '\n'.join(lines+['前 30 个决策中非留出部分 / Non-holdout among first 30',*details])
