import sys
from pathlib import Path
from .common import save
from .project import Project
from .registry import registry

def main():
    if len(sys.argv)==1:
        from .ui import desktop
        return desktop()
    op=sys.argv[1]
    run=Path(sys.argv[2]).resolve()
    if op=='verify':
        from .exporting import verify
        result=verify(run)
        save(run/'verification.json',result)
        print(result)
        return
    from filelock import FileLock
    from .control import mark, memory, RESERVE
    lock=FileLock(str(run.parent/'.worker.lock'),timeout=0)
    with lock:
        if op=='train':
            if (run/'stop').exists() or memory()<RESERVE:
                mark(run,'stopped' if (run/'stop').exists() else 'memory')
                return
            mark(run,'starting')
        try:
            return execute(op,run)
        except Exception:
            if op=='train':mark(run,'failed')
            raise


def execute(op,run):
    project=Project(run.parent.parent)
    if project.run(run.name)!=run:raise ValueError('Invalid run')
    fn={'train':('Trainer','cpu-first'),'export':('Exporter','safe')}[op]
    registry.get(*fn)(project,run,lambda v:print(v,flush=True))
