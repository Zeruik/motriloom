import time
from .control import boundary, mark, guard
import torch
from safetensors.torch import save as pack,load_file
from .common import save,read_json,atomic,check,identity,hash_file
from .registry import registry
from .windows import prepare_run

def train(project,run,emit):
    return guard(run, lambda poll: _train(project,run,emit,poll))


def _train(project,run,emit,poll):
    c=read_json(run/'config.json')
    data,a=prepare_run(project,c,run,poll=poll)
    from .report import match_review
    reviewed=match_review(run,c,a)
    check(not (run/'model-card.json').exists(),'已有历史报告，请只读查看。','Existing report. Reopen it instead.')
    if (run/'state.json').exists():
        prior=read_json(run/'state.json')
        check(not prior['finished'] and prior['config']==identity(c) and prior.get('reviewed')==reviewed,
              '已完成或计划变更，请重开。','Finished or changed plan. Reopen the project.')
    labels=a['labels']
    spec=dict(schema='motriloom.model/1',model=c['model'],features=len(a['mean']),hidden=c['hidden'],
              primary_count=len(c['primary']['features']),window=c['window'],task=c['task'],labels=labels,outputs=len(labels) or 1)
    evidence={}
    if reviewed:
        evidence=dict(reviewed=reviewed,data_hash=identity(a),model_hash=identity(spec))
        if (run/'state.json').exists():
            check(all(prior[k]==v for k,v in evidence.items()),'恢复输入已变。','Resume evidence changed.')
    save(run/'data-card.json',a)
    save(run/'model.json',spec)
    torch.set_num_threads(1)
    torch.manual_seed(c['seed'])
    model=registry.get('ModelAdapter','torch')(spec)
    loss_fn=torch.nn.CrossEntropyLoss() if labels else torch.nn.MSELoss()
    def xy(split):
        x,y,_=data[split]
        return torch.from_numpy(x),torch.from_numpy(y if labels else y[:,None])
    x,y=xy('train')
    vx,vy=xy('validation')
    state=run/'state.json'
    history=[]
    best=float('inf')
    best_epoch=0
    if state.exists():
        old=read_json(state)
        check(old['config']==identity(c),'设置已变更','Config changed')
        history=old['history']
        best_epoch=old['best_epoch']
        best=history[best_epoch-1]['validation']
        model.load_state_dict(load_file(run/f"epoch-{len(history)}.safetensors"))
    mark(run,'running',len(history))
    carried=history[-1]['elapsed'] if history else 0.
    start=time.monotonic()
    for epoch in range(len(history)+1,c['epochs']+1):
        if history and (len(history)-best_epoch>=c['patience'] or history[-1]['elapsed']>=c['budget_seconds']):break
        if (run/'stop').exists():
            mark(run,'stopped',len(history))
            return {'finished':False}
        model.train()
        total=0
        order = torch.randperm(len(x),generator=torch.Generator().manual_seed(c['seed']+epoch))
        for index, b in enumerate(order.split(c['batch'])):
            if index % 8 == 0:poll()
            model.zero_grad(set_to_none=True)
            loss=loss_fn(model(x[b]),y[b])
            check(torch.isfinite(loss).item(),'请降低学习率或启用标准化。','Lower learning rate or normalize inputs.')
            loss.backward()
            torch.nn.utils.clip_grad_norm_(model.parameters(),5.)
            with torch.no_grad():
                for p in model.parameters():p.add_(p.grad,alpha=-c['learning_rate'])
            total+=float(loss.detach())*len(b)
        poll()
        model.eval()
        with torch.no_grad():
            val=float(loss_fn(model(vx),vy))
        if val<best:best,best_epoch=val,epoch
        elapsed=carried+time.monotonic()-start
        history.append(dict(epoch=epoch,loss=total/len(x),validation=val,elapsed=elapsed))
        check(torch.isfinite(torch.tensor(val)).item(),'验证损失异常。','Non-finite validation loss.')
        atomic(run/f'epoch-{epoch}.safetensors',pack(model.state_dict()))
        status=dict(history=history,best_epoch=best_epoch,config=identity(c),device='cpu',finished=False,**evidence)
        previous=read_json(state)['best_epoch'] if state.exists() else None
        save(state,status)
        for stale in {previous,epoch-1}-{None,0,epoch,best_epoch}:
            (run/f'epoch-{int(stale)}.safetensors').unlink(missing_ok=True)
        emit(history[-1])
        paused=time.monotonic()
        if not boundary(run,epoch):return status
        start+=time.monotonic()-paused
        time.sleep(.08)
    status=read_json(state)
    status['finished']=True
    save(state,status)
    mark(run,'finished',len(history))
    return status
