"""Offline, detached Kinet research-exchange/1 reader. Never reads a raw archive."""
from collections import Counter
from hashlib import sha256
import math
import re

from .common import Problem, check, encoded, loads, local_file

# Exact canonical contract in the independently pinned 0.10.0 cart manifest.
CONTRACT = 'e619c08c24a22aa60b3f873dd7022fd2f7b0073532e44da06982de9770fe0117'
IDS = 'subject session experiment run_id seq predictor reference'.split()
HASHES = 'catalog_sha256 checkpoint_sha256 record_sha256'.split()
LIMIT = 1048576
# From docs/SDK.md at v0.10.0. Never derive an expected pin from the chosen file.
LESSON_PINS = {
    'cart': '926bcade295760a824d544e4678322d1f80c662caa8ed3bbebcb8e78d7553884',
    'expired': '28ffbc39a5e09635431b78f217c83730f44839f05e0b7d945875bdc8326508e0',
}


def digest(data):
    return sha256(data).hexdigest()


def canonical(obj):
    return encoded(obj)[:-1]


def read(path):
    path = local_file(path.parent, path.name)
    check(path.is_file() and path.stat().st_size <= LIMIT,
          '需要同目录的 manifest.json 和 decisions.csv，各不超过 1 MiB。', 'Check both files and sizes.')
    with path.open('rb') as stream:
        data = stream.read(LIMIT+1)
    check(len(data) <= LIMIT, '文件过大。', 'File too large.')
    return data


def require(valid):
    if not valid:
        raise ValueError()


def token(text):
    require(re.fullmatch('[A-Za-z][A-Za-z0-9_-]{0,63}', text))
    return text


def integer(n):
    require(type(n) is int and 0 <= n < 2**53)
    return n


def tick(cell):
    require(re.fullmatch('0|[1-9][0-9]{0,15}', cell))
    return integer(int(cell))


def features(row, policy, now):
    require(row['frame'] == 'world_xy')
    ready, left, right = [], [], []
    for prefix in ('imu_', 'vision_'):
        token(row[prefix+'device'])
        token(row[prefix+'clock'])
        require(tick(row[prefix+'n']) < 2**32)
        tick(row[prefix+'source_ns'])  # device-local, never used for alignment
        lo, hi, rx, delivery, proof = [
            tick(row[prefix+k+'_ns']) for k in
            ('capture_lo', 'capture_hi', 'received', 'predictor_visible', 'evidence_known')]
        require(now-policy['max_age_ns'] <= lo <= hi <= rx <= min(delivery, proof))
        ready.extend((delivery, proof))
        left.append(lo)
        right.append(hi)
    require(max(ready) == tick(row['visible_ns']) <= now-policy['min_lead_ns'])
    require(tick(row['skew_lo_ns']) == max(0, max(left)-min(right)))
    worst = max(right[0]-left[1], right[1]-left[0])
    require(tick(row['skew_hi_ns']) == worst <= policy['max_skew_ns'])
    values = []
    for key in ('ax[m/s^2]', 'ay[m/s^2]', 'cx[m]', 'cy[m]'):
        cell = row[key]
        require(re.fullmatch(r'-?(0|[1-9][0-9]*)(\.[0-9]+)?(e[+-]?[0-9]+)?', cell))
        require(math.isfinite(float(cell)))
        values.append(float(cell))
    return values, max(ready)


def partitions(windows):
    # Preview only. Freeze the full plan by its digest. Never use values or outcomes.
    subjects = sorted({token(w['subject']) for w in windows}, key=lambda s: digest(s.encode()))
    result = dict.fromkeys(subjects, 'review' if len(subjects) < 3 else 'train')
    if len(subjects) >= 3:
        result[subjects[-2]] = 'validation'
        result[subjects[-1]] = 'holdout'
    return result


def convert(raw, table, pin):
    m = loads(raw)
    require(raw == canonical(m) and set(m) == set(
        'schema contract plan plan_sha256 policy_sha256 table_sha256 diagnostics'.split()))
    contract, plan = m['contract'], m['plan']
    check(m['schema'] == 'kinet.research-exchange/1' and digest(canonical(contract)) == CONTRACT,
          '版本、字段或单位不符，仅支持 Kinet 0.10 world_xy。', 'Unsupported version, fields or units.')
    check(digest(table) == m['table_sha256'], '决策表摘要不符，请重新取同一对文件。', 'Table digest mismatch.')
    require(set(plan) == {'schema','windows','policy'} and plan['schema'] == 'kinet.research-plan/1')
    require(digest(canonical(plan)) == m['plan_sha256'])
    policy = plan['policy']
    require(set(policy) == {'schema','min_lead_ns','max_age_ns','max_skew_ns'})
    require(policy['schema'] == 'kinet.pair-policy/1' and digest(canonical(policy)) == m['policy_sha256'])
    for key in ('min_lead_ns','max_age_ns','max_skew_ns'):
        integer(policy[key])
    windows, diag = plan['windows'], m['diagnostics']
    require(type(windows) is list and type(diag) is list and 1 <= len(windows) <= 512)
    fields = contract['fields']
    lines = table.decode('ascii').split('\n')
    require(lines.pop() == '' and lines.pop(0) == ','.join(fields))
    require(len(lines) == len(windows) == len(diag))
    parts = partitions(windows)
    runs, scopes, last, records = {}, {}, {}, {}
    rows, held = [], 0
    for index, (w, line, d) in enumerate(zip(windows, lines, diag)):
        try:
            require(set(w) == set(IDS+HASHES+['epoch','decision_ns']))
            names = tuple(token(w[k]) for k in IDS)
            group, scope = names[:3], names[3:] + (integer(w['epoch']),)
            now = integer(w['decision_ns'])
            require(runs.setdefault(w['run_id'], group) == group)
            require(scopes.setdefault(group, scope) == scope and now > last.get(group, -1))
            last[group] = now
            require(all(re.fullmatch('[0-9a-f]{64}', w[k]) for k in HASHES))
            require(records.setdefault(w['record_sha256'], group[0]) == group[0])
            cells = line.split(',')
            row = dict(zip(fields, cells, strict=True))
            require(all(row[k] == str(v) for k,v in w.items()) and row['policy_sha256'] == m['policy_sha256'])
            status = row['outcome']
            require(type(d) is dict and set(d) == {'outcome','missing'} and d['outcome'] == status)
            require(status in contract['outcomes'] and type(d['missing']) is dict)
            require(bool(d['missing']) == (status == 'missing_confirmed'))
            require(all(s in ('imu','vision') and v in contract['missing_stream_reasons']
                        for s,v in d['missing'].items()))
            values = visible = None
            if status == 'matched':
                values, visible = features(row, policy, now)
            else:
                require(not any(cells[fields.index('record_sha256')+1:]))
            part = parts[group[0]]
            if part == 'holdout':
                held += 1
            else:
                rows.append(dict(index=index, part=part, decision_ns=now, visible_ns=visible,
                                 outcome=status, missing=d['missing'], features=values))
        except (ValueError, TypeError, KeyError, OverflowError):
            raise Problem(f'决策索引 {index} 的组、时钟、交付证据或数值不符合计划。',
                          f'Check grouping, clocks, evidence and values at index {index}.') from None
    return dict(schema='motriloom.kinet-review/1', scope='review-only', source_sha256=pin,
                table_sha256=m['table_sha256'], plan_sha256=m['plan_sha256'], policy=policy,
                mapping=fields[-4:], frame='world_xy', subjects=len(parts), holdout_total=held,
                split='subject-sha256-order/1', rows=rows)


def audit(path, pin):
    check(path.name == 'manifest.json', '请选择 manifest.json。', 'Select manifest.json.')
    raw = read(path)
    check(digest(raw) == pin, '清单摘要不符，请从独立来源核对 SHA-256。', 'Manifest digest mismatch.')
    try:
        return convert(raw, read(path.with_name('decisions.csv')), pin)
    except Problem:
        raise
    except (ValueError, TypeError, KeyError, IndexError, OverflowError, RecursionError):
        raise Problem('交换文件不完整或格式不符，请重新导出。', 'Invalid exchange. Export again.') from None


def render(doc):
    rows, p = doc['rows'], doc['policy']
    counts = Counter(r['outcome'] for r in rows)
    lines = ['Kinet 0.10 · world_xy · 只读，无标签，不可训练 / Review only, no targets',
             '按 subject 跨会话分组 / Subjects: '+str(doc['subjects']),
             ('少于三组，不拆分 / Too few groups to split' if doc['subjects'] < 3 else
              '本地预览按组摘要升序，末两组分别验证、留出 / Local split: last two validation, holdout'),
             f"非留出配对 / Matched {counts['matched']}/{len(rows)} · holdout={doc['holdout_total']}",
             '仅配对可用，空行不补值。迟到 late，未知 unknown，无回执 no_receipts。',
             'filtered 年龄或提前量不合格，uncertain 误差跨界，outside 超差。诊断仅供离线核对。',
             'ns · 最大年龄 / age {max_age_ns} · 最大偏差 / skew {max_skew_ns} · 最小提前 / lead {min_lead_ns}'.format(**p),
             '索引从 0 开始 / index · split · decision_ns → visible_ns · '+', '.join(doc['mapping'])]
    lines.insert(1, '已核对 / Verified SHA-256 '+doc['source_sha256'])
    lines.append('另存清单 → 下次选同一来源 → 复算清单 / Save review, reopen source, verify review')
    for r in rows:
        desc = str(r['features']) if r['features'] else r['outcome']+' '+', '.join(
            f'{k}={v}' for k,v in r['missing'].items())
        lines.append(f"{r['index']} · {r['part']} · {r['decision_ns']} → {r['visible_ns'] if r['visible_ns'] is not None else '—'} · {desc}")
    return '\n'.join(lines)
