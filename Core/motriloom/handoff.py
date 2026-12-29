"""Read only two pinned synthetic Kinet examples. No SDK imports or archive extraction."""
import csv
import hashlib
import io
import json
import zipfile
from pathlib import Path

from .common import check, encoded, local_file, new_id

REV = 'bad1c3c164d6a89bf661922357091389c1ca4be2'
SDK = 'ea6690be9346eb5d5269a21d25f79516cc719ef0948aa85296f3ed818a852dd0'
PINS = {'observations.csv': '6ef7749259392e2acb5282aaddea10345533c2939a87a492f7f4b7ab09df8b8e',
        'visual.csv': '7b681d37710c4c04b1026d5d57876406d29becffcc89f9fed8c4f6ba567f4e92'}
NOTICE = 'dc840fb2e0b6d4112bdc093e29d3d26d67c1bea3dd7a19e0880130924987d8e9'
FILE = 'review.kinet-preview'
AGES = (240, 80, 79)
FIELDS = ('cx_m + cy_m', 'cx_m', 'cy_m')
# Synthetic predictor receipts from Kinet examples/handoff.py, MIT, TechABJ 2026.
# Keyed by subject/session/segment, stream then counter. See LICENSE and docs/CORE.md.
LOG = {
    'P1/S1/A': ((140, 160, 180, 240, 260, 440, 441), (160, None, 260, 240)),
    'P1/S1/B': ((180,), (None,)),
    'P1/S2/A': ((180,), ()),
    'P2/S1/A': ((180, 190), (190,)),
    'P3/S1/A': ((None,), (160,)),
}


def sha(data):
    return hashlib.sha256(data).hexdigest()


def bounded(path, limit=4096):
    path = local_file(path.parent, path.name)
    check(path.is_file(), f'缺少 {path.name}，请把两份原表放在一起。', f'Missing {path.name}. Keep the pair together.')
    with path.open('rb') as f:
        data = f.read(limit + 1)
    check(len(data) <= limit, '大小不符，请选择原件。', 'Unexpected size. Select the original.')
    return data


def sdk_text(path):
    raw = bounded(path, 52341)
    check(sha(raw) == SDK, '仅支持原版 Kinet 0.8.0 SDK ZIP，摘要不符。', 'Expected the exact 0.8.0 SDK ZIP.')
    lines = ['Kinet 0.8.0 SDK · 合成检查点 / Synthetic checkpoints',
             '只读历史窗口，无分组标签，不训练。仅核对固定包与内部摘要，未独立验证时钟证明。',
             'Read only. No training or clock proof verification. No carry across gaps.',
             'trial-host · world_xy · imu m/s² · vision m · n 为源序号 / source counter']
    with zipfile.ZipFile(io.BytesIO(raw)) as archive:
        pins = {name: digest for digest, name in
                (line.split() for line in archive.read('SHA256SUMS').decode().splitlines())}
        for i in range(1, 5):
            name = f'cut-{i}.json'
            data = archive.read(name)
            cut = json.loads(data)
            w = cut['window']
            t = w['as_of_ns']
            check(sha(data) == pins[name] and cut['schema'] == 'kinet.clock-checkpoint/1'
                  and cut['index'] == i and w['schema'] == 'kinet.rolling-window/1',
                  '检查点不匹配。', 'Checkpoint mismatch.')
            summary = []
            for stream in ('imu', 'vision'):
                rows = [r for r in w['rows'] if r['stream'] == stream
                        and max(r['predictor_visible_ns'], r['evidence_known_ns'], r['capture_ns'][1]) <= t]
                latest = max(rows, key=lambda r: r['capture_ns'][1], default=None)
                summary.append(stream + (' n=' + str(latest['n']) if latest else ' 缺失/gap'))
            lines.append(f'#{i}  {t} ns  ·  ' + '  ·  '.join(summary))
    return '\n'.join(lines + ['SHA256 ' + SDK])


def review(path, age=None, field=None):
    check(path.name in (*PINS, FILE), '请选择原版双表之一或核验记录。', 'Choose a pinned CSV or review file.')
    raw = {name: bounded(path.parent / name) for name in PINS}
    for name, data in raw.items():
        check(sha(data) == PINS[name], f'{name} 摘要不符。请使用固定版本原件，不要另存表格。',
              f'{name} changed. Use the original 0.8.0 raw download.')
    if path.name == FILE:
        record = bounded(path)
        check(sha(bounded(path.parent / 'LICENSE')) == NOTICE, '示例许可不匹配。', 'Example license mismatch.')
        choices = [(a, f) for a in AGES for f in FIELDS if record == manifest(a, f)]
        check(choices, '核验版本、映射或来源不匹配。', 'Review version, mapping or source mismatch.')
        saved_age, saved_field = choices[0]
    else:
        saved_age, saved_field = AGES[0], FIELDS[0]
    age = saved_age if age is None else age
    field = saved_field if field is None else field
    check(type(age) is int and age in AGES and field in FIELDS, '仅可选择列出的时限和坐标。', 'Invalid age or coordinates.')
    tables = []
    for stream, data in enumerate(raw.values()):
        table = []
        for row in csv.DictReader(io.StringIO(data.decode())):
            group = '/'.join(row[k] for k in ('subject', 'session', 'segment'))
            n = int(row['n'])
            visible = LOG[group][stream][n]
            check((row['time_base'], row['time_unit']) == ('trial', 'ms')
                  and row['visible_ms'] == ('' if visible is None else str(visible)),
                  '时钟或交付记录不符。', 'Clock or delivery mismatch.')
            table.append((group, int(row['timestamp_ms']), visible, n, row))
        tables.append(table)
    main, visual = tables
    results = []
    for group, tick, visible, _, _ in main:
        frames = [r for r in visual if r[0] == group and 0 <= tick-r[1] <= age]
        offline = max(frames, key=lambda r: r[1], default=None)
        eligible = visible is not None and visible <= tick
        usable = [r for r in frames if eligible and r[2] is not None and r[2] <= tick]
        best = max(usable, key=lambda r: r[1], default=None)
        results.append((group, tick, eligible, offline, best))
    return raw, age, field, results


def manifest(age, field):
    return encoded(dict(schema='motriloom.kinet-preview/1', revision=REV, sha256=PINS,
                        coordinate=field, max_age_ms=age, delivery='visible_ms + predictor log'), pretty=True)


def snapshot(path, parent, age, field):
    raw, age, field, _ = review(path, age, field)
    license_data = (Path(__file__).resolve().parents[1] / 'LICENSE').read_text(encoding='utf8').encode()
    check(sha(license_data) == NOTICE, '缺少匹配的 MIT 声明。', 'Matching MIT notice required.')
    dest = parent / new_id('Kinet')
    dest.mkdir()
    for name, data in {**raw, 'LICENSE': license_data, FILE: manifest(age, field)}.items():
        with (dest / name).open('xb') as out:
            out.write(data)
    review(dest / FILE)
    return dest / FILE


def render(result):
    _, age, field, rows = result
    lines = ['Kinet 0.8.0 · 合成双表 / Synthetic pair · trial · ms',
             '3 组、5 段，按 subject 隔离，同组同会话同段才配对。无预测时距，禁止据此评估或训练。',
             '3 subjects, 5 sequences. Preview only. target_deg is label only. No split or training.',
             '输入 / Inputs: motor_deg (°), imu_ax/ay (m/s²), ' + field + ' (m)',
             '按采集年龄筛选 / Capture age ≤ ' + str(age) + ' ms',
             '离线只看采集。因果要求两表 visible_ms 与独立交付记录一致且已到，未知排除。',
             'Offline uses capture only. Causal needs both receipts. Arrival and readiness are insufficient.',
             f'主表可用 / Main eligible {sum(r[2] for r in rows)}/{len(rows)}    '
             f'因果配对 / Causal pairs {sum(r[4] is not None for r in rows)}',
             '组/会话/段 @ 决策 → 离线 n [采集/接收/完成/交付] → 因果 n [坐标 m]',
             'Group/session/segment @ tick → offline [capture/received/ready/visible] → causal']
    for group, tick, ok, offline, best in rows:
        desc = '无帧或超龄 / absent or stale'
        if offline:
            times = '/'.join(offline[4][k+'_ms'] or '?' for k in ('timestamp','received','ready','visible'))
            desc = f'n{offline[3]} [{times}]'
        used = '主表未知，跳过 / skip main' if not ok else '无可用帧 / unavailable'
        if best:
            values = ', '.join(best[4][k] for k in field.split(' + '))
            used = f'n{best[3]} [{values}] @ {best[2]} ms 交付 / delivered'
        lines.append(f'{group} @ {tick} → {desc} → {used}')
    lines.append('逐帧交付 / Frame log · n [capture/received/ready/visible] · ? 未知 / unknown')
    for row in csv.DictReader(io.StringIO(result[0]['visual.csv'].decode())):
        key = '/'.join(row[k] for k in ('subject', 'session', 'segment'))
        times = '/'.join(row[k+'_ms'] or '?' for k in ('timestamp','received','ready','visible'))
        lines.append(f"{key} n{row['n']} [{times}]")
    return '\n'.join(lines + ['Kinet ' + REV, *(k+' SHA256 '+v for k,v in PINS.items())])
