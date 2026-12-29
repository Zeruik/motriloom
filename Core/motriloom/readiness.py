"""Offline preflight. Metadata is evidence of versions, never proof of trusted binaries."""
from email.parser import BytesHeaderParser
import platform
import re
import sys
from .common import check, identity
from .control import START, MIB
from .core_local import cpu_lock, site, resume_preview
from .welcome import inspect_host


def package_errors(folder, records):
    """Read bounded headers from the selected Core extension only. No imports or .pth."""
    expected={r['name']: r['version'] for r in records}
    observed={name: [] for name in expected}
    if folder.is_symlink() or folder.is_junction() or not folder.is_dir():
        return sorted(expected)
    for dist in folder.glob('*.dist-info'):
        key=dist.name[:-10].partition('-')[0].lower().replace('_','-')
        if key not in expected:
            continue
        meta=dist/'METADATA'
        try:
            if dist.is_symlink() or dist.is_junction() or meta.is_symlink() or not meta.is_file():
                return sorted(expected)
            with meta.open('rb') as f:
                header=f.read(65536).replace(b'\r\n',b'\n').split(b'\n\n',1)[0]
            fields=BytesHeaderParser().parsebytes(header)
            names=fields.get_all('Name',[])
            versions=fields.get_all('Version',[])
            if len(names)!=1 or re.sub('[-_.]+','-',names[0].lower())!=key or len(versions)!=1:
                return sorted(expected)
            observed[key].append(versions[0])
        except (OSError,ValueError,TypeError,AttributeError):
            return sorted(expected)
    return sorted(k for k,v in expected.items() if observed[k]!=[v])


def environment(info):
    records=cpu_lock()
    expected={r['name']:r['version'] for r in records}
    failures=[]
    if (not info['python312'] or sys.implementation.name!='cpython' or sys.maxsize<=2**32
            or sys.platform not in ('win32','linux') or platform.machine().lower() not in ('amd64','x86_64')):
        failures.append('请使用受维护的 64 位 CPython 3.12，Windows 或 Linux x86-64。 / Check platform.')
    if info['low'] is not False:
        failures.append('可用内存不足或未知，保存计划后稍后重查。 / Low or unknown RAM. Recheck later.')
    if info['cpu']!='unverified':
        failures.append('本副本缺训练扩展或文件不全。请维护者按 CPU-LINKS.md 核对离线包。 / Check offline wheels.')
    else:
        bad=package_errors(site(),records)
        if bad:
            failures.append('版本缺失、重复或不符，请维护者核对独立副本。 / Check versions · '+', '.join(bad))
    amount=info['available_mib']
    lines=['暂不能训练 / Blocked' if failures else '静态检查通过，运行能力待验 / Static checks only',*failures,
           f"Python {info['python']} · CPU · RAM {amount if amount is not None else '?'} MiB / 启动门槛 {START//MIB} MiB",
           f"本版锁定 / Required · torch {expected['torch']} · {len(records)} packages · SHA-256",identity(records),
           '只核对文件与版本声明。未加载训练库，未验证二进制。 / Metadata only. No imports or binary validation.']
    return not failures,'\n'.join(lines)


def review(project,selection,root=None):
    return review_snapshot(project,selection,root)[0]


def review_snapshot(project,selection,root=None):
    from .plan_pass import fingerprint
    r=resume_preview(project,selection)
    c=selection
    check(c['device']=='cpu' and c['model'] in ('linear','mlp') and not c['search'] and c['repeats']==1,
          '仅核对单次 CPU 计划。','Single CPU plan required.')
    stamp=fingerprint(c,r)
    counts=r['window_review']['counts']
    n=counts['train']
    batches=(n+c['batch']-1)//c['batch']
    width=len(r['replay']['present']['train'])
    size=sum(counts.values())*c['window']*width*2*4
    classification=c['task']=='classification'
    _,host=environment(inspect_host(root))
    model='线性 / Linear' if c['model']=='linear' else f"MLP · 隐藏层 / hidden {c['hidden']}"
    baseline='训练集多数类 / training majority' if classification else '训练集均值 / training mean'
    return '\n'.join([
        '已确认的计划 · 未训练，无成绩 / Saved plan · No training or scores',host,'',
        '1  复算一致 / Replay verified',
        f"分组 / Groups {r['groups']} · Train {n} · Validation {counts['validation']} · Holdout {counts['test']}",
        '按验证损失选轮次。留出集封存到最终评估。 / Select by validation loss. Keep holdout sealed.',
        f"对照 / Baseline · {baseline}",
        f"输入及掩码 / Values + masks · {c['window']} × {width} × 2 · float32",
        f"全部输入张量 / Input tensors {size} bytes · 不含标签、模型和运行库，不能预测峰值。 / Not peak RAM.",'',
        '2  新运行 / New run',
        f"{model} · {c['task']} · CPU 单线程 / one thread",
        f"本地实现 / motriloom.model/1 · Seed {c['seed']} · 随机初始化，不读取旧权重。 / Fresh weights. No pretrained model.",
        f"每批最多 / Batch {c['batch']} · 每轮 / Batches per epoch {batches} · 最多 / Epochs {c['epochs']}",
        f"最多更新 / Update limit {batches*c['epochs']} · 学习率 / LR {c['learning_rate']}",
        f"连续 {c['patience']} 轮验证损失未改善或累计 {c['budget_seconds']} s 后不再开新一轮。",
        'Patience and time checked between epochs. 可能超时，非硬截止。 / Time may overrun.',
        '检查结束后仍需另点训练。 / Start separately after checking resources.',
        '计划 / Plan SHA-256',stamp['plan_sha256'],'处理 / Replay SHA-256',stamp['replay_sha256'],
        '交接版本 / Receipt format',stamp['schema'],'方法源码 / Method SHA-256',stamp['method_sha256']]),stamp
