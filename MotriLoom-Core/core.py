"""MotriLoom Core. Keep the application path separate from projects and user packages."""
import json
import os
from pathlib import Path
import sys

BASE=Path(__file__).resolve().parent
sys.path.insert(0,str(BASE))
for key in ('OMP_NUM_THREADS','MKL_NUM_THREADS','OPENBLAS_NUM_THREADS','NUMEXPR_NUM_THREADS'):
    os.environ[key]='1'


def main():
    from motriloom.core_local import install,setup_cpu,site,inspect_project,restore_draft
    args=sys.argv[1:]
    if args and args[0] in ('inspect','inspect-draft','checklist','checklist-draft'):
        from motriloom.common import Problem
        from motriloom.project import Project
        try:
            if len(args)!=2:
                raise Problem('请选择一个项目目录。','Choose one project directory.')
            inspect=restore_draft if args[0].endswith('-draft') else inspect_project
            project=Project(Path(args[1]))
            c,result=inspect(project)
            if args[0].startswith('checklist'):
                from motriloom.checklist import checklist
                print(checklist(project,c,result),end='')
            else:
                print(json.dumps(result,ensure_ascii=False,allow_nan=False))
        except (ValueError,OSError,KeyError,TypeError) as exc:
            message=str(exc) if isinstance(exc,Problem) else '无法检查项目，请检查文件。 / Check project files.'
            print(json.dumps({'error':message},ensure_ascii=False),file=sys.stderr)
            return 2
        return 0
    if args and args[0]=='install':
        print(install(Path(args[1])))
    elif args and args[0]=='cpu':
        setup_cpu(Path(args[1]))
    elif args and args[0] in ('train','export','verify'):
        if not site().is_dir():
            raise SystemExit('未安装 CPU 扩展 / CPU extension not installed')
        sys.path.append(str(site()))
        from motriloom.common import limit_threads
        limit_threads()
        from motriloom.control import admit,memory
        admit(memory())
        from motriloom.cli import main as worker
        return worker()
    elif args in ([],['setup']):
        from motriloom.core_ui import desktop
        return desktop(bool(args))
    else:
        raise SystemExit('Unknown operation')


if __name__=='__main__':
    # Only this executable owns its redirected streams. Leave interactive hosts alone.
    for stream in (sys.stdout,sys.stderr):
        if stream is not None and not stream.isatty() and hasattr(stream,'reconfigure'):
            stream.reconfigure(encoding='utf-8',errors='backslashreplace')
    raise SystemExit(main())
