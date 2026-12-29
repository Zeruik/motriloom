"""Offline installation and review. The default workflow imports only the standard library."""
from collections import Counter
from pathlib import Path
from urllib.parse import unquote,urlsplit
import json
import os
import shutil
import subprocess
import sys
import tempfile

from . import ROOT, __version__
from .align import align, clock_columns, index_rows, split_groups
from .common import Problem,check,hash_file,local_file,new_id,read_json,save,identity
from .project import Project
from .registry import validate
from .windows import review_windows, review_traces
from .tables import clock_basis

BASIC={'.csv','.tsv','.jsonl','.ndjson'}
NOTICE='基础版支持 CSV、TSV 和 JSONL。视频与 Qt 不随包提供，请导入带时间戳的视觉特征表。 / Video and Qt are separate. Import timestamped features.'
CPU_NOTE='尚未安装 CPU 训练扩展。仍可导入并检查记录。 / CPU training is optional. Import and review are available.'


def install(parent,root=ROOT):
    root=root.resolve()
    parent=parent.resolve()
    check(parent.is_dir() and not parent.is_relative_to(root),'请选择包外的文件夹。','Choose a parent outside the package.')
    inventory=read_json(root/'core-files.json')
    dest=parent/'MotriLoom Core'
    if dest.exists():dest=parent/new_id('MotriLoom Core')
    with tempfile.TemporaryDirectory(dir=parent,prefix='.core-') as temp:
        stage=Path(temp)/'app'
        stage.mkdir()
        for name,expected in inventory.items():
            parts=name.split('/')
            check(all(p and p not in ('.','..') and ':' not in p and '\\' not in p for p in parts),
                  '包内路径无效。','Invalid package path.')
            src=root.joinpath(*parts)
            check(not src.is_symlink() and src.resolve().is_relative_to(root) and src.is_file(),
                  '请检查安装包。','Check the package contents.')
            target=stage.joinpath(*parts)
            target.parent.mkdir(parents=True,exist_ok=True)
            shutil.copy2(src,target)
            check(hash_file(target)==expected,'安装包校验失败，未覆盖旧版。','Verification failed. Previous copy preserved.')
        check({'core.py','motriloom/core_ui.py','LICENSE'}<=inventory.keys(),
              '安装包不完整。','Incomplete installer.')
        save(stage/'core-files.json',inventory)
        stage.rename(dest)
    return dest


def cpu_lock():
    platform='win' if sys.platform=='win32' else 'linux'
    subset=ROOT/'locks'/f'{platform}-core-cpu.json'
    if subset.exists():return read_json(subset)
    from tools.build_core import TRAIN
    return [w for w in read_json(ROOT/'locks'/f'{platform}-cpu.json')['wheels'] if w['name'] in TRAIN]


def site():
    return ROOT/('.cpu-'+identity(cpu_lock())[:12])


def verified_wheels(folder,records):
    check(folder.is_dir() and not folder.is_symlink() and not folder.is_junction()
          and not str(folder).startswith(('//','\\\\')),'请选择本机离线包目录。','Select a local wheel folder.')
    for item in records:
        address=urlsplit(item['url'])
        name=unquote(address.path.rsplit('/',1)[1])
        check(address.scheme=='https' and address.netloc in ('files.pythonhosted.org','download-r2.pytorch.org')
              and name.endswith('.whl') and item['name'] not in ('av','shiboken6','pyside6-essentials','pyside6'),
              '扩展清单异常。','Invalid CPU lock.')
        wheel=local_file(folder,name)
        check(wheel.is_file() and hash_file(wheel)==item['sha256'],
              f'缺失或校验失败 / Missing or damaged: {name}','Use the exact locked wheel.')
        yield wheel


def setup_cpu(folder):
    records=cpu_lock()
    target=site()
    check(not target.exists(),'本版本扩展已存在。','CPU extension already installed.')
    with tempfile.TemporaryDirectory(dir=ROOT,prefix='.cpu-stage-') as temp:
        stage=Path(temp)
        req=stage/'requirements.txt'
        req.write_text(''.join(f"{path.resolve().as_uri()} --hash=sha256:{item['sha256']}\n"
                       for path,item in zip(verified_wheels(folder,records),records)),encoding='utf8')
        env=dict(os.environ,PIP_CONFIG_FILE=os.devnull,TMP=temp,TEMP=temp,TMPDIR=temp)
        cmd=[sys.executable,'-I','-B','-X','utf8','-m','pip','--isolated','--disable-pip-version-check','install',
             '--no-input','--no-index','--only-binary=:all:','--no-cache-dir','--no-compile','--ignore-installed',
             '--require-hashes','--target',str(stage/'site'),'-r',str(req)]
        result=subprocess.run(cmd,env=env,cwd=stage)
        check(result.returncode==0,'扩展安装失败。请核对 Python 3.12、pip 和离线包。','Check Python 3.12, pip and the wheel set.')
        (stage/'site').rename(target)


def imported(parent,paths):
    paths=list(map(Path,paths))
    check(paths and all(p.suffix.lower() in BASIC for p in paths),NOTICE,'Select CSV, TSV or JSONL.')
    check(sum(p.stat().st_size for p in paths)<=12*1024**2,'入门版一次最多 12 MiB。','Core accepts up to 12 MiB.')
    p=Project.create(parent,new_id('Records'))
    p.add(paths)
    return p


def review_clocks(project, primary, secondary):
    """Review both streams before label or feature selection, without fitting a model."""
    def review(mapping, first=None):
        table = project.table(mapping['file'])
        try:
            clock_columns(table, mapping, first)
            groups = set(index_rows(table.rows, mapping))
            if first is None:
                check(mapping['person'] or mapping['session'],
                      '请指定人员或会话列。', 'Choose a person or session column.')
                split_groups(groups, 'person' if mapping['person'] else 'session')
            profile = table.time_profile(mapping['time'], mapping['time_unit'], mapping['person'],
                                         mapping['session'], mapping['experiment'])
            return groups, profile
        except Problem as error:
            zh, en = ('主表', 'Primary') if first is None else ('视觉表', 'Visual')
            raise Problem(f'{zh} · {error.zh}', f'{en} · {error.en}') from error

    groups, profile = review(primary)
    result = {'primary': profile}
    if secondary:
        visual, result['secondary'] = review(secondary, primary)
        shared = len(groups & visual)
        check(shared, '两表没有共同分组，请核对人员、会话和实验组列及编号。',
              'No matching groups. Check person, session and experiment IDs in both tables.')
        result.update(shared=shared, primary_only=len(groups)-shared, visual_only=len(visual)-shared)
    return result


def inspect_project(project,config=None):
    c=config if config is not None else current_config(project)
    check(c['dataset']==project.dataset_id,'数据已更改，请重新确认。','Review changed records.')
    check(c.get('target'),'请先在第 3 步选择明确的预测目标或标签。','Choose a target or label in step 3.')
    # Review structural eligibility only. No test metrics, model fitting, or label approval here.
    validate('run',{**c,'confirmed':True})
    groups,parts,cols,a=align(project,c)
    split=dict(Counter(parts.values()))
    info={'origin':a['origin'],'rows':a['raw_rows'],'groups':a['independent_groups'],
          'split_sequences':split,'inputs':cols,'rates':a['time_profiles'],
          'matched':a['matched'],'missing':a['missing_values'],'late':a['late'],
          'unknown_visibility':a['unknown'],'missing_labels':a['unlabelled']}
    from .windows import WindowReplay
    replay=WindowReplay(cols)
    info['window_review'] = review_windows(groups, parts, cols, c, replay)
    if not set(info['window_review']['issues']).intersection(('duplicate','budget')):
        info['replay']=replay.finish(project,c)
    info['trace_review'] = review_traces(groups, parts, len(cols))
    info['delivery'] = dict(basis={k:clock_basis(c[k]) for k in ('primary','secondary') if c[k]},
                            pairing=a.get('pairing'))
    info['config_sha256'] = identity(c)
    info['settings'] = {k:c[k] for k in ('task','target','model','device','seed','epochs','batch',
                                        'learning_rate','scale','missing','sample_ms','max_gap_ms')}
    info.update(rule="split-v1",isolation=c["group"],dataset=project.dataset_id,
                clocks={k:{field:c[k].get(field,"") for field in ("file","time","time_unit","visible","person","session","experiment")}
                        for k in ("primary","secondary") if c[k]},
                assignments=[dict(person=g[0],session=g[1],experiment=g[2],split=parts[g]) for g in sorted(parts)],
                secondary_rows=a.get("considered",0)+a.get("unqueried",0),unqueried=a.get("unqueried",0))
    info["visibility"]={}
    for name in ("late","unknown"):
        visual=a.get("visual_"+name,0)
        info["visibility"][name]=dict(primary=a[name]-visual,secondary=visual)
    return c,info


DRAFT_FILE = 'review-draft.json'


def current_config(project):
    """The project and the selected run must describe exactly the same settings."""
    c = project.meta.get('config')
    if not project.meta.get('latest'):
        return c or project.defaults()
    frozen = read_json(local_file(project.run(), 'config.json'), 2_000_000)
    validate('run', frozen)
    check(identity(c) == identity(frozen) and frozen['dataset'] == project.dataset_id,
          '项目和运行配置不一致，请恢复完整项目副本。',
          'Run settings differ. Restore the complete project.')
    return frozen


def check_current(project):
    project.verify()
    disk = read_json(project.file, 2_000_000)
    check(disk.get('latest') == project.meta['latest'] and
          identity(disk.get('config')) == identity(project.meta['config']) and
          disk.get('files') == project.meta['files'] and disk.get('options') == project.meta['options'],
          '项目已变化，请重开后再预览。','Project changed. Reopen before reviewing.')
    if project.meta['latest']:
        current_config(project)
        # The export worker commits the holdout while the Tk window remains open.
        ledger=disk.get('holdouts')
        check(type(ledger) is dict and all(ledger.get(k)==v for k,v in project.meta['holdouts'].items()),
              '留出集记录已变化，请核对原项目。','Holdout record changed. Check the original project.')
        project.meta['holdouts']=ledger
    else:
        check(identity(disk)==identity(project.meta),'请重新打开项目。','Reopen the project.')


def draft_record(project, c, report):
    # Regenerate the advisory on every open. Keep the v1 eligibility digest stable.
    structural = {k:v for k,v in report.items() if k not in ('trace_review','delivery','replay')}
    return dict(replay_sha256=identity(report.get('replay')),schema='motriloom.review-draft/1', app=__version__,
                parent_run=project.meta['latest'], parent_sha256=identity(project.meta['config']),
                config=c, config_sha256=identity(c), review_sha256=identity(structural),
                window_review=report['window_review'])


def save_review(project, c, expected_replay=None):
    """A subsequent preview must not replace the review belonging to an earlier run."""
    check_current(project)
    check(c.get('target'),'请先在第 3 步选择明确的预测目标或标签。','Choose a target or label in step 3.')
    validate('run', c)
    _, report = inspect_project(project, c)
    check(expected_replay is None or expected_replay==report.get('replay'),
          '处理结果已变化，请重新核对。','Preprocessing changed. Review again.')
    if project.meta['latest']:
        save(local_file(project.path,DRAFT_FILE), draft_record(project,c,report))
    else:
        save(local_file(project.path,'split-review.json'),report)
        old = project.meta['config']
        project.meta['config'] = c
        try:
            project.save()
        except Exception:
            project.meta['config'] = old
            raise
    return report


def _receipt(project,c,report):
    split={identity([a['person'],a['session'],a['experiment']])[:16]:a['split']
           for a in report['assignments']}
    check(report.get('replay') and report['replay']['config']==identity(c),
          '缺少处理快照，请重新预览。','Review again to capture preprocessing.')
    receipt=dict(schema='motriloom.reviewed/2',replay=identity(report['replay']),config=identity(c),dataset=project.dataset_id,
                 inputs=identity(report['inputs']),split=identity(split),groups=report['groups'],
                 counts=report['window_review']['counts'],rule=report['rule'])
    return receipt


def _check_preview(project,c,saved):
    _,fresh=inspect_project(project,c)
    check(identity(saved)==identity(fresh) and not fresh['window_review']['issues'] and fresh.get('replay'),
          '预览或处理结果已变化，请重新核对设置。','Preprocessing changed. Review settings again.')
    return fresh


def replay_saved(project):
    """Rebuild eligible windows without NumPy or training. Never approve a new plan."""
    check_current(project)
    c=current_config(project)
    run=project.run() if project.meta.get('latest') else None
    path=local_file(run,'reviewed.json') if run else local_file(project.path,'split-review.json')
    saved=read_json(path) if path.exists() else {}
    check(saved.get('replay'),'没有已确认的处理快照。旧运行请保留原件。','No saved preprocessing snapshot. Preserve old runs.')
    if run:
        _,report=inspect_project(project,c)
        check(not report['window_review']['issues'] and identity(saved)==identity(_receipt(project,c,report)),
              '运行确认记录与重放结果不符。请核对原项目。','Preprocessing changed. Check the original run.')
        if local_file(run,'state.json').exists():
            from .report import execution_text
            execution_text(project,run)
    else:
        report=_check_preview(project,c,saved)
    expected=identity(report['replay'])
    return dict(matched=True,sha256=expected,slots=report['replay']['slots'],present=report['replay']['present'])


def reviewed_run(project,c):
    """Freeze the saved preview, not current widget values or a prior run."""
    check_current(project)
    check(project.dataset_id not in project.meta['holdouts'],
          '本项目已评估留出集。请保留原报告，另用独立记录建新项目。',
          'Holdout already used. Keep the original report and use new independent groups.')
    if project.meta.get('latest'):
        saved,report=restore_draft(project)
    else:
        saved=current_config(project)
        report=_check_preview(project,saved,read_json(local_file(project.path,'split-review.json')))
    check(c['confirmed'] and identity(c)==identity(saved)==report['config_sha256']
          and not report['window_review']['issues'],
          '计划已变或存在问题。请重新核对划分。','Review the split again before starting.')
    receipt=_receipt(project,c,report)
    return project.new_run(c,reviewed=receipt)


def has_draft(project):
    try:
        record = read_json(local_file(project.path, DRAFT_FILE), 2_000_000)
        return record['parent_run'] == project.meta['latest']
    except (ValueError, KeyError, TypeError, RecursionError, OSError):
        return False


def restore_draft(project):
    """Recompute eligibility. A draft never restores a checkpoint or approves a run."""
    check(project.meta.get('latest'),
          '还没有运行记录，请用「继续项目」打开已保存的预览。',
          'No run yet. Use Reopen project to return to the preview.')
    check_current(project)
    parent = project.meta['config']
    path = local_file(project.path,DRAFT_FILE)
    check(path.exists(),'尚未保存新草稿，请先预览修改。','No draft yet. Preview changes first.')
    try:
        d = read_json(path, 2_000_000)
        check(d['parent_run'] == project.meta['latest'] and d['parent_sha256'] == identity(parent),
              '草稿属于较早的运行，请从当前运行重新预览。',
              'Earlier run. Start a new preview from the current run.')
        c = d['config']
        validate('run', c)
        check(d['schema']=='motriloom.review-draft/1' and d['config_sha256']==identity(c),
              '草稿配置已变化，请重新预览。','Draft settings changed. Preview again.')
        # Hidden training parameters cannot be modified by opening a draft.
        editable = {'primary','secondary','window','stride','task','target','group','device','model','epochs','budget_seconds'}
        check(c['device']=='cpu' and c['model']=='linear' and
              all(c[k]==parent[k] for k in parent.keys()-editable),
              '草稿包含无法在任务页确认的修改。','Draft contains unsupported changes.')
        for role in ('primary','secondary'):
            original, proposed = parent[role], c[role]
            allowed = {'time','time_unit','person','session','experiment','visible','features'}
            check((original is proposed is None) or (original and proposed and
                  {k:v for k,v in original.items() if k not in allowed} ==
                  {k:v for k,v in proposed.items() if k not in allowed}),
                  '草稿的来源或对齐参数已变。','Draft source or alignment settings changed.')
        _, report = inspect_project(project,c)
        expected = draft_record(project,c,report)
        if 'replay_sha256' not in d:
            expected.pop('replay_sha256')
        if d.get('app') in ('0.1.7','0.1.8','0.1.9','0.1.10'):
            # Earlier source previews used this same structural draft schema.
            expected['app'] = d['app']
        check(identity(d)==identity(expected),
              '草稿和当前版本的检查结果不一致，请重新预览。',
              'Draft or inspection changed. Preview again.')
        report['draft_of_run'] = d['parent_run']
        return c, report
    except Problem:
        raise
    except (OSError, KeyError, ValueError, TypeError, AttributeError, RecursionError) as error:
        raise Problem('草稿文件有误，请用「继续项目」打开原运行。',
                      'Invalid draft. Reopen the original project.') from error
