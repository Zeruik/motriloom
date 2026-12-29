"""Offline fingerprints for a saved, unused plan. Never import settings from a receipt."""
from hashlib import sha256
from . import ROOT
from .common import check, encoded, identity, local_file, read_json
from .core_local import resume_preview, replay_saved, check_current

SCHEMA='motriloom.plan-pass/1'
SOURCES=('align','tables','windows','core_local','registry','models','training','exporting','metrics')


def method_id():
    # Source scope, not an installation attestation. Lock and host checks stay local.
    return identity({n:sha256((ROOT/'motriloom'/(n+'.py')).read_bytes().replace(b'\r\n',b'\n')).hexdigest()
                     for n in SOURCES})


def changes(old,new):
    impacts=[]
    for key,title in [('primary','主表 / Main'),('secondary','辅表 / Auxiliary')]:
        a,b=old[key] or {},new[key] or {}
        for fields,label in [
            (('file','features'),'输入列或顺序改变，需重算标准化与掩码 / Inputs and masks'),
            (('time','time_unit','visible'),'时间列或单位改变，需重查对齐与迟到 / Timing and alignment'),
            (('person','session','experiment'),'分组列改变，需重查独立划分 / Group isolation'),
            (('units',),'字段单位改变，需核对量纲 / Units')]:
            if any(a.get(k,'')!=b.get(k,'') for k in fields):
                impacts.append(title+' · '+label)
    for fields,label in [
        (('target','task','horizon'),'目标改变，重新确认标签与基线 / Target and baseline'),
        (('window','stride','max_gap_ms','sample_ms'),'窗口改变，重新统计样本 / Window counts'),
        (('epochs','budget_seconds','batch','learning_rate','seed','model'),'预算或模型改变，重新确认 / Budget or model')]:
        if any(old.get(k)!=new.get(k) for k in fields):
            impacts.append(label)
    if old.get('group')!=new.get('group') and not any('Group isolation' in s for s in impacts):
        impacts.append('分组策略改变，需重查独立划分 / Group isolation')
    if not impacts and identity(old)!=identity(new):
        impacts.append('设置与已存版本不同，请重新审核 / Settings changed')
    return impacts


def receipt(project,c):
    r=resume_preview(project,c)
    return fingerprint(c,r)


def fingerprint(c,r):
    return dict(schema=SCHEMA,stage='preprocessing-only',method_sha256=method_id(),
                plan_sha256=identity(c),replay_sha256=identity(r['replay']))


def exchange(project,c,path,*,save=False,expected=None):
    check(not str(path).startswith(('//',chr(92)*2)) and path.suffix.lower()=='.mlplan',
          '请使用本地 .mlplan 文件。','Choose a local .mlplan file.')
    target=local_file(path.parent,path.name)
    current=receipt(project,c)
    check(expected is None or current==expected,'审核后计划已变，请重开。','Plan changed. Reopen.')
    content=encoded(current,pretty=True)
    if save:
        check(not target.resolve().is_relative_to(project.path.resolve()) and not target.exists(),
              '请在项目外另存新文件。','Save outside the project under a new name.')
        with target.open('xb') as out:
            out.write(content)
    else:
        check(target.is_file() and target.stat().st_size==len(content),
              '文件缺失或格式不符。','Missing or invalid receipt.')
        with target.open('rb') as src:
            data=src.read(len(content)+1)
        check(data==content,'交接单与当前计划、处理或源码不一致，请核对原副本。',
              'Receipt differs. Check the original project and method version.')
    action='另存 / Saved' if save else '复算相符 / Matched'
    return action+' · 未执行，需在本机另查训练条件 / Not run. Check host separately.\nSHA-256 '+sha256(content).hexdigest()


def stage(project):
    check_current(project)
    if not project.meta['latest']:
        if not project.meta.get('config'):
            return '尚无已存计划 / No saved plan'
        record=receipt(project,project.meta['config'])
        return ('已存计划 · 预处理复算一致 · 未训练、未评估 / Saved plan. Replay matched. No training or evaluation.\n'
                '训练条件需单独审核 / Check readiness separately.\n'+encoded(record,pretty=True).decode().strip())
    from .report import saved_report,execution_text
    run=project.run()
    result=saved_report(project,run)
    if result:
        card=read_json(local_file(run,'model-card.json'))
        if card.get('fixture') is True:
            return '构造示例，未训练 / Constructed fixture, no training'
        return '已有历史评估记录，本次未执行 / Saved evaluation only. No new run.\n'+result[0]
    check(project.dataset_id not in project.meta['holdouts'],
          '留出集已使用但报告缺失，请检查原副本。','Holdout used but report missing.')
    replay_saved(project)
    if not local_file(run,'state.json').exists():
        return '已有运行目录，未见完整轮次记录 / Run created. No committed epoch found.'
    return '运行记录 · 未见评估报告 / Run record. No evaluation report.\n'+execution_text(project,run)
