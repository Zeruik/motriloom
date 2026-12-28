"""Worker acknowledgements are separate from UI requests and checkpoint data."""
import time
from .common import check, read_json, save

MIB = 1024**2
START = 1280*MIB
RESERVE = 512*MIB


def memory():
    import psutil
    return psutil.virtual_memory().available


def admit(available):
    check(available>=START, '可用内存低于 1.25 GiB，项目已保留。请稍后再试。',
          'Less than 1.25 GiB available. Project saved. Retry later.')


def mark(run,phase,epoch=0):
    save(run/'phase.json',dict(phase=phase,epoch=epoch))


def phase(run,active):
    if not active:
        if (run/'state.json').exists() and read_json(run/'state.json')['finished']:
            return 'finished'
        if (run/'phase.json').exists():
            last=read_json(run/'phase.json')['phase']
            return last if last in ('stopped','memory','failed') else 'interrupted'
        return 'ready'
    if (run/'stop').exists():return 'stopping'
    last=read_json(run/'phase.json')['phase'] if (run/'phase.json').exists() else 'starting'
    if (run/'pause').exists() and last not in ('stopped','memory','paused','finished','failed'):
        return 'pausing'
    return last


def boundary(run,epoch,available=memory,wait=time.sleep):
    """Stop at a committed epoch. No sleeping worker is retained under pressure."""
    paused=False
    while True:
        if (run/'stop').exists():
            mark(run,'stopped',epoch)
            return False
        if available()<RESERVE:
            mark(run,'memory',epoch)
            return False
        if not (run/'pause').exists():
            mark(run,'running',epoch)
            return True
        if not paused:
            mark(run,'paused',epoch)
            paused=True
        wait(.15)


TEXT={
'ready':'准备就绪 / Ready','starting':'正在启动 / Starting','running':'正在训练 / Running',
'pausing':'本轮保存后暂停 / Pause requested','paused':'检查点已保存，已暂停 / Paused at checkpoint',
'stopping':'等待安全停止 / Stopping','stopped':'已停止，可继续 / Stopped. Resume when ready',
'memory':'可用内存过低，已安全停止 / Low memory. Stopped safely',
'interrupted':'上次运行中断，可恢复 / Interrupted. Resume available',
'finished':'已完成 / Complete','failed':'运行失败 / Failed'}
