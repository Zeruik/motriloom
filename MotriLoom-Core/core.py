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
    if args==['doctor']:
        from motriloom.welcome import inspect_host,summary,advice
        info=inspect_host()
        print(summary(info))
        print(advice(info))
        print('检查未启动训练。 / Diagnostic only. No training started.')
        return 0
    if args and args[0] in ('worksheet','worksheet-check','exchange-save','exchange-check','exchange','handoff','template','execution','replay','plan','inspect','inspect-draft','checklist','checklist-draft'):
        from motriloom.common import Problem
        from motriloom.project import Project
        try:
            if args[0] in ('worksheet','worksheet-check'):
                from motriloom.lesson_review import worksheet,verify_text
                if len(args)!=(3 if args[0]=='worksheet-check' else 2):
                    raise Problem('请选择托盘项目，核验时另选 TXT。','worksheet PROJECT or worksheet-check PROJECT TXT')
                project=Project(Path(args[1]))
                text=worksheet(project,project.meta.get('config'))
                print(verify_text(Path(args[2]),text) if len(args)==3 else text,end='')
                return 0
            if args[0] in ('exchange-save','exchange-check'):
                from motriloom.exchange import review_file
                if len(args)!=5:
                    raise Problem('请提供类型、原件、独立摘要和清单。','PROFILE FILE SHA256 REVIEW')
                print(review_file(Path(args[2]),args[1],args[3],Path(args[4]),create=args[0]=='exchange-save'))
                return 0
            if args[0]=='exchange':
                from motriloom.exchange import report
                if len(args)!=4:
                    raise Problem('请提供类型、交换包与独立摘要。','exchange PROFILE FILE SHA256')
                print(report(Path(args[2]),args[1],args[3]))
                return 0
            if args[0]=='handoff':
                from motriloom.handoff import review, render, sdk_text
                if len(args)!=2:
                    raise Problem('请选择 Kinet 双表之一、核验记录或 SDK ZIP。','Choose one CSV, review or SDK ZIP.')
                path=Path(args[1])
                print(sdk_text(path) if path.suffix.lower()=='.zip' else render(review(path)))
                return 0
            if args[0]=='template':
                if len(args)!=3:
                    raise Problem('请选择新项目和已确认的参照项目。','Supply the new and reviewed project paths.')
                from motriloom.core_local import mapping_proposal
                _,text=mapping_proposal(Project(Path(args[1])),Project(Path(args[2])))
                print(text,end='')
                return 0
            if len(args)!=2:
                raise Problem('请选择一个项目目录。','Choose one project directory.')
            inspect=restore_draft if args[0].endswith('-draft') else inspect_project
            project=Project(Path(args[1]))
            if args[0]=='execution':
                from motriloom.report import execution_text, saved_report
                if not project.meta['latest']:
                    print('尚无运行，仅有计划或导入记录。 / No run yet.')
                    return 0
                run=project.run()
                result=saved_report(project,run)
                print('\n\n'.join(result) if result else execution_text(project,run))
                return 0
            if args[0]=='plan':
                from motriloom.core_local import current_config
                from motriloom.checklist import teaching_plan
                project.verify()
                print(teaching_plan(project,current_config(project)),end='')
                return 0
            if args[0]=='replay':
                from motriloom.core_local import replay_saved
                print(json.dumps(replay_saved(project),ensure_ascii=False,allow_nan=False))
                return 0
            c,result=inspect(project)
            if args[0].startswith('checklist'):
                from motriloom.checklist import checklist
                print(checklist(project,c,result),end='')
            else:
                print(json.dumps(result,ensure_ascii=False,allow_nan=False))
        except (ValueError,OSError,KeyError,TypeError,IndexError,OverflowError) as exc:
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
        try:
            import tkinter as tk
            from motriloom.core_ui import desktop
        except ImportError as exc:
            if exc.name not in ('tkinter','_tkinter'):
                raise
            print('缺少 Tk。请维护者检查 Python 3.12 的 Tk 组件。 / Ask your maintainer to check Python 3.12 and Tk.',file=sys.stderr)
            return 2
        try:
            return desktop(bool(args))
        except tk.TclError:
            print('无法使用图形界面。请在本地图形桌面重开并检查 Tk。 / Open on a local desktop. 请运行离线检查 / Run python3.12 core.py doctor or see START-HERE.txt.',file=sys.stderr)
            return 2
    else:
        raise SystemExit('Unknown operation')


if __name__=='__main__':
    # Only this executable owns its redirected streams. Leave interactive hosts alone.
    for stream in (sys.stdout,sys.stderr):
        if stream is not None and not stream.isatty() and hasattr(stream,'reconfigure'):
            stream.reconfigure(encoding='utf-8',errors='backslashreplace')
    raise SystemExit(main())
