"""Read-only, bounded handoff checks. A wheel is only ever a stream of bytes."""
from hashlib import sha256
import os
from pathlib import Path
import platform
import re
import sys
import tempfile
from urllib.parse import unquote, urlsplit

from .common import Problem, check, encoded, identity, local_file, new_id
from .core_local import cpu_lock, resume_preview, save_review
from .lesson_review import is_tray, worksheet
from .plan_pass import exchange, fingerprint
from .project import Project
from .readiness import environment
from .welcome import inspect_host, LESSON

LOCKS={'win32':'5f35e259f0ccb9e9813b8e57d2d1ce9f37dd14761a242c1d421fe79a7376d9c4',
       'linux':'e07ee3350fd167a4530008efcb4120fbf78714f5c6f844b6062016e1719f6d4e'}
MAX_BYTES=512*1024*1024
REQUIRED={'torch','numpy','psutil','safetensors'}


def local_folder(path):
    path=Path(path)
    check(not str(path).startswith(('//','\\\\')) and '..' not in path.parts,
          '请选择本机目录。','Choose a local directory.')
    path=path.absolute()
    if sys.platform=='win32':
        import ctypes
        check(ctypes.windll.kernel32.GetDriveTypeW(path.anchor) in (2,3,6),
              '请选择本机磁盘。','Use a local drive.')
    for part in (*reversed(path.parents),path):
        check(not part.is_symlink() and not part.is_junction() and part.is_dir(),
              '目录缺失或含链接。','Missing or linked directory.')
    return path


def open_project(path):
    file=path.name=='project.motriloom'
    local_folder(path.parent if file else path)
    if file:
        local_file(path.parent,path.name)
    project=Project(path)
    check(not project.meta.get('latest') and not project.meta['holdouts'] and not any(project.runs.iterdir()),
          '该项目有运行或留出记录，请保留原件，到主窗口查看历史。不要删除运行目录。',
          'History found. Preserve the project and review its records.')
    check(project.meta.get('config') and project.meta['config'].get('confirmed') is True,
          '项目还没有确认计划。请核对交接单对应的项目，或在第 3 步确认并预览。',
          'No confirmed plan. Check the paired project or review step 3.')
    return project


def compatible():
    if (sys.implementation.name!='cpython' or sys.version_info[:2]!=(3,12)
            or sys.maxsize<=2**32 or platform.machine().lower() not in ('x86_64','amd64')):
        return False
    if sys.platform=='win32':
        return True
    try:
        libc=os.confstr('CS_GNU_LIBC_VERSION') if sys.platform=='linux' else ''
        name,version=libc.split()
        return name=='glibc' and tuple(map(int,version.split('.'))) >= (2,28)
    except (ValueError,AttributeError,OSError):
        return False


def catalogue():
    lock=cpu_lock()
    check(identity(lock)==LOCKS.get(sys.platform),'本机依赖锁未受支持或发生变化。','Unknown or changed platform lock.')
    items=[]
    names=set()
    for entry in lock:
        name=entry['name']
        url=urlsplit(entry['url'])
        filename=unquote(url.path.rsplit('/',1)[-1])
        prefix=name.replace('-','_')+'-'+entry['version']+'-'
        host='download-r2.pytorch.org' if name=='torch' else 'files.pythonhosted.org'
        tag=filename.rsplit('-',1)[-1]
        valid_tag=(tag=='any.whl' or (tag=='win_amd64.whl' if sys.platform=='win32'
                   else bool(re.fullmatch(r'manylinux[\w.]+x86_64\.whl',tag))))
        check(set(entry)=={'name','url','license','sha256','version'} and name not in names
              and url.scheme=='https' and url.netloc==host and not (url.query or url.fragment)
              and filename.startswith(prefix) and re.fullmatch(r'[\w.+-]+\.whl',filename) and valid_tag
              and (name!='torch' or (entry['version'].endswith('+cpu') and '-cp312-cp312-' in filename))
              and entry['license'] and re.fullmatch('[0-9a-f]{64}',entry['sha256']),
              '请核对随包依赖清单。','Invalid bundled CPU lock.')
        names.add(name)
        items.append(dict(entry,filename=filename,status='unchecked'))
    check(REQUIRED<=names,'训练清单不完整。','Incomplete CPU lock.')
    return dict(schema='motriloom.cpu-inventory/1',target='win-amd64' if sys.platform=='win32'
                else 'linux-x86_64-glibc2.28+',requires='CPython 3.12 x64',compatible=compatible(),
                lock_sha256=identity(lock),packages=items)


def inspect_item(folder,item):
    try:
        f=local_file(folder,item['filename'])
        if not f.exists():
            return 'missing'
        if not f.is_file() or f.stat().st_size>MAX_BYTES:
            return 'unsafe'
        digest=sha256()
        size=0
        with f.open('rb') as src:
            while block:=src.read(1024*1024):
                size+=len(block)
                if size>MAX_BYTES:
                    return 'unsafe'
                digest.update(block)
                yield item['name']
        if digest.hexdigest()!=item['sha256']:
            return 'mismatch'
        item['bytes']=size
        return 'matched'
    except (OSError,Problem):
        return 'unsafe'


def receive(project,c,slip,folder=None,*,expected=None):
    """Yield progress for Tk. Return the report after rechecking the original evidence."""
    local_folder(slip.parent)
    r=resume_preview(project,c)
    stamp=fingerprint(c,r)
    exchange(project,c,slip,expected=expected or stamp)
    inv=catalogue()
    if folder is not None:
        folder=local_folder(folder)
        for item in inv['packages']:
            item['status']=yield from inspect_item(folder,item)
        exchange(project,c,slip,expected=stamp)
        check(identity(cpu_lock())==inv['lock_sha256'],'依赖清单已变化。','CPU lock changed.')
    files=inv['packages']
    host=inspect_host()
    ok,_=environment(host)
    sources=r['replay']['sources']
    return dict(schema='motriloom.receive/1',receipt=stamp,receipt_sha256=sha256(encoded(stamp,pretty=True)).hexdigest(),
                source_sha256=dict(sources),replay_schema=r['replay']['schema'],
                synthetic=project.synthetic,inventory=inv,python=host['python'],installed_files=host['cpu'],
                ram='unknown' if host['low'] is None else 'low' if host['low'] else 'threshold-met',
                host_static=bool(ok and inv['compatible']),wheels_matched=all(i['status']=='matched' for i in files),
                runtime='untested',training='not-started',evaluation='none')


def finish(iterator):
    while True:
        try:
            next(iterator)
        except StopIteration as end:
            return end.value


def output(project,path,report):
    parent=local_folder(path.parent)
    target=local_file(parent,path.name)
    check(path.suffix.lower()=='.json' and not parent.is_relative_to(project.path) and not target.exists(),
          '请在项目外另存新的 JSON。','Save a new JSON outside this project.')
    with target.open('xb') as f:
        f.write(encoded(report,pretty=True))


def copy_lesson(project,c,slip,parent,expected=None):
    local_folder(slip.parent)
    exchange(project,c,slip,expected=expected)
    check(is_tray(project) and not project.meta['holdouts'] and not any(project.runs.iterdir()),
          '只可复制尚未运行的内置托盘练习。','Only a clean, unused tray lesson can be copied.')
    worksheet(project,c)
    parent=local_folder(parent)
    check(not parent.is_relative_to(project.path),'请在项目外另存。','Choose a folder outside the project.')
    with tempfile.TemporaryDirectory(dir=parent) as tmp:
        clone=Project.create(Path(tmp),new_id('Trays'))
        clone.add([local_file(project.raw,LESSON)],generated=True)
        save_review(clone,c)
        exchange(clone,c,slip,expected=expected)
        exchange(project,c,slip,expected=expected)
        target=local_file(parent,clone.path.name)
        check(not target.exists(),'副本名称冲突。','Copy already exists.')
        clone.path.rename(target)
    return Project(target)


def guidance(report):
    inv=report['inventory']
    states={i['status'] for i in inv['packages']}
    hints=[]
    if not inv['compatible']:
        hints.append('系统不匹配。需 64 位 CPython 3.12，Windows x64 或 Linux x86-64 glibc ≥ 2.28。 / Platform mismatch.')
    if report['ram']!='threshold-met':
        hints.append('内存不足或未知。保留计划，资源充足后重查。 / Recheck RAM later.')
    if report['installed_files']=='absent':
        hints.append('本副本缺 CPU 扩展。仍可保存报告和复算。 / Extension absent. Review still works.')
    elif not report['host_static']:
        hints.append('到第 4 步审核本机版本和内存。 / Check versions and memory in step 4.')
    if states=={'unchecked'}:
        hints.append('尚未选目录。如有维护者提供的本机文件，可选「核对离线包」。 / Optional local check via Files.')
    elif report['wheels_matched']:
        hints.append('文件摘要相符。未安装或加载这些包。 / Wheel hashes match. No installation or load.')
    else:
        if 'missing' in states:
            hints.append('缺指定文件。请维护者按下方版本核对目录，不要改名替代。 / Missing files. Check versions.')
        if states & {'unsafe','mismatch'}:
            hints.append('文件损坏、含链接或无法读取。请停止使用该目录，核对可信原件。 / Do not use this folder.')
    return hints


def render(report):
    inv=report['inventory']
    items=inv['packages']
    count=sum(i['status']=='matched' for i in items)
    head=['交接单相符 · 未训练、未评估 / Matched · No training or evaluation',
          '本机静态检查通过，运行未验 / Static checks only' if report['host_static'] else
          '本机训练条件未通过 / Host blocked',
          f"Python {report['python']} · CPU 扩展文件 {report['installed_files']} · RAM {report['ram']}",
          *guidance(report),
          '「另存核验」生成 JSON。练习副本仅适用未运行的内置托盘。 / Save JSON. Copy is for unused built-in trays only.',
          '合成练习 / Synthetic' if report['synthetic'] else '来源身份未核实 / Origin unverified',
          '交接单 / Receipt SHA-256 '+report['receipt_sha256'],
          '窗口契约 / Windows schema '+report['replay_schema'],
          '原件摘要 / Source SHA-256']
    head.extend(f'{k} · {v}' for k,v in report['source_sha256'].items())
    titles={'schema':'格式','stage':'阶段','plan_sha256':'计划','method_sha256':'方法','replay_sha256':'预处理'}
    for k,v in report['receipt'].items():
        head.append(f'{titles[k]} {k} · {v}')
    head.extend(['摘要不能证明作者或安装完整性。 / No authentication or runtime proof.',
                 '原件不变。第 2 步复算可撤销未保存修改。 / Resume to undo unsaved edits.',
                 f"离线文件 / Wheels {count}/{len(items)} · {inv['target']} · {inv['requires']}",
                 '平台条件相符 / Platform matches' if inv['compatible'] else '平台不符或未知 / Platform unsupported',
                 '锁 / Lock SHA-256 '+inv['lock_sha256']])
    labels=dict(unchecked='未选目录',matched='字节相符',missing='缺失',unsafe='不可安全读取',mismatch='摘要不符')
    for i in items:
        head.append(f"{labels[i['status']]} / {i['status']} · {i['name']} {i['version']} · {urlsplit(i['url']).hostname}")
    return '\n'.join(head)
