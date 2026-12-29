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
    if args and args[0] in ('plan-receive','plan-copy','plan-stage','plan-save','plan-check','readiness','worksheet','worksheet-check','exchange-save','exchange-check','exchange','handoff','template','execution','replay','plan','inspect','inspect-draft','checklist','checklist-draft'):
        from motriloom.common import Problem
        from motriloom.project import Project
        try:
            if args[0] in ('plan-receive','plan-copy'):
                from motriloom.receiving import finish,receive,copy_lesson,output
                from motriloom.receiving import open_project
                if args[0]=='plan-copy' and len(args)==4:
                    project=open_project(Path(args[1]))
                    print(copy_lesson(project,project.meta.get('config'),Path(args[2]),Path(args[3])).file)
                    return 0
                if args[0]!='plan-receive' or not 3<=len(args)<=6:
                    raise Problem('请提供项目、交接单与选项。','Check project, receipt and options.')
                opts=args[3:]
                dest=None
                if len(opts)>=2 and opts[-2]=='--out':
                    dest=Path(opts[-1])
                    opts=opts[:-2]
                if len(opts)>1 or '--out' in opts:
                    raise Problem('请核对选项。','Use [WHEELS] [--out NEW.json].')
                project=open_project(Path(args[1]))
                report=finish(receive(project,project.meta.get('config'),Path(args[2]),Path(opts[0]) if opts else None))
                if dest:output(project,dest,report)
                print(json.dumps(report,ensure_ascii=False,allow_nan=False))
                return 0
            if args[0] in ('plan-save','plan-check'):
                from motriloom.plan_pass import exchange
                if len(args)!=3:
                    raise Problem('请提供项目和交接单。','Supply PROJECT and FILE.mlplan.')
                project=Project(Path(args[1]))
                print(exchange(project,project.meta.get('config'),Path(args[2]),save=args[0]=='plan-save'))
                return 0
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
            if args[0]=='plan-stage':
                from motriloom.plan_pass import stage
                print(stage(project))
                return 0
            if args[0]=='readiness':
                from motriloom.readiness import review
                print(review(project,project.meta.get('config')))
                return 0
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
        if args[0]=='train':
            from motriloom.readiness import environment
            from motriloom.welcome import inspect_host
            ok,details=environment(inspect_host())
            if not ok:
                raise SystemExit(details)
        sys.path.append(str(site()))
        from motriloom.common import limit_threads
        limit_threads()
        from motriloom.control import admit,memory
        admit(memory())
        from motriloom.cli import main as worker
        return worker()
    elif args in ([],['setup'],['inbox']):
        try:
            import tkinter as tk
            from motriloom.core_ui import desktop
        except ImportError as exc:
            if exc.name not in ('tkinter','_tkinter'):
                raise
            if args==['inbox']:
                print('离线接收 / Offline: core.py plan-receive PROJECT FILE.mlplan',file=sys.stderr)
            print('缺少 Tk。请维护者检查 Python 3.12 的 Tk 组件。 / Ask your maintainer to check Python 3.12 and Tk.',file=sys.stderr)
            return 2
        try:
            if args==['inbox']:
                from motriloom.receive_ui import inbox
                root=tk.Tk()
                root.withdraw()
                inbox(root,standalone=True)
                root.mainloop()
                return 0
            return desktop(bool(args))
        except tk.TclError:
            if args==['inbox']:
                print('离线接收 / Offline: core.py plan-receive PROJECT FILE.mlplan',file=sys.stderr)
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
