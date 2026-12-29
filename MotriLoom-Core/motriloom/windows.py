import struct
import sys
from array import array
from collections import Counter
from hashlib import sha256
from math import nan
from .align import align
from .common import check,identity
from .registry import validate


# Only the large numeric scratch arrays are budgeted. Aligned records, references
# and returned float32 tensors still scale with the number of retained windows.
SCRATCH = 1024**2


def normalize(raw, stats, standard, poll, budget):
    """Reuse each float64 row for its float32 values and float32 presence mask."""
    import numpy as np
    f = raw.shape[-1]
    rows = raw.reshape(-1, f)
    # Reserve a leading row for the running sum across block boundaries.
    n = min(len(rows), (budget - 8*f) // (9*f))
    check(n >= 1, '内存预算不足，请增加预算。', 'Insufficient scratch space for one row.')
    scratch = np.empty((n+1, f), dtype=np.float64)
    missing = np.empty((n, f), dtype=bool)

    def blocks():
        for start in range(0, len(rows), n):
            poll(0)
            block = rows[start:start+n]
            x = scratch[1:len(block)+1]
            mask = missing[:len(block)]
            np.copyto(x, block)
            np.isnan(x, out=mask)
            yield block, x, mask

    if stats is None:
        counts = np.zeros(f, dtype=np.int64)
        total = np.zeros(f)
        for _, x, mask in blocks():
            counts += len(x) - mask.sum(axis=0)
            x[mask] = 0
            scratch[0] = total
            total = scratch[:len(x)+1].sum(axis=0)
        check(counts.all(), '有输入在训练集中全为空。', 'An input is missing throughout training.')
        mean = total/counts
        squares = np.zeros(f)
        for _, x, mask in blocks():
            x -= mean
            x[mask] = 0
            np.square(x, out=x)
            scratch[0] = squares
            squares = scratch[:len(x)+1].sum(axis=0)
        scale = np.sqrt(squares/counts)
        scale[scale < 1e-8] = 1
        if not standard:
            mean.fill(0)
            scale.fill(1)
        stats = mean, scale

    mean, scale = stats
    for block, x, mask in blocks():
        x -= mean
        x /= scale
        x[mask] = 0
        # x is an independent copy. Never read block as float64 after this write.
        out = block.view(np.float32)
        out[:, :f] = x
        np.logical_not(mask, out=mask)
        out[:, f:] = mask
    return raw.view(np.float32), stats


MAX_SCALARS = 8_000_000


def window_indices(seq, width, stride, horizon, audit, poll=None):
    """One sequence, retained sample order. The target must be in the same block."""
    for step, i in enumerate(range(width - 1, len(seq) - horizon, stride)):
        if poll is not None and step % 256 == 0:
            poll(0)
        end = seq[i + horizon]
        if seq[i - width + 1].block != end.block:
            audit['cross_gap'] += 1
        elif end.label is None:
            audit['dropped_targets'] += 1
        else:
            yield i, end


def input_key(points):
    """Local comparison of equal-shaped windows, excluding groups, times and labels.

    Inputs are finite numbers or None. Use a distinct missing marker and treat
    negative zero as zero. Only aggregate replay digests persist.
    """
    values = array('d', (nan if v is None else v or 0.0 for point in points for v in point.inputs))
    if sys.byteorder!='little':
        values.byteswap()
    return sha256(values).digest()


# Advisory only. Bound both the scan and cross-split work before comparing
# any pairs, so that results never depend on which group was visited first.
MIN_TRACE_ROWS = 12
MAX_TRACE_GROUPS = 512
MAX_TRACE_CELLS = 500_000
MAX_PAIR_CELLS = 1_000_000
TRACE_FRACTION = 0.001
CLOCK_EPSILON = 1e-6


def _trace_match(a, b, features):
    """None for incompatible clocks, False for different or exactly equal inputs."""
    if any(abs((x.time-a[0].time)-(y.time-b[0].time)) > CLOCK_EPSILON
           for x, y in zip(a, b)):
        return None
    changed = False
    for k in range(features):
        lo = hi = a[0].inputs[k]
        low = high = b[0].inputs[k]
        delta = 0.
        for x, y in zip(a, b):
            u, v = x.inputs[k], y.inputs[k]
            lo, hi = min(lo, u), max(hi, u)
            low, high = min(low, v), max(high, v)
            delta = max(delta, abs(u-v))
        if delta > TRACE_FRACTION * min(hi-lo, high-low):
            return False
        changed |= delta > 0
    return changed


def review_traces(groups, parts, features):
    """Local descriptive screen of aligned inputs, independent of windows and targets."""
    from itertools import combinations, product
    result = dict(rule='trace-v1', sequences=len(groups), eligible=0, pairs=0, compared=0,
                  matches=0, limited=False, min_rows=MIN_TRACE_ROWS, fraction=TRACE_FRACTION,
                  clock_seconds=CLOCK_EPSILON)
    if len(groups) > MAX_TRACE_GROUPS or sum(map(len, groups.values()))*features > MAX_TRACE_CELLS:
        return dict(result, limited=True, eligible=None)
    buckets = {}
    for key, seq in groups.items():
        if len(seq) < MIN_TRACE_ROWS or seq[0].block != seq[-1].block:
            continue
        if any(None in p.inputs for p in seq):
            continue
        result['eligible'] += 1
        buckets.setdefault(len(seq), {}).setdefault(parts[key], []).append(seq)

    def jobs():
        for rows, splits in buckets.items():
            for left, right in combinations(splits.values(), 2):
                yield rows, left, right

    cost = 0
    for rows, left, right in jobs():
        pairs = len(left)*len(right)
        result['pairs'] += pairs
        cost += rows*features*pairs
    if cost > MAX_PAIR_CELLS:
        return dict(result, limited=True)
    for _, left, right in jobs():
        for a, b in product(left, right):
            match = _trace_match(a, b, features)
            if match is not None:
                result['compared'] += 1
                result['matches'] += int(match)
    return result


class WindowReplay:
    """Bind retained inputs and matching decisions without persisting raw rows."""
    def __init__(self, columns):
        self.streams={part:sha256() for part in ('train','validation','test')}
        self.present={part:[0]*len(columns) for part in self.streams}
        self.slots=dict.fromkeys(self.streams,0)

    def add(self, part, points, end, key):
        stream=self.streams[part]
        stream.update(key)
        stream.update(struct.pack('<q',end.sample))
        stream.update(sha256(str(end.label).encode('utf8')).digest())
        self.slots[part]+=len(points)
        counts=self.present[part]
        for p in points:
            stream.update(struct.pack('<qqd',p.sample,-1 if p.matched is None else p.matched,p.time))
            for j,x in enumerate(p.inputs):
                if x is not None:
                    counts[j]+=1

    def finish(self, project, c):
        files={f['name']:f['sha256'] for f in project.meta['files']}
        sources={role:files[c[role]['file']] for role in ('primary','secondary') if c[role]}
        if c['secondary'] and c['secondary'].get('media_file'):
            sources['media']=files[c['secondary']['media_file']]
        return dict(schema='motriloom.windows/1',sources=sources,slots=self.slots,present=self.present,
                    config=identity(c),windows={k:v.hexdigest() for k,v in self.streams.items()})


def review_windows(groups, parts, columns, c, replay=None):
    """Count eligible windows without tensors, fitting, evaluation or held-out label names."""
    width, stride = c['window'], c['stride']
    horizon = c['horizon'] if c['task'] == 'forecast' else 0
    counts = dict(train=0, validation=0, test=0)
    audit = dict(cross_gap=0, dropped_targets=0)
    absent = set(range(len(columns)))
    train_labels = set()
    unseen = False
    origins = {}
    duplicate = False
    remaining = MAX_SCALARS
    # Establish label coverage on training windows before evaluating compatibility.
    for part in counts:
        for group, seq in groups.items():
            if parts[group] != part:
                continue
            next_row = 0
            for i, end in window_indices(seq, width, stride, horizon, audit):
                counts[part] += 1
                remaining -= width * len(columns)
                if not duplicate and remaining >= 0:
                    points=seq[i-width+1:i+1]
                    key = input_key(points)
                    if replay is not None:
                        replay.add(part,points,end,key)
                    duplicate = origins.setdefault(key,part) != part
                    if duplicate:
                        origins.clear()
                if part == 'train':
                    if absent:
                        # Inspect each included training row at most once, even with overlap.
                        for j in range(max(next_row, i-width+1), i+1):
                            absent = {k for k in absent if seq[j].inputs[k] is None}
                            if not absent:
                                break
                        next_row = i+1
                    if not horizon and len(train_labels) <= 128:
                        train_labels.add(end.label)
                elif not horizon and end.label not in train_labels:
                    unseen = True

    issues = []
    if not all(counts.values()):
        issues.append('empty')
    if remaining < 0:
        issues.append('budget')
    if duplicate:
        issues.append('duplicate')
    if counts['train']:
        if absent:
            issues.append('missing_input')
        if not horizon:
            if not 2 <= len(train_labels) <= 128:
                issues.append('classes')
            elif unseen:
                issues.append('unseen')
    return dict(window=width, stride=stride, horizon=horizon, counts=counts,
                issues=issues, missing_training_inputs=sorted(absent) if counts['train'] else [], **audit)


def prepare_run(project,c,run,**kwargs):
    from .common import local_file, read_json
    path=local_file(run,'reviewed.json')
    if not path.exists() and not local_file(run,'state.json').exists():
        # Before the first checkpoint there is no state hash to catch a lost receipt.
        from .core_local import DRAFT_FILE
        for filename in ('split-review.json',DRAFT_FILE):
            saved=local_file(project.path,filename)
            if saved.exists():
                preview=read_json(saved)
                check(not (preview.get('config_sha256')==identity(c) and
                           ('replay' in preview or 'replay_sha256' in preview)),
                      '缺少已确认的计划，请恢复完整运行目录。','Missing plan receipt. Restore the complete run.')
    replay=path.exists() and read_json(path).get('schema')=='motriloom.reviewed/2'
    if replay:
        check(run==project.run() and identity(project.meta['config'])==identity(c),
              '当前项目与运行计划不一致，请恢复原项目。','Project and run plans differ. Restore the original project.')
    return prepare(project,c,replay=replay,**kwargs)


def prepare(project,c,*,poll=lambda needed: None, budget=SCRATCH, coverage=None, replay=False):
    import numpy as np
    poll(0)
    validate('run',c)
    check(c['dataset']==project.dataset_id,'原件有变化','Dataset changed')
    members={} if coverage is not None else None
    groups,parts,cols,a=align(project,c,membership=members)
    if members:
        rows=[Counter() for _ in range(a['independent_groups'])]
    recorder=WindowReplay(cols) if replay else None
    w=c['window']
    h=c['horizon'] if c['task']=='forecast' else 0
    bins={k:[] for k in ('train','validation','test')}
    origins={}
    count=0
    a['cross_gap']=0
    for g,seq in groups.items():
        for i, end in window_indices(seq, w, c['stride'], h, a, poll):
            points=seq[i-w+1:i+1]
            key=input_key(points)
            part=parts[g]
            check(origins.setdefault(key,part)==part,'跨集合出现相同输入窗口，请核对重复记录。','Duplicate window across splits.')
            count+=w*len(cols)
            check(count<=MAX_SCALARS,'请增大步长或缩短窗口。','Increase stride or shorten the window.')
            if recorder:
                recorder.add(part,points,end,key)
            if members:
                rows[members[g]][None if h else end.label]+=1
            bins[part].append(((seq,i),end.label,[points[0].sample,points[-1].sample,end.sample,points[-1].matched]))
    check(all(bins.values()),'有集合没有有效窗口，请缩短窗口并检查目标。','Empty split. Shorten the window or check targets.')
    labels=[] if h else sorted({b[1] for b in bins['train']})
    check(h or 2<=len(labels)<=128,'训练集需有 2–128 个类别。','Use 2–128 training classes.')
    data={}
    a.update(split={identity(g)[:16]:v for g,v in parts.items()},columns_input=cols,counts={},distribution={},labels=labels)
    if coverage is not None:
        coverage.update(version=1,rows=None)
        if members:
            order=labels or [None]
            coverage['rows']=[[row[label] for label in order] for row in rows]
    del origins
    stats = None
    for k,b in bins.items():
        poll(len(b)*w*len(cols)*8 + budget)
        raw = np.empty((len(b), w, len(cols)), dtype=np.float64)
        y, refs = [], []
        for j, ((seq, i), label, ref) in enumerate(b):
            if j % 128 == 0:poll(0)
            raw[j] = [p.inputs for p in seq[i-w+1:i+1]]
            y.append(label)
            refs.append(ref)
        refs = tuple(refs)
        b.clear()
        z, stats = normalize(raw, stats, c['scale']=='standard', poll, budget)
        if k=='train':
            a.update(mean=stats[0].tolist(), scale=stats[1].tolist())
        check(h or set(y)<=set(labels),'存在训练集未覆盖的类别。','Unseen class outside training.')
        a['counts'][k]=len(y)
        a['distribution'][k]=dict(Counter(y)) if labels else dict(mean=float(np.mean(y)),std=float(np.std(y)))
        data[k]=(z,np.array([labels.index(v) for v in y],dtype='int64') if labels else np.array(y,dtype='float32'),refs)
    if recorder:
        a['replay']=recorder.finish(project,c)
    if coverage is not None:
        # Bind group order, labels and counts without changing checkpoint data hashes.
        coverage['digest']=identity([identity(a),coverage['version'],coverage['rows']])
    return data,a
