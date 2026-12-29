"""Local, revalidated pre-run worksheet for the built-in synthetic tray exercise."""
from .common import check, identity, local_file
from .welcome import LESSON

# Generated LF and the original Windows CRLF exercise. Never normalize existing originals.
PINS = {'1d3e09a974779251c1771b3b621732f18a41c176e44ed5c7e49660bcd527e90b',
        'c8996bd4dc7e02984059782facb6e9cb814478ca05d47022a10fb84822940d85'}
FIELDS = dict(time='timestamp_ms',time_unit='ms',person='subject',session='session',
              visible='available_ms',experiment='')
WHY = dict(time='采集时刻决定窗口顺序。 / Order by capture time.',
           time_unit='每 100 毫秒采样。选秒会放大 1000 倍。 / Seconds inflate intervals 1000×.',
           person='各托盘从零计时。请按托盘分组，保留重复时刻。 / Each tray restarts at zero. Keep the rows.',
           session='会话区分记录批次。 / Keep sessions separate.',
           visible='必须知道当时能否使用读数。 / Check availability at decision time.',
           experiment='练习没有额外实验段。 / No extra segment in this exercise.')


def is_tray(p):
    return bool(p and p.synthetic and p.tables==[LESSON] and len(p.meta['files'])==1
                and p.meta['files'][0]['sha256'] in PINS)


def wrong_field(mapping):
    return next((k for k,v in FIELDS.items() if mapping.get(k)!=v),None)


def worksheet(project,selection):
    from .core_local import resume_preview
    check(is_tray(project),'仅适用于内置合成托盘练习。','Choose the built-in synthetic tray exercise.')
    r=resume_preview(project,selection)
    m=selection['primary']
    check(not wrong_field(m) and selection['group']=='person' and selection['missing']=='mask'
          and selection['task']=='classification' and selection['target']=='label'
          and m['features'] and set(m['features']) <= {'mass_g','signal_V'},
          '请核对托盘映射，选择 label 分类和质量或电压。','Review tray fields and classify label with mass or voltage.')
    replay=r['replay']
    counts=r['window_review']['counts']
    slots=replay['slots']['train']
    lines=['融训 · 合成托盘练习 / Synthetic tray worksheet v1',
           '仅复算预处理 · 尚未训练 · 无模型分数 / Preprocessing only. No training or scores.',
           '只读核对。可打印此页。 / Read-only. Print this page locally.','',
           '1  采集与分组 / Sampling and grouping',
           f"{r['rows']} 条合成记录 / rows · {r['groups']} 托盘 / trays · 100 ms",
           'timestamp_ms → available_ms · 先按 subject 分组，再开窗 / Split before windowing',
           f"窗口 / Window {selection['window']} · 步长 / Stride {selection['stride']}",
           f"窗口数 / Counts · Train {counts['train']} · Validation {counts['validation']} · Holdout {counts['test']}",
           '留出仅列总数，不用于选参。 / Keep holdout sealed.','',
           '2  缺测 / Missing data',
           '原表缺 1 个电压值。掩码保留未知，不补标签。 / One voltage gap. Mask missing inputs only.',
           '重叠窗口可多次遇到同一空值。 / One gap can affect several windows.']
    for key,n in zip(m['features'],replay['present']['train'],strict=True):
        lines.append(f'训练窗口内 / Train · {key} · 有效 / present {n}/{slots} · 掩码 / masked {slots-n}')
    lines.extend(['','3  已保存预算 / Planned only',
                  f"label · linear CPU · {selection['epochs']} 轮 / epochs · {selection['budget_seconds']} s · Seed {selection['seed']}",
                  '4  重开同一项目 → 复算计划 → 练习总结 → 核验 TXT',
                  'Reopen → Resume plan → Worksheet → Verify TXT',
                  '原件 / Source SHA-256',replay['sources']['primary'],
                  '处理快照 / Replay SHA-256',identity(replay)])
    return '\n'.join(lines)+'\n'


def verify_text(path,text):
    check(not str(path).startswith(('//','\\\\')) and path.suffix.lower()=='.txt',
          '请选择本地 TXT。','Choose a local TXT file.')
    file=local_file(path.parent,path.name)
    expected=text.encode('utf-8-sig')
    check(file.is_file() and file.stat().st_size==len(expected) and file.read_bytes()==expected,
          '总结与复算不符。请核对项目和原始 TXT，不要覆盖旧文件。','Worksheet differs. Check the project and original TXT.')
    return '总结一致 · 未训练 / Worksheet verified. No training.'
