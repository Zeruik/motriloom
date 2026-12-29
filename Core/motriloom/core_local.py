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


def resume_preview(project, selection):
    """Validate a saved pre-run lesson without rewriting its receipt or creating a run."""
    check_current(project)
    saved=project.meta.get('config')
    check(saved and saved.get('confirmed') is True and not project.meta.get('latest')
          and project.dataset_id not in project.meta['holdouts'],
          '请选择已确认且尚未运行的计划。','Choose a confirmed plan without an existing run.')
    check(identity(selection)==identity(saved),
          '当前选择与已存计划不同。重开项目恢复原设置，或在第 3 步审核修改。',
          'Settings differ. Reopen for saved settings or review changes in step 3.')
    path=local_file(project.path,'split-review.json')
    check(path.is_file(),'缺少划分记录，请重新核对。','Missing split review. Review settings again.')
    return _check_preview(project,saved,read_json(path))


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


def mapping_proposal(project,source):
    """Use a verified project as a local field template. Neither project is written."""
    from .tables import clock_unit
    check_current(project)
    check(not project.meta['latest'] and not project.meta.get('config') and not project.synthetic,
          '请先导入新表，已保存的项目不能替换映射。','Import fresh tables. Saved projects cannot be replaced.')
    for p in (project,source):
        check(len(p.names) in (1,2) and all(Path(n).suffix.lower() in BASIC for n in p.names)
              and sum(f['bytes'] for f in p.meta['files'])<=12*1024**2 and not p.meta['options'],
              '仅支持默认读取的单表或双表，合计不超过 12 MiB。','Use one or two default-format tables up to 12 MiB.')
    check(len(source.names)==len(project.names),'新旧表数不同。','Table count differs.')
    check(not {f['sha256'] for f in source.meta['files']}.intersection(f['sha256'] for f in project.meta['files']),
          '原件重复。请勿用旧数据另建测试集。','Repeated file. Do not reuse a holdout.')
    replay_saved(source)
    old=current_config(source)
    check(old['confirmed'] and old['group']=='person' and old['primary']['person'] and
          bool(old['secondary'])==(len(project.names)==2),
          '模板须有可核对的对象列和对应表数。','A confirmed subject mapping and matching table count are required.')
    c=project.defaults()
    streams=[]
    before_ids=set()
    after_ids=set()
    for role,name in zip(('primary','secondary'),project.names):
        prior=old[role]
        previous=source.table(prior['file'])
        current=project.table(name)
        title='主表 / Primary' if role=='primary' else '视觉表 / Visual'
        check(set(previous.fields)==set(current.fields),
              title+' 表头不同。请检查表顺序、列名和单位，或手动映射。',
              'Headers differ. Check table order, names and units or map manually.')
        mapping=project.mapping(name,role=='secondary')
        for key in ('person','session','experiment','time','time_unit','visible'):
            mapping[key]=prior.get(key,'')
        check(mapping['person'] and clock_unit(mapping['time'])==mapping['time_unit'] and
              (not mapping['visible'] or clock_unit(mapping['visible'])==mapping['time_unit']),
              title+' 请逐表手动核对对象与时间单位。','Verify subject and explicit clock units manually.')
        if role=='secondary':
            check(not prior.get('media_file') and not prior.get('frame_index'),
                  '外部媒体不支持复用。','External media cannot be reused.')
            mapping.update(offset_ms=prior['offset_ms'],max_age_ms=prior['max_age_ms'])
        features=[f for f in current.fields if f in prior['features']]
        check(len(features)==len(prior['features']),'输入列不完整。','Missing feature columns.')
        check(all(prior['units'].get(f,'')==mapping['units'].get(f,'') for f in features),
              '手工单位需重新核对。','Review custom units manually.')
        mapping['features']=features
        c[role]=mapping
        for ids,tab in ((before_ids,previous),(after_ids,current)):
            ids.update(str(row[mapping['person']]).strip().casefold() for row in tab.rows)
        streams.append((role,mapping))
    check(not before_ids.intersection(after_ids),
          '新旧项目有相同对象代号，请核对独立性，不要改名绕过。',
          'Subject IDs overlap. Check independence. Do not relabel groups.')
    if c['secondary']:
        check(set(source.table(old['primary']['file']).fields)!=set(source.table(old['secondary']['file']).fields),
              '两表表头一样，无法判别角色，请手动映射。','Identical table headers. Assign roles manually.')
    c.update(group='person',task=old['task'],target=old['target'],window=old['window'],stride=old['stride'])
    check(all(c[k]==old[k] for k in ('horizon','sample_ms','max_gap_ms','scale','missing')),
          '旧项目有自定义预处理，请手动核对。','Review custom preprocessing manually.')
    clocks=review_clocks(project,c['primary'],c['secondary'])
    from .checklist import display
    lines=['仅建议映射，请重新确认语义和共同时间基准。 / Check meaning and shared clocks.',
           '对象代号无交集，仍需确认独立性。训练预算已重置。 / Verify independence. Budget reset.',
           f"{c['task']} · {display(c['target'])} · 窗口/步长 Window/stride {c['window']}/{c['stride']}"]
    prior_clocks=review_clocks(source,old['primary'],old['secondary'])
    for role,m in streams:
        hz=clocks[role]['hz']
        old_hz=prior_clocks[role]['hz']
        visible=display(m['visible']) if m['visible'] else '仅离线 / Offline only'
        lines.append(f"{role} · {display(m['person'])} · {display(m['time'])} [{m['time_unit']}]")
        lines.append(f"原始估算 Old → new · {old_hz or '未知 Unknown'} → {hz or '未知 Unknown'} Hz")
        if not hz or not old_hz or hz!=old_hz:
            lines.append('请重查窗口与帧龄，不自动换算。 / Recheck window and frame age. No conversion.')
        if role=='primary' and hz and old_hz:
            span=1000*(c['window']-1)
            lines.append(f'按均匀采样估算首尾跨度 / Nominal span ≈ {span/old_hz:.5g} → {span/hz:.5g} ms')
        labels=[display(f)+' ['+(display(m['units'].get(f)) if m['units'].get(f) else '未知 Unknown')+']'
                for f in m['features']]
        lines.append('可用 Ready '+visible+' · 输入 Inputs '+', '.join(labels))
        if role=='secondary':
            lines.append(f"偏移 Offset {m['offset_ms']} ms · 最大帧龄 Max age {m['max_age_ms']} ms")
    lines.append('请在第 3 步核对标签、缺失与分组。 / Review labels, missing inputs and splits in step 3.')
    return c,'\n'.join(lines)+'\n'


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
        if 'replay_sha256' not in d and d.get('app') in ('0.1.7','0.1.8','0.1.9','0.1.10'):
            expected.pop('replay_sha256')
        if d.get('app') in ('0.1.7','0.1.8','0.1.9','0.1.10','0.1.11'):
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
