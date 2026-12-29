"""Read-only startup checks and a small synthetic sorting exercise."""
from pathlib import Path
import sys
import tempfile

from .control import MIB, START
from .common import check, new_id

LESSON = 'synthetic-trays.csv'


def available_mib():
    """Estimate available RAM without importing the optional training extension."""
    try:
        if sys.platform == 'win32':
            import ctypes as ct
            class Status(ct.Structure):
                _fields_ = [('size',ct.c_uint32),('load',ct.c_uint32),
                            ('total',ct.c_uint64),('free',ct.c_uint64),('other',ct.c_uint64*5)]
            state = Status()
            state.size = ct.sizeof(state)
            if ct.WinDLL('kernel32').GlobalMemoryStatusEx(ct.byref(state)):
                return state.free//MIB
        elif sys.platform.startswith('linux'):
            line = next(x for x in Path('/proc/meminfo').read_text().splitlines() if x.startswith('MemAvailable:'))
            free = int(line.split()[1])*1024
            group = Path('/sys/fs/cgroup')
            limit = group/'memory.max'
            if limit.is_file():
                value = limit.read_text().strip()
                if value != 'max':
                    free = min(free,int(value)-int((group/'memory.current').read_text()))
            return max(0,free)//MIB
    except (OSError,ValueError,IndexError,StopIteration,AttributeError):
        pass
    return None


def inspect_host(root=None):
    from .core_local import site
    try:
        import tkinter as tk
        tk_version = str(root.tk.call('package','provide','Tk')) if root else str(tk.TkVersion)
    except (ImportError,OSError):
        tk_version = None
    try:
        folder = site()
        if folder.is_symlink() or folder.is_junction():
            cpu = 'incomplete'
        elif not folder.exists():
            cpu = 'absent'
        else:
            cpu = 'unverified' if all((folder/n/'__init__.py').is_file()
                                      for n in ('torch','numpy','psutil','safetensors')) else 'incomplete'
    except (OSError,ImportError,ValueError,KeyError,TypeError):
        cpu = 'unknown'
    amount = available_mib()
    return dict(python=sys.version.split()[0],python312=sys.version_info[:2]==(3,12),
                tk=tk_version,window_open=root is not None,available_mib=amount,
                low=None if amount is None else amount < START//MIB,cpu=cpu)


def summary(info):
    amount = info['available_mib']
    memory = '未知 / unknown' if amount is None else f"≈ {amount} MiB"
    return f"Python {info['python']}   ·   Tk {info['tk'] or '缺失 / missing'}   ·   可用内存 / Free {memory}"


def advice(info):
    notes = []
    if not info['python312'] or not info['tk']:
        notes.append('请维护者提供 Python 3.12 与 Tk。 / Ask for Python 3.12 with Tk.')
    elif not info['window_open']:
        notes.append('仅检测到 Tk 模块，未验证显示。 / Tk module only. No display test.')
    if info['low'] is None:
        notes.append('无法读取可用内存，请先查看系统资源。 / Check free RAM manually.')
    elif info['low']:
        notes.append(f'低于 {START//MIB} MiB，先保存计划，资源充足时重查。 / Low RAM. Save and recheck later.')
    if info['cpu']=='unverified':
        notes.append('发现 CPU 扩展文件，尚未验证能否运行。 / Files found. Runtime untested.')
    elif info['cpu']=='absent':
        notes.append('未安装 CPU 扩展。需要训练时请维护者按 CPU-LINKS.md 核验离线包，再到第 4 步选择文件夹。'
                     ' / No CPU extension. Check offline wheels, then select the folder in step 4.')
    else:
        notes.append('无法确认 CPU 扩展完整。保留项目，请维护者检查独立安装。 / Ask for an installation check.')
    return '\n'.join(notes)


def tray_lesson(parent):
    from .demo import ORIGIN
    from .project import Project
    check(not str(parent).startswith(('//','\\\\')) and parent.is_dir() and not parent.is_symlink()
          and not parent.is_junction(),'请选本机普通文件夹。','Choose a local folder without links.')
    lines = ['source,subject,session,timestamp_ms,available_ms,mass_g,signal_V,label']
    for tray in range(6):
        for tick in range(24):
            heavy = (tick//6+tray)%2
            mass = 40+60*heavy+tray+tick/100
            voltage = '' if tick==7 and tray==2 else f'{mass/50:.4f}'
            lines.append(f'{ORIGIN},Tray{tray},Batch1,{tick*100},{tick*100},{mass:.2f},{voltage},'
                         + ('large' if heavy else 'small'))
    with tempfile.TemporaryDirectory(dir=parent) as temp:
        file = Path(temp)/LESSON
        file.write_text('\n'.join(lines)+'\n',encoding='ascii',newline='\n')
        project = Project.create(parent,new_id('Trays'))
        project.add([file],generated=True)
    return project
