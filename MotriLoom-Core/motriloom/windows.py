import numpy as np
from collections import Counter
from .align import align
from .common import check,identity
from .registry import validate


# Only the large numeric scratch arrays are budgeted. Aligned records, references
# and returned float32 tensors still scale with the number of retained windows.
SCRATCH = 1024**2


def normalize(raw, stats, standard, poll, budget):
    """Reuse each float64 row for its float32 values and float32 presence mask."""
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


def prepare(project,c,*,poll=lambda needed: None, budget=SCRATCH):
    poll(0)
    validate('run',c)
    check(c['dataset']==project.dataset_id,'原件有变化','Dataset changed')
    groups,parts,cols,a=align(project,c)
    w=c['window']
    h=c['horizon'] if c['task']=='forecast' else 0
    bins={k:[] for k in ('train','validation','test')}
    origins={}
    count=0
    for g,seq in groups.items():
        for step, i in enumerate(range(w-1,len(seq)-h,c['stride'])):
            if step % 256 == 0:poll(0)
            end=seq[i+h]
            if seq[i-w+1].block!=end.block:continue
            if end.label is None:
                a['dropped_targets']+=1
                continue
            points=seq[i-w+1:i+1]
            x=[p.inputs for p in points]
            key=identity(x)
            part=parts[g]
            check(origins.setdefault(key,part)==part,'跨集合出现相同输入窗口，请核对重复记录。','Duplicate window across splits.')
            count+=w*len(cols)
            check(count<=8000000,'请增大步长或缩短窗口。','Increase stride or shorten the window.')
            bins[part].append(((seq,i),end.label,[points[0].sample,points[-1].sample,end.sample,points[-1].matched]))
    check(all(bins.values()),'有集合没有有效窗口，请缩短窗口并检查目标。','Empty split. Shorten the window or check targets.')
    labels=[] if h else sorted({b[1] for b in bins['train']})
    check(h or 2<=len(labels)<=128,'训练集需有 2–128 个类别。','Use 2–128 training classes.')
    data={}
    a.update(split={identity(g)[:16]:v for g,v in parts.items()},columns_input=cols,counts={},distribution={},labels=labels)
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
    return data,a
