import numpy as np
from collections import Counter
from .align import align
from .common import check,identity
from .registry import validate


def prepare(project,c):
    validate('run',c)
    check(c['dataset']==project.dataset_id,'原件有变化','Dataset changed')
    groups,parts,cols,a=align(project,c)
    w=c['window']
    h=c['horizon'] if c['task']=='forecast' else 0
    bins={k:[] for k in ('train','validation','test')}
    origins={}
    count=0
    for g,seq in groups.items():
        for i in range(w-1,len(seq)-h,c['stride']):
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
            bins[part].append((x,end.label,[points[0].sample,points[-1].sample,end.sample,points[-1].matched]))
    check(all(bins.values()),'有集合没有有效窗口，请缩短窗口并检查目标。','Empty split. Shorten the window or check targets.')
    labels=[] if h else sorted({b[1] for b in bins['train']})
    check(h or 2<=len(labels)<=128,'训练集需有 2–128 个类别。','Use 2–128 training classes.')
    data={}
    a.update(split={identity(g)[:16]:v for g,v in parts.items()},columns_input=cols,counts={},distribution={},labels=labels)
    for k,b in bins.items():
        x,y,refs=zip(*b)
        x=np.asarray(x,dtype=float)
        if k=='train':
            check(np.isfinite(x).any(axis=(0,1)).all(),'有输入在训练集中全为空。','An input is missing throughout training.')
            m=np.nanmean(x,axis=(0,1))
            s=np.nanstd(x,axis=(0,1))
            s[s<1e-8]=1
            if c['scale']=='none':m[:]=0;s[:]=1
            a.update(mean=m.tolist(),scale=s.tolist())
        valid=np.isfinite(x)
        z=np.concatenate([np.where(valid,(x-m)/s,0),valid],axis=2).astype('float32')
        check(h or set(y)<=set(labels),'存在训练集未覆盖的类别。','Unseen class outside training.')
        a['counts'][k]=len(y)
        a['distribution'][k]=dict(Counter(y)) if labels else dict(mean=float(np.mean(y)),std=float(np.std(y)))
        data[k]=(z,np.array([labels.index(v) for v in y],dtype='int64') if labels else np.array(y,dtype='float32'),refs)
    return data,a
