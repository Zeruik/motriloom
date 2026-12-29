import numpy as np
import torch
from safetensors.torch import load_file
from .common import read_json,save,atomic,identity,check,hash_file,local_file
from .registry import registry
from .windows import prepare_run

def probe(model,spec):
    x=torch.linspace(-1,1,steps=spec['window']*spec['features']*6).reshape(3,spec['window'],-1)
    with torch.no_grad():return model(x).numpy()

def verify(folder):
    spec=read_json(local_file(folder,'model.json'))
    model=registry.get('ModelAdapter','torch')(spec)
    path=local_file(folder,'weights.safetensors')
    ref=read_json(local_file(folder,'probe.json'))
    check(path.stat().st_size<50000000 and hash_file(path)==ref['sha256'],'权重校验失败','Weight hash mismatch')
    model.load_state_dict(load_file(path))
    y=probe(model.eval(),spec)
    check(np.shape(ref['output'])==y.shape and np.allclose(y,ref['output'],atol=1e-6,rtol=1e-6),'推理不一致','Inference mismatch')
    return dict(max_abs_error=float(np.max(abs(y-ref['output']))))

def export(project,run,emit):
    check(not (run/'model-card.json').exists(),'已有历史报告，请直接打开。','Existing report. Reopen it instead.')
    state=read_json(run/'state.json')
    c=read_json(run/'config.json')
    check(state['finished'] and state['config']==identity(c),'请先完成训练。','Finish training first.')
    key=project.dataset_id
    ledger=project.meta['holdouts']
    check(ledger.get(key,run.name)==run.name,'本项目测试集已用于其他训练。','Test set already used by another run.')
    spec=read_json(run/'model.json')
    model=registry.get('ModelAdapter','torch')(spec)
    src=local_file(run,'epoch-'+str(int(state['best_epoch']))+'.safetensors')
    model.load_state_dict(load_file(src))
    model.eval()
    coverage={}
    data,a=prepare_run(project,c,run,coverage=coverage)
    from .report import match_review
    reviewed=match_review(run,c,a)
    check(state.get('reviewed')==reviewed and (not reviewed or
          (state['data_hash']==identity(a)==identity(read_json(run/'data-card.json'))
           and state['model_hash']==identity(spec))),
          '运行证据与计划不符，停止导出。','Execution evidence changed. Export stopped.')
    ledger[key]=run.name
    project.save()
    x,y,_=data['test']
    train=data['train'][1]
    labels=a['labels']
    base=np.tile(np.bincount(train,minlength=len(labels)),(len(y),1)) if labels else np.full((len(y),1),train.mean())
    with torch.no_grad():pred=model(torch.from_numpy(x)).numpy()
    evaluate=registry.get('Evaluator','holdout')
    report=dict(coverage=coverage,test=evaluate(y,pred,labels),baseline=evaluate(y,base,labels),origin=a['origin'],
                limitation='Offline observations only. Synthetic results do not establish real-world performance.')
    if reviewed:
        report['execution']=identity(state)
    atomic(run/'weights.safetensors',src.read_bytes())
    save(run/'probe.json',dict(output=probe(model,spec).tolist(),sha256=hash_file(src)))
    save(run/'model-card.json',report)
    emit(report)
    return report
