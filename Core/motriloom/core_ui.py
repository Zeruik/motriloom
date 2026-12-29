"""Small local Tk interface. No web server, Qt, media decoder or ML import at startup."""
from pathlib import Path
import sys
import subprocess
import tempfile
import tkinter as tk
from tkinter import ttk,filedialog,messagebox
from . import ROOT
from .welcome import inspect_host, summary, advice, tray_lesson, LESSON
from .common import Problem,check,new_id,read_json
from .project import Project
from .lesson_review import is_tray, FIELDS, WHY, wrong_field, worksheet, verify_text
from .core_local import install,imported,review_clocks,site,NOTICE,CPU_NOTE
from .core_local import DRAFT_FILE, check_current, current_config, has_draft, restore_draft, save_review
from .report import saved_report
from .checklist import WINDOW_HINTS, checklist, export_text, trace_notice, delivery_notice
from .tables import clock_basis, candidates
from .core_local import inspect_project
from .control import TEXT,phase,recovery_text

NAVY='#102B45'
MINT='#38CFA3'
PAPER='#F5F8FA'

def child(*args):
    return [sys.executable,'-I','-S','-B',str(ROOT/'core.py'),*map(str,args)]


def pick_folder(title):
    path=filedialog.askdirectory(title=title,mustexist=True)
    return Path(path) if path else None


class Studio:
    def __init__(self,root):
        self.root=root
        self.project=self.run=self.proc=None
        self.config=None
        self.buttons={}
        self.fields={}
        self.confirm=tk.BooleanVar(value=False)
        self.status=tk.StringVar(value='先点「首次使用向导」，无需训练即可预览。 / Get started without training.')
        root.title('MotriLoom Core · 融训')
        scale=max(1.,round(root.winfo_fpixels('1i')/96,1))
        width=min(round(850*scale),root.winfo_screenwidth()-36)
        height=min(round(650*scale),root.winfo_screenheight()-70)
        root.geometry(f'{width}x{height}')
        root.minsize(min(round(600*scale),width),min(round(460*scale),height))
        root.configure(bg=PAPER)
        try:
            self.icon=tk.PhotoImage(file=str(ROOT/'assets/motriloom.png')).subsample(10)
            root.iconphoto(True,self.icon)
        except tk.TclError:
            self.icon=None
        font='Microsoft YaHei UI' if sys.platform=='win32' else 'Sans'
        style=ttk.Style()
        style.theme_use('clam')
        style.configure('.',font=(font,10),background=PAPER,foreground=NAVY)
        style.configure('TButton',padding=(10,8),background='white',borderwidth=1)
        style.configure('Accent.TButton',background=MINT,font=(font,10,'bold'))
        style.map('TButton',background=[('active','#C8F4E7')])
        style.configure('TNotebook.Tab',padding=(9,7))
        style.map('TNotebook.Tab',background=[('selected',NAVY)],foreground=[('selected','white')])
        header=tk.Frame(root,bg=NAVY)
        header.pack(fill='x')
        tk.Label(header,text='  MotriLoom   /   融训',image=self.icon,compound='left',
                 bg=NAVY,fg='white',font=(font,16,'bold'),padx=19,pady=10).pack(side='left')
        tk.Label(header,text='CORE    ·    本地离线   Offline',bg=NAVY,fg=MINT,padx=18,font=(font,10)).pack(side='right')
        self.banner=ttk.Label(root,text='请仅使用已获授权的副本  /  Offline observations only',padding=(16,7))
        self.banner.pack(fill='x')
        self.tabs=ttk.Notebook(root)
        self.tabs.pack(fill='both',expand=True,padx=14)
        pages=[]
        for title in ('1 导入 Import','2 检查 Review','3 任务 Task','4 训练 Train','5 导出 Export'):
            page=ttk.Frame(self.tabs,padding=12)
            self.tabs.add(page,text=title)
            pages.append(page)
        self.pages=pages
        def label(parent,text):
            w=ttk.Label(parent,text=text,wraplength=round(540*scale),justify='left')
            w.pack(anchor='w',pady=5)
            return w
        def button(parent,key,text,fn,main=False):
            w=ttk.Button(parent,text=text,command=lambda:self.guard(fn),style='Accent.TButton' if main else 'TButton')
            w.pack(fill='x',pady=3)
            self.buttons[key]=w
        p=pages[0]
        self.host_label=label(p,summary(inspect_host(root)))
        first=ttk.Frame(p)
        first.pack(fill='x')
        button(first,'welcome','首次使用向导 / Get started',self.welcome,True)
        button(first,'demo','其他合成示例 / Other demo',self.demo)
        for key in ('welcome','demo'):
            self.buttons[key].pack(side='left',fill='x',expand=True)
        self.buttons['welcome'].focus_set()
        button(p,'import','导入 CSV、TSV 或 JSONL  /  Import a local table',self.load)
        pair_row=ttk.Frame(p)
        pair_row.pack(fill='x')
        button(pair_row,'pair','导入双表 / Import two tables',self.pair)
        button(pair_row,'lesson','双表练习与模板 / Clock lesson',self.clock_lesson)
        for key in ('pair','lesson'):
            self.buttons[key].pack(side='left',fill='x',expand=True)
        saved=ttk.Frame(p)
        saved.pack(fill='x')
        button(saved,'open','继续项目 / Reopen project',self.reopen)
        button(saved,'draft','打开预览草稿 / Open draft',lambda:self.reopen(draft=True))
        for key in ('open','draft'):
            self.buttons[key].pack(side='left',fill='x',expand=True)
        extra=ttk.Frame(p)
        extra.pack(fill='x')
        button(extra,'handoff','Kinet 0.8 / Replay',self.handoff)
        button(extra,'optional','可选组件 / Components',self.components)
        button(extra,'exchange','交换包 / Exchange · Kinet 0.10',self.exchange)
        for key in ('handoff','exchange','optional'):
            self.buttons[key].pack(side='left',fill='x',expand=True)
        p=pages[1]
        grid=ttk.Frame(p)
        grid.pack(fill='x')
        for i,(key,title) in enumerate([('time','时间 Clock'),('time_unit','单位 Unit'),('person','人员 Person'),('session','会话 Session'),('visible','可见 Visible'),('experiment','实验 Experiment')]):
            r,c=divmod(i,2)
            ttk.Label(grid,text=title).grid(row=r,column=2*c,sticky='w',padx=4,pady=3)
            widget=ttk.Combobox(grid,state='readonly',width=13)
            widget.grid(row=r,column=2*c+1,sticky='ew',padx=4)
            grid.columnconfigure(2*c+1,weight=1)
            widget.bind('<<ComboboxSelected>>',lambda _:self.invalidate())
            self.fields[key]=widget
        self.group_title=grid.grid_slaves(row=1,column=0)[0]
        self.undo_mapping=None
        self.primary_title=label(p,'')
        self.aux_box=ttk.LabelFrame(p)
        self.aux_fields={}
        for i,key in enumerate(self.fields):
            r,c=divmod(i,2)
            ttk.Label(self.aux_box,text=grid.grid_slaves(row=r,column=2*c)[0].cget('text')).grid(row=r,column=2*c,sticky='w')
            w=ttk.Combobox(self.aux_box,state='readonly',width=12)
            w.grid(row=r,column=2*c+1,sticky='ew')
            self.aux_box.columnconfigure(2*c+1,weight=1)
            w.bind('<<ComboboxSelected>>',lambda _:self.invalidate())
            self.aux_fields[key]=w
        self.preview=tk.Canvas(p,bg='white',highlightthickness=0,height=84)
        self.preview.pack(fill='x',pady=5)
        self.clock_actions=ttk.Frame(p)
        self.clock_actions.pack(fill='x')
        button(self.clock_actions,'reuse','复用映射 / Reuse fields',self.reuse)
        button(self.clock_actions,'restore','复算计划 / Resume plan',lambda:self.explain(resume=True))
        self.buttons['restore'].pack_forget()
        button(self.clock_actions,'repair','修正映射 / Fix',self.fix_fields)
        self.buttons['repair'].pack_forget()
        button(self.clock_actions,'inspect','核对时间与分组 / Check clocks',self.inspect,True)
        for key in ('reuse','inspect'):
            self.buttons[key].pack(side='left',fill='x',expand=True)
        p=pages[2]
        row=ttk.Frame(p)
        row.pack(fill='x')
        self.task=ttk.Combobox(row,state='readonly',values=('分类 / Classify','预测下次观测 / Forecast'),width=25)
        self.task.current(0)
        self.task.pack(side='left')
        self.target=ttk.Combobox(row,state='readonly',width=20)
        self.target.pack(side='right')
        options=ttk.Frame(p)
        options.pack(fill='x',pady=4)
        self.window=tk.StringVar(value='12')
        self.stride=tk.StringVar(value='2')
        for label_text, variable in [('窗口行数 Window',self.window),('每次移动 Stride',self.stride)]:
            ttk.Label(options,text=label_text).pack(side='left')
            ttk.Spinbox(options,from_=1,to=256,width=4,textvariable=variable).pack(side='left',padx=5)
            variable.trace_add('write',lambda *_:self.invalidate())
        ttk.Label(options,text='输入 Inputs ↓').pack(side='left')
        button(options,'plan','建议与预算 / Plan',self.plan)
        self.buttons['plan'].pack(side='right',fill='none')
        self.inputs=tk.Listbox(p,selectmode='multiple',exportselection=False,height=4,fg=NAVY,bg='white',
                               selectbackground=NAVY,selectforeground='white',borderwidth=0)
        self.inputs.pack(fill='both',expand=True)
        self.aux_inputs=tk.Listbox(p,selectmode='multiple',exportselection=False,height=3)
        self.aux_inputs.bind('<<ListboxSelect>>',lambda _:self.invalidate())
        self.accept=ttk.Checkbutton(p,text='已核对目标、分组和时间  /  Confirm labels, groups and clocks',variable=self.confirm,
                                    command=lambda:None if self.confirm.get() else self.invalidate())
        self.accept.pack(anchor='w')
        actions=ttk.Frame(p)
        actions.pack(fill='x')
        button(actions,'checklist','核对设置 / Check settings',self.explain)
        button(actions,'review','预览划分 / Preview group split',self.review,True)
        for key in ('checklist','review'):
            self.buttons[key].pack(side='left',fill='x',expand=True)
        p=pages[3]
        self.audit=label(p,'')
        self.extension=label(p,'')
        self.cpu_row=ttk.Frame(p)
        self.cpu_row.pack(fill='x')
        button(self.cpu_row,'worksheet','练习总结 / Worksheet',self.lesson_sheet)
        self.buttons['worksheet'].pack_forget()
        button(self.cpu_row,'readiness','训练前审核 / Audit',self.readiness)
        self.buttons['readiness'].pack(side='left',fill='x',expand=True)
        button(self.cpu_row,'cpu','离线依赖 / Wheels',self.cpu)
        self.buttons['cpu'].pack(side='left',fill='x',expand=True)
        button(p,'train','训练或恢复线性模型  /  Train or resume linear model',self.train,True)
        controls=ttk.Frame(p)
        controls.pack(fill='x')
        button(controls,'pause','暂停或继续  /  Pause or continue',self.pause)
        button(controls,'stop','停止并保留检查点  /  Stop safely',self.stop)
        for name in ('pause','stop'):
            self.buttons[name].pack(side='left',fill='x',expand=True)
        p=pages[4]
        label(p,'只有确认模型后再评估留出集。导出结果保存在项目的 runs 目录。\nEvaluate only after model selection. Results stay in the local run folder.')
        button(p,'export','最终测试并导出  /  Evaluate and export',lambda:self.final('export'),True)
        button(p,'verify','独立回读  /  Verify in a new process',lambda:self.final('verify'))
        self.details=tk.BooleanVar(value=False)
        bar=ttk.Frame(p)
        bar.pack(fill='x')
        self.save_txt=ttk.Button(bar,text='另存报告 / Save TXT',command=lambda:self.guard(self.save_report))
        self.save_txt.pack(side='right')
        self.toggle=ttk.Checkbutton(bar,text='计划、执行与对照 / Details',variable=self.details,
                                    command=self.render_report)
        self.toggle.pack(side='left',pady=3)
        panel=ttk.Frame(p)
        panel.pack(fill='both',expand=True)
        self.result=tk.Text(panel,height=4,width=10,wrap='word',bg='white',fg=NAVY,relief='flat',
                            font=(font,10),padx=8,pady=5,spacing3=3)
        scroll=ttk.Scrollbar(panel,command=self.result.yview)
        self.result.configure(yscrollcommand=scroll.set)
        scroll.pack(side='right',fill='y')
        self.result.pack(fill='both',expand=True)
        self.clear_report()
        self.footer=tk.Label(root,textvariable=self.status,bg='#E3F4F0',fg=NAVY,
                             anchor='w',justify='left',font=(font,10),padx=12,pady=7,wraplength=780)
        self.footer.pack(side='bottom',before=self.tabs,fill='x',padx=14,pady=4)
        # Give the error and navigation controls priority on short displays.
        def fit_height(event):
            if event.widget is not root:
                return
            compact = event.height < 600*scale
            if compact and header.winfo_manager():
                header.pack_forget()
            elif not compact and not header.winfo_manager():
                header.pack(fill='x',before=self.banner)
        root.bind('<Configure>',fit_height,add='+')
        self.footer.bind('<Configure>',lambda e:self.footer.configure(wraplength=max(200,e.width-30)))
        self.task.bind('<<ComboboxSelected>>',lambda _:self.invalidate())
        self.target.bind('<<ComboboxSelected>>',lambda _:self.invalidate())
        self.inputs.bind('<<ListboxSelect>>',lambda _:self.invalidate())
        root.protocol('WM_DELETE_WINDOW',self.close)
        self.refresh()

    def guard(self,fn):
        try:
            return fn()
        except Exception as e:
            self.status.set(str(e)[:350])
            return None

    def holdout_used(self):
        return bool(self.project and self.project.dataset_id in self.project.meta['holdouts'])

    def refresh(self):
        host=inspect_host(self.root)
        self.host_label.configure(text=summary(host))
        self.extension.configure(text=advice(host))
        active=self.proc is not None
        training=active and self.op=='train'
        can_restore=bool(self.project and self.project.meta.get('config')
                         and not self.project.meta.get('latest') and not self.holdout_used())
        visible,hidden=('restore','reuse') if can_restore else ('reuse','restore')
        self.buttons[hidden].pack_forget()
        if not self.buttons[visible].winfo_manager():
            self.buttons[visible].pack(before=self.buttons['inspect'],side='left',fill='x',expand=True)
        trays=is_tray(self.project)
        self.group_title.configure(text='托盘 Tray' if trays else '人员 Person')
        for key,anchor,show in [('repair','inspect',trays),('worksheet','cpu',trays and can_restore)]:
            if not show:
                self.buttons[key].pack_forget()
            elif not self.buttons[key].winfo_manager():
                self.buttons[key].pack(before=self.buttons[anchor],side='left',fill='x',expand=True)
        if trays and not can_restore:
            self.buttons['reuse'].pack_forget()
        for key,b in self.buttons.items():
            state=(training if key in ('pause','stop') else not active)
            if key=='restore' and not can_restore:state=False
            if key=='readiness' and not (self.config and can_restore):state=False
            if key=='worksheet' and not (self.config and trays and can_restore):state=False
            if key=='reuse' and (not self.project or self.project.synthetic or self.project.meta.get('config')):state=False
            if key=='train' and (not self.config or self.holdout_used()):state=False
            b.configure(state='normal' if state else 'disabled')
        self.check_only=host['cpu']!='unverified' or host['low'] is not False or not host['python312']
        self.buttons['train'].configure(text='测试集已使用 / Holdout used' if self.holdout_used() else
                                         '检查训练条件 / Check training requirements' if self.check_only else
                                         '继续原运行 / Resume saved run' if self.run else
                                         '开始新训练 / Start new run')
        for i in range(5):
            enabled=not active or i==self.tabs.index('current')
            self.tabs.tab(i,state='normal' if enabled else 'disabled')

    def render_report(self):
        self.result.configure(state='normal')
        self.result.delete('1.0','end')
        if self.report:
            summary, details = self.report
            self.result.insert('end', summary + ('\n\n'+details if self.details.get() else ''))
            if self.details.get():
                self.result.yview(f'{summary.count(chr(10))+3}.0')
            else:
                self.result.yview_moveto(0)
        self.result.configure(state='disabled')

    def clear_report(self):
        self.report=None
        self.details.set(False)
        self.save_txt.configure(state='disabled')
        self.toggle.configure(state='disabled')
        self.render_report()

    def save_report(self):
        folder=filedialog.askdirectory(title='含字段和类别名，请选项目外的本地目录 / Includes labels. Save outside project.')
        if not folder:
            return
        path=Path(folder)
        check(not folder.startswith(('\\\\','//')) and not path.resolve().is_relative_to(self.project.path.resolve()),
              '请选择项目外的本地目录。','Choose a local folder outside this project.')
        previous=self.report
        expanded=self.details.get()
        self.load_report()
        if expanded and self.report and self.report[1]:
            self.details.set(True)
            self.render_report()
        check(previous==self.report and self.report and self.report[1],
              '报告已变化，请复核后再保存。','Report changed. Review before saving.')
        saved=export_text(path,'\n\n'.join(self.report)+'\n','MotriLoom-report')
        self.status.set('已保存 / Saved · '+saved.name)

    def load_report(self):
        self.clear_report()
        self.report=saved_report(self.project,self.run)
        if self.report:
            self.save_txt.configure(state='normal')
            self.toggle.configure(state='normal')
            self.render_report()
            self.status.set('已打开本地报告 / Saved report · '+self.run.name)
        else:
            from .report import execution_text
            self.report=(execution_text(self.project,self.run),'')
            self.render_report()
            self.status.set('训练完成，未评估。请先核对计划。 / Training complete. Review before evaluation.')

    def invalidate(self):
        if self.config:
            self.status.set('设置已更改，请重新核对并预览。 / Review changes before training.')
        self.clear_report()
        self.confirm.set(False)
        self.config=None
        self.run=None
        self.audit.configure(text='')
        self.buttons['train'].configure(state='disabled',text='开始新训练 / Start new run')
        self.buttons['worksheet'].configure(state='disabled')
        self.buttons['readiness'].configure(state='disabled')
        self.undo_mapping=None
        self.buttons['repair'].configure(text='修正映射 / Fix')

    def welcome(self):
        win=tk.Toplevel(self.root)
        win.title('首次使用 / Get started')
        win.transient(self.root)
        win.geometry(f'{min(700,self.root.winfo_width())}x{min(530,self.root.winfo_height())}')
        actions=ttk.Frame(win,padding=5)
        actions.pack(side='bottom',fill='x')
        for i in range(2):
            actions.columnconfigure(i,weight=1)
        scroll=ttk.Scrollbar(win)
        scroll.pack(side='right',fill='y')
        area=tk.Text(win,wrap='word',font=self.result.cget('font'),padx=12,pady=8,
                     fg=NAVY,bg='white',yscrollcommand=scroll.set,takefocus=True)
        area.pack(fill='both',expand=True)
        scroll.configure(command=area.yview)

        def update():
            info=inspect_host(self.root)
            self.host_label.configure(text=summary(info))
            area.configure(state='normal')
            area.delete('1.0','end')
            area.insert('end',summary(info)+'\n'+advice(info)+'\n\n'
                '收到 .mlplan？选「接收计划」，再选配套的 project.motriloom。只核对，不切换当前项目。\n'
                'Have a receipt? Choose Receive and its paired local project. No training.\n\n'
                '1  先预览，不训练 / Preview without training\n'
                '选「托盘练习」并指定本机保存位置。6 个虚构托盘，每个 24 条，间隔 100 ms。'
                '检查时间单位 ms 和可用时间 available_ms。一个信号值缺失，用掩码标记，不补标签。\n'
                'Choose a local folder. Six synthetic trays, 24 readings each. Check ms and availability. One missing signal is masked.\n\n'
                '2  核对计划 / Review the plan\n'
                '点「核对时间与分组」，再「核对设置」。用质量 g 和电压 V 区分两类物件，label 是目标。'
                '先按托盘分组，避免相邻窗口跨集合。确认预览只保存计划。\n'
                'Check clocks and settings. Use mass and voltage to classify label. Split by tray before windowing. Confirm saves the plan only.\n\n'
                '3  下次继续 / Return later\n'
                '选「继续项目」打开 project.motriloom，再点「复算计划」。复算检查原件和设置，'
                '不会生成模型或分数。交换包是另一项只读练习。\n'
                'Reopen project.motriloom and choose Resume plan. This rechecks files and settings, without fitting a model.')
            area.configure(state='disabled')
            area.yview_moveto(0)

        def leave(fn=None):
            win.destroy()
            self.buttons['welcome'].focus_set()
            if fn:
                self.guard(fn)

        def practice():
            folder=pick_folder('新建合成托盘项目 / Save synthetic tray project')
            if folder:
                self.show(tray_lesson(folder))
                self.status.set('144 条合成观测 · 核对 ms 与 available_ms，点「核对时间与分组」。 / Check ms and available_ms.')
                self.buttons['inspect'].focus_set()

        def incoming():
            from .receive_ui import inbox
            inbox(self.root)

        for i,(title,fn) in enumerate([('托盘练习 / New lesson',lambda:leave(practice)),
                                       ('继续项目 / Reopen',lambda:leave(self.reopen)),
                                       ('重新检测 / Refresh',update),('返回 / Back',leave),
                                       ('接收计划 / Receive',lambda:leave(incoming))]):
            b=ttk.Button(actions,text=title,command=fn,style='TButton' if i else 'Accent.TButton')
            b.grid(row=i//2,column=i%2,columnspan=2 if i==4 else 1,sticky='ew',padx=2,pady=2)
            if not i:b.focus_set()
            b.bind('<Return>',lambda event,button=b:button.invoke())
        win.bind('<Escape>',lambda _:leave())
        area.bind('<Tab>',lambda e:(e.widget.tk_focusNext().focus_set(),'break')[1])
        win.protocol('WM_DELETE_WINDOW',leave)
        update()
        win.grab_set()

    def demo(self):
        parent=pick_folder('选择保存位置 / Save lesson')
        if parent:self.show(Project.create(parent,new_id('Lesson'),True,media=False))

    def load(self):
        file=filedialog.askopenfilename(title='导入本地表格 / Import a table',
            filetypes=[('Records','*.csv *.tsv *.jsonl *.ndjson'),('All files','*')])
        if not file:return
        if Path(file).suffix.lower() not in ('.csv','.tsv','.jsonl','.ndjson'):
            self.status.set(NOTICE)
            return
        parent=pick_folder('选择项目位置 / Save project')
        if parent:self.show(imported(parent,[file]))

    def clock_lesson(self):
        from .demo import write_pair_lesson, PAIR_INPUTS, PAIR_TARGET, PAIR_FEATURE
        parent=pick_folder('保存双表练习和空白模板 / Save lesson and blank templates')
        if not parent:
            return
        check(not str(parent).startswith(('\\\\','//')) and not parent.is_symlink() and
              not parent.is_junction() and parent.is_dir(),
              '请选择本地目录。','Select a local directory.')
        if self.project:
            check(not parent.resolve().is_relative_to(self.project.path),
                  '请保存在当前项目目录以外。','Save outside the current project.')
        folder=parent/new_id('Clock')
        files=write_pair_lesson(folder)
        p=imported(folder,files)
        self.show(p,files[0].name)
        self.banner.configure(text='合成双表 / Synthetic · '+folder.name+' · Read-me.txt')
        self.task.current(1)
        self.target.set(PAIR_TARGET)
        self.window.set('4')
        self.stride.set('1')
        for box, table, inputs in [(self.inputs,files[0],PAIR_INPUTS),
                                   (self.aux_inputs,files[1],(PAIR_FEATURE,))]:
            for i,name in enumerate(p.table(table.name).fields):
                if name in inputs:
                    box.selection_set(i)
        self.status.set('两表都选 available_ms。120 ms 收到，160 ms 才可用。空白模板在 Blank。 / Use available_ms on both tables. Ready at 160 ms.')

    def pair(self):
        files=[]
        for title in ('1 主表 / Primary observations','2 视觉特征表 / Visual features'):
            f=filedialog.askopenfilename(title=title,filetypes=[('Records','*.csv *.tsv *.jsonl *.ndjson')])
            if not f:return
            files.append(Path(f))
        parent=pick_folder('保存项目 / Save project')
        if parent:
            p=imported(parent,files)
            self.show(p,files[0].name)

    def reopen(self,*,draft=False):
        f=filedialog.askopenfilename(filetypes=[('MotriLoom','*.motriloom')])
        if f:self.show(Project(f),draft=draft)

    def reuse(self):
        from .core_local import mapping_proposal
        p=self.project
        check(p and not p.meta.get('config') and not p.synthetic,
              '请先导入新表。','Import fresh tables.')
        f=filedialog.askopenfilename(title='选择已确认的旧项目 / Choose a reviewed project',
                                     filetypes=[('MotriLoom','*.motriloom')])
        if not f:return
        proposal,text=mapping_proposal(p,Project(f))
        if not messagebox.askyesno('应用建议？ / Apply suggestions?',text,default='no',parent=self.root):
            return
        check_current(p)
        self.show(p,proposal=proposal)
        self.status.set('已填入建议，尚未保存。请重新核对。 / Suggestions only. Review again before saving.')

    def show(self,p,primary_name=None,*,draft=False,proposal=None):
        check(not p.media and all(not n.lower().endswith('.xlsx') for n in p.tables),NOTICE,'Core accepts table-only projects.')
        if draft:
            c, report=restore_draft(p)
        else:
            c=proposal or current_config(p)
        if not proposal and not p.meta.get('config') and not p.synthetic and len(p.tables)==2:
            first=primary_name or p.tables[0]
            second=next(n for n in p.tables if n!=first)
            c.update(primary=p.mapping(first),secondary=p.mapping(second,True),target='')
            if primary_name:
                p.meta['files'].sort(key=lambda entry:entry['name']!=first)
                p.save()
        m=c['primary']
        tab=p.table(m['file'])
        self.invalidate()
        self.project=p
        self.refresh()
        self.audit.configure(text='')
        self.base=c
        self.banner.configure(text=('合成教学 / SYNTHETIC' if p.synthetic else '来源未核实 / Unverified')+'    ·    '+p.path.name)
        from .tables import suggest
        self.primary_title.configure(text=m['file']+' · 同一时钟与单位 / Same clock and unit · 空白为未知 / Blank = unknown')
        self.preview.pack_forget()
        self.aux_box.pack_forget()
        self.aux_inputs.pack_forget()
        aux=c['secondary']
        for role,widgets in [(m,self.fields),(aux,self.aux_fields)]:
            if not role:continue
            names=p.table(role['file']).fields
            for key,w in widgets.items():
                w.configure(values=['','s','ms','µs','ns','ISO 8601'] if key=='time_unit' else ['']+names)
                # Legacy saved mappings without a visibility key mean capture-only.
                fresh = not p.meta.get('config') and not draft
                w.set(role.get(key,suggest(names,'visible') if key=='visible' and fresh else ''))
        if aux:
            self.aux_box.configure(text='视觉 / Visual · '+aux['file'])
            self.aux_box.pack(fill='x',before=self.clock_actions)
            self.aux_inputs.delete(0,'end')
            for f in p.table(aux['file']).fields:
                self.aux_inputs.insert('end','视觉 / Visual · '+f)
                if f in aux['features']:self.aux_inputs.selection_set('end')
            self.aux_inputs.pack(fill='x',before=self.accept)
        else:self.preview.pack(fill='x',before=self.clock_actions)
        self.trial=(c['epochs'],c['budget_seconds'])
        self.window.set(str(c['window']))
        self.stride.set(str(c['stride']))
        self.task.current(int(c['task']=='forecast'))
        self.target.configure(values=tab.fields)
        self.target.set(c['target'])
        self.inputs.delete(0,'end')
        for f in tab.fields:
            self.inputs.insert('end',f)
            if f in m['features']:self.inputs.selection_set('end')
        self.status.set(f"{tab.name}    ·    {len(tab.rows)} 条观测 / observations    ·    {len(tab.fields)} 列 / columns")
        self.tabs.select(1)
        self.draw(tab,m['features'])
        if draft:
            n=report['window_review']['counts']
            self.banner.configure(text=self.banner.cget('text')+' · 草稿 / Draft')
            self.status.set(f"草稿 Draft · 窗口 {c['window']} · 步长 {c['stride']} · 窗口 Train/Val/Test {n['train']} / {n['validation']} / {n['test']} · 请重新核对。训练会新建运行。 / Review before starting a new run.")
        elif p.meta.get('latest'):
            self.run=p.run()
            self.audit.configure(text=f"原运行 / Saved run · {self.run.name} · {c['target']}\n"
                                      f"窗口 Window {c['window']} · 步长 Stride {c['stride']} · Seed {c['seed']}")
            self.config=c
            state=phase(self.run,False)
            self.tabs.select(4 if state=='finished' else 3)
            self.status.set(recovery_text(self.run,state))
            self.refresh()
            if state=='finished':self.load_report()
            elif (self.run/'state.json').exists():
                from .report import execution_text
                execution_text(p,self.run)
                history=read_json(self.run/'state.json')['history']
                self.audit.configure(text=self.audit.cget('text')+f" · 已保存 Committed {len(history)}/{c['epochs']} · {history[-1]['elapsed']:.3g}/{c['budget_seconds']} s")
            if has_draft(p):
                self.status.set(self.status.get()+' · 可在导入页检查草稿 / Check draft in Import')

        if not p.meta['latest'] and p.meta.get('config') and not self.holdout_used():
            self.status.set('上次已保存设置。点「复算计划」核对后继续，或检查时间再修改。 / Resume plan or edit after checking clocks.')
        if draft and self.holdout_used():
            self.status.set('预览草稿 · 测试集已使用。请用新独立组另建项目。 / Draft only. Holdout used. Use fresh groups.')
        if not p.meta.get('latest') or draft:
            warning=self.unselected_clocks()
            if warning:
                self.status.set(warning+' · '+self.status.get())
            if not p.meta.get('config'):
                hints=[]
                for title,role in [('主表 Primary',m),('视觉 Visual',aux)]:
                    if role:
                        names=p.table(role['file']).fields
                        choices=candidates(names,'time')
                        if len(choices)>1:
                            hints.append(title+' · 多个采集候选，请选择 / Choose capture · '+', '.join(f[:30] for f in choices[:3]))
                        elif not role.get('time_unit'):
                            hints.append(title+' · 单位未知，请查原始说明 / Verify clock unit')
                        elif choices:
                            hints.append(title+' · 依表头建议，请确认 / Check header suggestion · '+choices[0][:30]+' → '+role['time_unit'])
                if hints:
                    self.status.set(' | '.join(hints)+' · '+self.status.get())

    def unselected_clocks(self):
        warnings=[]
        for role,m in zip(('主表 Primary','视觉 Visual'),self.mapping()):
            if not m or clock_basis(m)!='capture_only':
                continue
            fields=candidates(self.project.table(m['file']).fields,'visible')
            if fields:
                names=', '.join(f[:36] for f in fields[:3])
                if len(fields)>3:
                    names+=' …'
                warnings.append(f'{role} · {names}')
        if not warnings:
            return ''
        return '未选可用时间 / Unused ready columns · '+' | '.join(warnings)

    def draw(self,tab,features):
        self.preview.delete('all')
        if not features:
            self.preview.create_text(12,25,anchor='w',text='请在下一步选择输入列 / Select inputs in Task',fill=NAVY)
            return
        from .common import number
        values=[number(r.get(features[0])) for r in tab.rows[:100]]
        valid=[v for v in values if v is not None]
        if not valid:return
        lo,hi=min(valid),max(valid)
        self.preview.create_text(10,11,anchor='w',text=features[0]+'   ·   first '+str(len(values)),fill=NAVY)
        prev=None
        for i,v in enumerate(values):
            if v is None:
                prev=None
                continue
            pt=(12+i*4.9,76-49*(v-lo)/(hi-lo or 1))
            if prev:self.preview.create_line(*prev,*pt,width=2,fill='#078566')
            prev=pt

    def mapping(self):
        check(self.project,'请先导入表格。','Import a table first.')
        def selected(role, widgets):
            return {**role, **{k:w.get() for k,w in widgets.items()}} if role else None
        return (selected(self.base['primary'], self.fields),
                selected(self.base['secondary'], self.aux_fields))

    def check_lesson(self):
        if not is_tray(self.project):
            return
        key=wrong_field({k:w.get() for k,w in self.fields.items()})
        if key:
            self.invalidate()
            self.tabs.select(1)
            self.fields[key].focus_set()
            value=FIELDS[key] or '空白 / blank'
            raise Problem(f'{WHY[key]} 请选择 {value}，或点「修正映射」。','Choose '+value+' or Fix.')

    def fix_fields(self):
        if not is_tray(self.project):
            return
        current={k:w.get() for k,w in self.fields.items()}
        previous=self.undo_mapping
        key=wrong_field(current)
        if not key and not previous:
            self.status.set('练习映射已正确，点「核对时间与分组」。 / Mapping correct. Check clocks.')
            return
        self.invalidate()
        for k,value in (previous or FIELDS).items():
            self.fields[k].set(value)
        if previous:
            self.status.set('已撤销，原件未改。 / Undone. Original files unchanged.')
            self.fields[wrong_field(previous)].focus_set()
        else:
            self.undo_mapping=current
            self.buttons['repair'].configure(text='撤销修正 / Undo')
            self.status.set('已恢复练习映射，未保存。可撤销或核对时间。 / Unsaved. Undo or check clocks.')
            self.buttons['inspect'].focus_set()

    def lesson_sheet(self):
        project=self.project
        def current():
            check(self.project is project and self.config,'请先复算计划。','Resume the saved plan first.')
            return worksheet(project,self.selection())
        text=current()
        win=tk.Toplevel(self.root)
        win.title('练习总结 · 未训练 / Worksheet · No training')
        win.transient(self.root)
        win.geometry(f'{min(760,self.root.winfo_width())}x{min(600,self.root.winfo_height())}')
        tools=ttk.Frame(win,padding=5)
        tools.pack(side='bottom',fill='x')
        note=ttk.Label(win,text='选择项目外的目录。用文本编辑器打开 TXT 打印。 / Print the TXT locally.',
                       wraplength=max(260,self.root.winfo_width()-40))
        note.pack(side='bottom',anchor='w',padx=8)
        scroll=ttk.Scrollbar(win)
        scroll.pack(side='right',fill='y')
        body=tk.Text(win,wrap='word',font=self.result.cget('font'),padx=10,pady=6,bg='white',fg=NAVY,
                     yscrollcommand=scroll.set,takefocus=True)
        scroll.configure(command=body.yview)
        body.pack(fill='both',expand=True)
        body.insert('1.0',text)
        body.configure(state='disabled')
        def act(save):
            note.configure(text='')
            try:
                chosen=(filedialog.askdirectory(parent=win,mustexist=True) if save else
                        filedialog.askopenfilename(parent=win,filetypes=[('TXT','*.txt')]))
                if not chosen:
                    note.configure(text='已取消，未写入。 / Cancelled. No changes.')
                    return
                path=Path(chosen)
                check(text==current(),'设置已变化，请重开。','Settings changed. Reopen.')
                if save:
                    check(not path.resolve().is_relative_to(project.path.resolve()),
                          '请另选项目外的目录。','Choose a folder outside the project.')
                    dest=export_text(path,text,'MotriLoom-worksheet')
                    note.configure(text='已保存 / Saved · '+dest.name)
                else:
                    note.configure(text=verify_text(path,text))
            except Problem as exc:
                note.configure(text=str(exc))
            except (OSError,ValueError,KeyError,TypeError):
                note.configure(text='无法核验，请重开原项目并检查文件。 / Check files and reopen.')
        def close():
            win.destroy()
            self.buttons['worksheet'].focus_set()
        for name,fn in [('导出 TXT / Save',lambda:act(True)),('核验 TXT / Verify',lambda:act(False)),('返回 / Back',close)]:
            b=ttk.Button(tools,text=name,command=fn)
            b.pack(side='left',expand=True,fill='x')
            b.bind('<Return>',lambda e,button=b:button.invoke())
        body.bind('<Tab>',lambda e:(body.tk_focusNext().focus_set(),'break')[1])
        win.bind('<Escape>',lambda e:close())
        win.protocol('WM_DELETE_WINDOW',close)
        win.grab_set()
        body.focus_set()

    def inspect(self):
        self.check_lesson()
        report = review_clocks(self.project, *self.mapping())
        def rate(profile):
            hz = profile['hz']
            return f'{hz} Hz' if hz is not None else '频率未知 / Hz unknown'
        q = report['primary']
        text = f"主表 Primary {rate(q)} · {q['groups']} 序列 / sequences · {q['gaps']} 处间断 / gaps"
        if 'secondary' in report:
            text += f" · 视觉 Visual {rate(report['secondary'])} · 共同序列 Shared {report['shared']}"
            if report['primary_only'] or report['visual_only']:
                text += f" · 仅主表 / 仅视觉 Unpaired P/V {report['primary_only']} / {report['visual_only']}"
        modes={clock_basis(m) for m in self.mapping() if m}
        if 'capture_only' in modes:
            text+=' · 未映射可用时间，仅作离线配对 / Capture only'
        elif 'receipt_proxy' in modes:
            text+=' · 接收时必须已完成处理 / Receipt must equal readiness'
        warning=self.unselected_clocks()
        if warning:
            text=warning+' · '+text
        self.status.set(text+' · 第 3 步选择输入和目标，再点「核对设置」。 / Select inputs and target, then Check settings.')
        self.tabs.select(2)
        if self.project.synthetic and self.project.tables==[LESSON]:
            self.status.set(text+' · 核对设置：每个托盘只进一个集合。 / Check settings. Keep each tray in one split.')
            self.buttons['checklist'].focus_set()

    def selection(self,*,compare=False):
        if not compare:self.check_lesson()
        m,aux=self.mapping()
        m['features']=[self.inputs.get(i) for i in self.inputs.curselection()]
        c={**self.base,'primary':m,'target':self.target.get(),'task':['classification','forecast'][self.task.current()],
           'group':'person' if m['person'] else 'session','confirmed':True,'model':'linear','device':'cpu'}
        if c['secondary']:
            names=self.project.table(aux['file']).fields
            aux['features']=[names[i] for i in self.aux_inputs.curselection()]
            c['secondary']=aux
        for key,field in [('window',self.window),('stride',self.stride)]:
            value=field.get().strip()
            if compare and not (1<=len(value)<=3 and value.isascii() and value.isdecimal()):
                c[key]=None
                continue
            check(1<=len(value)<=3 and value.isascii() and value.isdecimal() and 1<=int(value)<=256,
                  '窗口和步长请填 1–256 的整数。','Use whole numbers from 1 to 256 for window and stride.')
            c[key]=int(value)
        c['epochs'],c['budget_seconds']=self.trial
        return c

    def plan(self):
        from .checklist import teaching_plan
        check(self.project,'请先导入。','Import a table first.')
        c=self.selection()
        text=teaching_plan(self.project,c)
        win=tk.Toplevel(self.root)
        win.title('建议与预算 / Plan')
        win.transient(self.root)
        win.geometry(f'{min(750,self.root.winfo_width())}x{min(580,self.root.winfo_height())}')
        tools=ttk.Frame(win,padding=6)
        tools.pack(side='bottom',fill='x')
        fields=[]
        for label,value in zip(('轮 Epochs','秒 Seconds'),self.trial):
            ttk.Label(tools,text=label).pack(side='left')
            box=ttk.Entry(tools,width=5)
            box.insert(0,str(value))
            box.pack(side='left',padx=3)
            fields.append(box)
        note=ttk.Label(win,text='只改预算，仍需核对设置。 / Review again after edits.')
        note.pack(side='bottom')
        def apply():
            values=[box.get().strip() for box in fields]
            if not all(v.isascii() and v.isdecimal() and len(v)<=4 and 1<=int(v)<=limit
                       for v,limit in zip(values,(300,3600))):
                note.configure(text='轮 Epochs 1–300 · 秒 Seconds 1–3600')
                return
            self.trial=tuple(map(int,values))
            self.invalidate()
            win.destroy()
            self.status.set(f'已选 {self.trial[0]} 轮 / epochs · {self.trial[1]} 秒 / s · 请核对设置 / Check settings')
        ttk.Button(tools,text='应用预算 / Apply',command=apply).pack(side='right')
        ttk.Button(tools,text='返回 / Back',command=win.destroy).pack(side='right')
        area=tk.Text(win,wrap='word',width=20,height=6,bg='white',fg=NAVY,relief='flat',padx=10,pady=8)
        scroll=ttk.Scrollbar(win,command=area.yview)
        area.configure(yscrollcommand=scroll.set)
        scroll.pack(side='right',fill='y')
        area.pack(fill='both',expand=True)
        area.insert('1.0',text)
        area.configure(state='disabled')
        win.grab_set()

    def explain(self,resume=False):
        from .core_local import resume_preview
        project=self.project
        if resume:
            from .plan_pass import changes
            saved=project.meta['config']
            diff=changes(saved,self.selection(compare=True))
            self.invalidate()
            if diff:
                resume_preview(project,saved)
                if not messagebox.askyesno('撤销未保存的修改 / Undo edits',
                        '\n'.join(diff)+'\n原计划仍在。撤销以上修改并复算？\nRestore saved settings and review?',
                        parent=self.root,default='no'):
                    self.status.set('保留修改，当前设置未确认。 / Edits kept. Review required.')
                    return
                self.show(project)
        c=self.selection()
        if resume:
            r=resume_preview(project,c)
        else:
            check_current(project)
            _,r=inspect_project(project,c)
        text=checklist(project,c,r)
        issues=r['window_review']['issues']
        win=tk.Toplevel(self.root)
        win.title('复算已存计划 / Resume plan' if resume else '训练前核对 / Check settings')
        win.transient(self.root)
        win.geometry(f'{min(750,self.root.winfo_width())}x{min(580,self.root.winfo_height())}')
        tools=ttk.Frame(win,padding=8)
        tools.pack(side='bottom',fill='x')
        note=ttk.Label(win,text='检查列名后再保存到本机。 / Check column names before saving locally.',wraplength=500)
        note.pack(side='bottom',anchor='w',padx=10)
        area=tk.Text(win,wrap='word',width=20,height=6,bg='white',fg=NAVY,relief='flat',
                     font=self.result.cget('font'),padx=14,pady=8,spacing3=3)
        scroll=ttk.Scrollbar(win,command=area.yview)
        area.configure(yscrollcommand=scroll.set)
        scroll.pack(side='right',fill='y')
        area.pack(fill='both',expand=True)
        area.insert('1.0',text)
        area.configure(state='disabled')
        def export():
            folder=filedialog.askdirectory(parent=win,title='保存在本机 / Save locally',mustexist=True)
            if folder:
                try:
                    if resume:
                        resume_preview(project,c)
                    else:
                        check_current(project)
                    check(not Path(folder).resolve().is_relative_to(project.raw.resolve()),
                          '请把清单保存在原件目录之外。','Save outside the raw folder.')
                    saved=export_text(Path(folder),text)
                    note.configure(text='已保存 / Saved · '+saved.name)
                except Problem as exc:
                    note.configure(text=str(exc))
                except (ValueError,OSError):
                    note.configure(text='无法保存，请选择可写的本地目录。 / Choose a writable local folder.')
        def accept():
            check(self.project is project and self.selection()==c,
                  '选择已变化，请重新核对。','Selection changed. Check again.')
            self.confirm.set(True)
            self.review(r.get('replay'),resume=resume)
        def finish():
            win.destroy()
            self.guard(accept)
        ttk.Button(tools,text='返回修改 / Back',command=win.destroy).pack(side='left')
        ttk.Button(tools,text='保存清单 / Save TXT',command=export).pack(side='left',padx=4)
        ttk.Button(tools,text='继续到训练页 / Continue' if resume else '确认并预览 / Confirm',command=finish,style='Accent.TButton',
                   state='disabled' if issues else 'normal').pack(side='right')
        win.update_idletasks()
        self.status.set(WINDOW_HINTS[issues[0]] if issues else trace_notice(r) or
                        '请核对目标、输入单位和分组，再确认预览。 / Check the target, units and groups before confirming.')
        win.grab_set()
        area.focus_set()

    def review(self,expected_replay=None,*,resume=False):
        check(self.confirm.get(),'请核对并勾选确认。','Confirm the field mapping.')
        try:
            c=self.selection()
            warning=self.unselected_clocks()
            if warning and not messagebox.askyesno('核对可用时间 / Check readiness',
                    warning+'\n请选择特征处理完成时刻。留空会按采集配对，可能提前使用尚未完成的特征。'
                    '\n选“否”返回修改。仍要仅按采集时间离线配对吗？'
                    '\nChoose when processing finished. Capture time may include unfinished features.'
                    '\nSelect No to edit. Continue with offline capture-only pairing?',
                    default='no',parent=self.root):
                self.invalidate()
                self.tabs.select(1)
                self.status.set(warning+' · 请选择实际处理完成时间。 / Choose when processing finished.')
                return
            if any(m and clock_basis(m)=='receipt_proxy' for m in (c['primary'],c['secondary'])):
                if not messagebox.askyesno('核对接收时间 / Verify receipt',
                        '请先确认特征在接收时已经可用，之后没有解码或处理延迟。是否有记录可确认？\n'
                        'Do your records confirm that no processing was needed after receipt?',
                        default='no',parent=self.root):
                    self.invalidate()
                    self.tabs.select(1)
                    self.status.set('选实际可用时间，未知时取消映射，仅作离线配对。 / Choose readiness or clear for offline pairing.')
                    return
            if self.project.meta['latest']:
                check_current(self.project)
            if self.holdout_used() and (self.project.path/DRAFT_FILE).exists():
                if not messagebox.askyesno('保留原报告 / Preserve report',
                        '已有一份预览草稿。仅替换草稿，保留原运行和报告。继续吗？\n'
                        'Replace the draft only? The saved run and report stay unchanged.',
                        default='no',parent=self.root):
                    self.invalidate()
                    self.status.set('已保留原草稿。 / Existing draft kept.')
                    return
            if resume:
                from .core_local import resume_preview
                r=resume_preview(self.project,c)
                check(expected_replay==r.get('replay'),'处理结果已变。','Preprocessing changed.')
            else:
                prior=self.project.meta.get('config')
                if prior and not self.project.meta['latest'] and prior!=c:
                    from .plan_pass import changes
                    if not messagebox.askyesno('替换已存计划？ / Replace saved plan?',
                            '\n'.join(changes(prior,c))+'\n旧交接单将失效。选否可在第 2 步复算原计划。\nReplace? Previous receipts will no longer match.',
                            default='no',parent=self.root):
                        self.invalidate()
                        self.status.set('原计划已保留。 / Saved plan kept.')
                        return
                r=save_review(self.project,c,expected_replay)
        except Exception:
            self.invalidate()
            raise
        filename=DRAFT_FILE if self.project.meta['latest'] else 'split-review.json'
        if self.project.meta['latest']:
            self.banner.configure(text=self.banner.cget('text').removesuffix(' · 草稿 / Draft')+' · 草稿 / Draft')
        plan=r['window_review']
        n=plan['counts']
        totals=f"{n['train']} / {n['validation']} / {n['test']}"
        if plan['issues']:
            self.invalidate()
            reason=plan['issues'][0]
            hint=WINDOW_HINTS[reason]
            if reason=='missing_input':
                column=r['inputs'][plan['missing_training_inputs'][0]]
                hint+=f" {column['stream']} · {column['field'][:40]}"
            if reason=='empty' and (plan['cross_gap'] or plan['dropped_targets']):
                hint+=f" 跨间断 Gaps {plan['cross_gap']} · 缺目标 No target {plan['dropped_targets']}"
            self.status.set(f"训练/验证/测试 Train/Val/Test {totals} · "+hint)
            self.tabs.select(2)
            return
        late=r['visibility']['late']
        unknown=r['visibility']['unknown']
        notice=trace_notice(r)
        self.audit.configure(text=(notice+'\n' if notice else '')+
                             f"主表 / 视觉 Primary / Visual · 迟到 Late {late['primary']} / {late['secondary']} · 未知 Unknown {unknown['primary']} / {unknown['secondary']}\n"
                             f"split-v1 · {c['group']} · {r['groups']} 独立组 / groups · 先分组再开窗。外部划分须逐组核对。\n"
                             f"窗口数 Train/Val/Test {totals} · 窗口 {c['window']} · 步长 {c['stride']} · {filename}")
        self.clear_report()
        self.config=c
        self.run=None
        self.refresh()
        s=r['split_sequences']
        self.status.set(delivery_notice(r)+f" 训练 / 验证 / 测试  {s['train']} / {s['validation']} / {s['test']} 条序列   ·   {r['matched']} 条视觉匹配   ·   未查询 Unqueried {r['unqueried']} / {r['secondary_rows']}   ·   缺失 {r['missing']}   ·   迟到 Late {r['late']} · 未知 Unknown {r['unknown_visibility']} · 不证明实时性")
        if self.holdout_used():
            self.status.set('已保存替代草稿，原报告未改。测试集已使用，请用新的独立组另建项目。 / Draft saved. Holdout used. Start a new project with fresh groups.')
        if self.project.synthetic and self.project.tables==[LESSON] and not self.project.meta['latest']:
            self.status.set(f'计划已保存，未训练 · 窗口 {totals} · 下次打开 project.motriloom 复算。 / Plan saved. No training started.')
        if resume:
            self.status.set(f"复算一致 · 尚未启动 / Verified · Not started · {c['epochs']} 轮 / epochs · "
                            f"{c['budget_seconds']} s · Seed {c['seed']} · {c['model']} · CPU")
        self.tabs.select(3)
        if is_tray(self.project) and not self.project.meta.get('latest'):
            self.buttons['worksheet'].focus_set()

    def exchange(self):
        from .exchange import report,review_file
        win=tk.Toplevel(self.root)
        win.title('融训 · 只读交换 / Review · MotriLoom v1 + Kinet 0.10')
        win.geometry(f'{min(840,win.winfo_screenwidth()-48)}x{min(580,win.winfo_screenheight()-90)}')
        ttk.Label(win,text='外部文件请粘贴独立摘要 / External files require a trusted SHA-256').pack(anchor='w')
        pin=ttk.Entry(win)
        pin.pack(fill='x',padx=8,pady=4)
        ttk.Label(win,text='外部选 .mlpair 或 manifest.json（同目录放 decisions.csv） / External source').pack(anchor='w')
        bar=ttk.Frame(win)
        bar.pack(fill='x')
        scroll=ttk.Scrollbar(win)
        scroll.pack(side='right',fill='y')
        body=tk.Text(win,wrap='char',padx=10,pady=8,state='disabled',yscrollcommand=scroll.set)
        scroll.configure(command=body.yview)
        body.pack(fill='both',expand=True)

        def show(text):
            body.configure(state='normal')
            body.delete('1.0','end')
            body.insert('1.0',text)
            body.configure(state='disabled')

        selected=None

        def reset_selection():
            nonlocal selected
            selected=None
            for button in actions:
                button.configure(state='disabled')
            show('')

        def choose(profile, lesson=None):
            nonlocal selected
            reset_selection()
            if lesson is not None:
                from .kinet_exchange import LESSON_PINS
                path=ROOT/'lessons'/lesson/'manifest.json'
                expected=LESSON_PINS[lesson]
            elif profile == 'kinet':
                path=filedialog.askopenfilename(parent=win,title='Kinet 0.10 · manifest.json',
                                                filetypes=[('Kinet','manifest.json')])
            else:
                path=filedialog.askopenfilename(parent=win,title='选择合成交换包 / Select synthetic package',
                                                filetypes=[('MotriLoom v1','*.mlpair')])
            if path:
                try:
                    source=(Path(path),profile,expected if lesson else pin.get().strip())
                    show(report(*source))
                    selected=source
                    for button in actions:
                        button.configure(state='normal')
                except Problem as exc:
                    show(str(exc))
                except OSError:
                    show('无法读取，请核对本地文件权限。 / Check local file permissions.')

        value=win.exchange_pin=tk.StringVar(win)
        pin.configure(textvariable=value)
        value.trace_add('write',lambda *_:reset_selection() if selected else None)
        for key,label in [('climate','温湿度 / Climate'),('sorting','质量与宽度 / Sorting')]:
            ttk.Button(bar,text=label,command=lambda k=key:choose(k)).pack(side='left',expand=True,fill='x')

        def examples():
            from .exchange_examples import generate,PINS
            parent=pick_folder('新建练习目录 / New synthetic exercise folder')
            if parent:
                reset_selection()
                folder=parent/new_id('Synthetic')
                try:
                    generate(folder)
                    show(f'练习包 / Examples · {folder}\\n'
                         '复制对应行的摘要到上方，选择同名文件。仅用于内置练习。\\n'
                         'Copy the matching digest above and choose the file. Built-in examples only.\\n'+
                         '\\n'.join(k+'.mlpair  '+v for k,v in PINS.items()))
                except (OSError,ValueError):
                    show('练习包创建失败，请检查路径和版本。 / Check folder and version.')

        ttk.Button(bar,text='生成练习 / Examples',command=examples).pack(side='left',expand=True,fill='x')

        ttk.Button(bar,text='Kinet 0.10',command=lambda:choose('kinet')).pack(side='left',expand=True,fill='x')

        practice=tk.Frame(win)
        practice.pack(before=win.winfo_children()[0],fill='x',padx=6,pady=3)
        ttk.Label(practice,text='免粘贴 · 内置合成 / Built-in').pack(side='left')
        for name,label in [('cart','小车 / Cart'),('expired','过期 / Expired')]:
            ttk.Button(practice,text=label,command=lambda k=name:choose('kinet',k)).pack(
                side='left',expand=True,fill='x')

        def audit(create):
            source=selected
            if not source:
                return
            opts=dict(parent=win,filetypes=[('Review','*.mlreview')])
            if create:
                dest=filedialog.asksaveasfilename(**opts,defaultextension='.mlreview',
                                                 title='另存清单，使用新文件名 / Save to new file')
            else:
                dest=filedialog.askopenfilename(**opts,title='选择清单与当前原件复算 / Verify against current source')
            if not dest or source!=selected:
                return
            try:
                result=review_file(*source,Path(dest),create=create)
                show(result+'\n'+report(*source))
            except (Problem,OSError) as exc:
                reset_selection()
                show(str(exc) if isinstance(exc,Problem) else '无法读写，请检查路径与权限。 / Check file access.')

        tools=ttk.Frame(win)
        tools.pack(before=scroll,fill='x')
        actions=[]
        for label,save in [('另存决策清单 / Save review',True),('复算清单 / Verify review',False)]:
            button=ttk.Button(tools,text=label,state='disabled',command=lambda create=save:audit(create))
            button.pack(side='left',expand=True,fill='x')
            actions.append(button)

    def handoff(self):
        from .handoff import review, render, sdk_text, snapshot, AGES, FIELDS
        selected=filedialog.askopenfilename(title='Kinet 0.8.0 · 选择双表之一、核验记录或 SDK ZIP / CSV, review or SDK',
                                            filetypes=[('Kinet', '*.csv *.kinet-preview *.zip')])
        if not selected:
            return
        path=Path(selected)
        sdk=path.suffix.lower()=='.zip'
        result=None if sdk else review(path)
        initial=sdk_text(path) if sdk else render(result)
        win=tk.Toplevel(self.root)
        win.title('Kinet 0.8.0 · 只读核验 / Read-only review')
        win.geometry(f'{min(920,win.winfo_screenwidth()-50)}x{min(660,win.winfo_screenheight()-90)}')
        bar=ttk.Frame(win)
        bar.pack(fill='x')
        status=tk.StringVar(win,value='不会改动当前项目 / Current project unchanged')
        ttk.Label(win,textvariable=status,wraplength=510).pack(side='bottom',fill='x')
        scroll=ttk.Scrollbar(win)
        scroll.pack(side='right',fill='y')
        body=tk.Text(win,wrap='char',padx=12,pady=10,yscrollcommand=scroll.set,fg=NAVY)
        scroll.configure(command=body.yview)
        body.pack(fill='both',expand=True)

        def show(text):
            body.configure(state='normal')
            body.delete('1.0','end')
            body.insert('1.0',text)
            body.configure(state='disabled')

        show(initial)
        if sdk:
            return
        ttk.Label(bar,text='最大年龄 / ms').pack(side='left')
        age=ttk.Combobox(bar,values=AGES,width=5,state='readonly')
        field=ttk.Combobox(bar,values=FIELDS,width=15,state='readonly')
        for widget,value in ((age,result[1]),(field,result[2])):
            widget.set(value)
            widget.pack(side='left',padx=4)

        def refresh(event=None):
            try:
                show(render(review(path,int(age.get()),field.get())))
                status.set('已复算，另存可保留当前选择 / Recomputed. Save to keep these settings.')
            except (ValueError,OSError) as exc:
                show('')
                status.set(str(exc))

        def keep():
            parent=pick_folder('新建独立核验副本 / New review copy')
            if parent:
                try:
                    dest=snapshot(path,parent,int(age.get()),field.get())
                    status.set('用 Kinet 核验重开 / Reopen via Kinet: '+str(dest))
                except (ValueError,OSError) as exc:
                    show('')
                    status.set(str(exc))

        for widget in (age,field):
            widget.bind('<<ComboboxSelected>>',refresh)
        ttk.Button(bar,text='另存核验副本 / Save copy',command=keep).pack(side='left')

    def components(self):
        self.status.set(NOTICE+'  '+self.extension.cget('text'))

    def readiness(self):
        from .readiness import review_snapshot
        from .plan_pass import exchange
        project=self.project
        selection=self.selection()
        text,expected=review_snapshot(project,selection,self.root)
        win=tk.Toplevel(self.root)
        win.title('训练前审核 / Before training')
        win.transient(self.root)
        win.geometry(f'{min(740,self.root.winfo_width())}x{min(580,self.root.winfo_height())}')
        actions=ttk.Frame(win,padding=5)
        actions.pack(side='bottom',fill='x')
        notice=ttk.Label(win,text='交接单仅含摘要。另需原项目副本。 / Fingerprints only. Keep project separately.',
                         wraplength=max(260,self.root.winfo_width()-40))
        notice.pack(side='bottom',fill='x',padx=6)
        def transfer(save):
            try:
                opts=dict(parent=win,filetypes=[('Plan','*.mlplan')])
                path=(filedialog.asksaveasfilename(**opts,defaultextension='.mlplan') if save
                      else filedialog.askopenfilename(**opts))
                if not path:
                    notice.configure(text='已取消 / Cancelled')
                    return
                check(self.project is project and self.config,'请重新审核。','Recheck the plan.')
                if not save:
                    receiver.start(Path(path))
                    return
                msg=exchange(project,self.selection(),Path(path),save=True,expected=expected)
                notice.configure(text=msg)
            except Problem as exc:
                notice.configure(text=str(exc))
            except (ValueError,OSError,TypeError,KeyError):
                notice.configure(text='请核对项目和本地文件。 / Check project and local file.')
        ttk.Button(actions,text='另存交接单 / Save',command=lambda:transfer(True)).pack(side='left')
        ttk.Button(actions,text='核对交接单 / Verify',command=lambda:transfer(False)).pack(side='left')
        ttk.Button(actions,text='关闭 / Close',command=win.destroy).pack(side='right')
        bar=ttk.Scrollbar(win)
        bar.pack(side='right',fill='y')
        body=tk.Text(win,wrap='word',font=self.result.cget('font'),padx=10,pady=6,
                     bg='white',fg=NAVY,yscrollcommand=bar.set,takefocus=True)
        bar.configure(command=body.yview)
        body.pack(fill='both',expand=True)
        body.insert('1.0',text)
        body.configure(state='disabled')
        from .receive_ui import Receiver
        receiver=Receiver(win,actions,body,notice,project,self.selection,expected)
        body.bind('<Tab>',lambda e:(e.widget.tk_focusNext().focus_set(),'break')[1])
        win.bind('<Escape>',lambda _:win.destroy())
        win.grab_set()
        body.focus_set()

    def cpu(self):
        info=inspect_host(self.root)
        if info['low'] is not False or not info['python312']:
            self.status.set('未安装，稍后重查 / Installation deferred · '+advice(info))
            return
        check(not site().exists(),'当前版本已有 CPU 扩展。','This version has its own CPU extension.')
        folder=pick_folder('已核验的本地 CPU wheel 文件夹 / Verified offline wheels')
        if folder:self.spawn('cpu',folder)

    def train(self):
        info=inspect_host(self.root)
        if self.check_only or info['cpu']!='unverified' or info['low'] is not False or not info['python312']:
            self.refresh()
            self.status.set('尚未启动 / Not started · '+advice(info) if self.check_only else
                            '已更新检测。确认后再点训练。 / Rechecked. Choose Train separately to start.')
            return
        check(self.config and self.project,'请先确认任务并预览划分。','Review the task first.')
        check_current(self.project)
        from .readiness import environment
        allowed,details=environment(info)
        check(allowed,details,'Review CPU requirements.')
        if not self.run:
            from .core_local import reviewed_run
            self.run=reviewed_run(self.project,self.config)
            self.banner.configure(text=self.banner.cget('text').removesuffix(' · 草稿 / Draft'))
            self.audit.configure(text=f"运行 / Run · {self.run.name} · {self.config['target']}\n"
                                      f"窗口 Window {self.config['window']} · 步长 Stride {self.config['stride']} · Seed {self.config['seed']}")
        check(phase(self.run,False)!='finished','训练已完成，请查看导出。','Training complete.')
        for name in ('stop','pause','phase.json'):(self.run/name).unlink(missing_ok=True)
        self.spawn('train',self.run)

    def pause(self):
        f=self.run/'pause'
        if f.exists():f.unlink()
        else:f.touch()

    def stop(self):
        (self.run/'stop').touch()

    def final(self,op):
        check(self.run and phase(self.run,False)=='finished','请先完成训练。','Finish training first.')
        if op=='export' and (self.run/'model-card.json').exists():
            self.load_report()
            return
        check(site().is_dir(),CPU_NOTE,'Install the CPU extension.')
        if op=='verify':check((self.run/'probe.json').exists(),'请先导出。','Export first.')
        self.clear_report()
        self.spawn(op,self.run)

    def spawn(self,op,target):
        self.op=op
        self.errors=tempfile.TemporaryFile()
        self.proc=subprocess.Popen(child(op,target),stdout=subprocess.DEVNULL,stderr=self.errors,
            creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
        self.status.set('正在执行 / Working · '+op)
        self.refresh()
        self.root.after(200,self.tick)

    def tick(self):
        if self.proc.poll() is None:
            if self.op=='train':
                current=phase(self.run,True)
                f=self.run/'state.json'
                h=read_json(f)['history'] if f.exists() else []
                text=TEXT[current]
                if h:text+=f"   {len(h)}/{self.config['epochs']} · {h[-1]['elapsed']:.2f}/{self.config['budget_seconds']} s    loss {h[-1]['loss']:.4f}    validation {h[-1]['validation']:.4f}"
                self.status.set(text)
            self.root.after(250,self.tick)
            return
        self.errors.seek(0)
        err=self.errors.read(64000).decode('utf8','replace')
        self.errors.close()
        code=self.proc.returncode
        self.proc=None
        if self.op=='export':
            try:
                check_current(self.project)
            except (ValueError,OSError,KeyError,TypeError) as error:
                self.invalidate()
                self.refresh()
                self.status.set(str(error) if isinstance(error,Problem) else '核对记录后重开项目。 / Check records and reopen.')
                return
        self.refresh()
        if code:
            self.status.set('未完成 / Incomplete · '+err.strip()[-240:])
        elif self.op=='cpu':self.status.set('已完成离线安装 / Installed locally')
        elif self.op=='train':
            state=phase(self.run,False)
            self.status.set(recovery_text(self.run,state))
            if state=='finished':
                self.tabs.select(4)
                self.guard(self.load_report)
        else:
            self.guard(self.load_report)

    def close(self):
        if self.proc:
            if self.op=='train':self.stop()
            self.status.set('正在安全结束，请稍候。 / Wait for the current operation to finish.')
        else:self.root.destroy()


def desktop(setup=False):
    root=tk.Tk()
    if setup:
        root.withdraw()
        folder=pick_folder('选择安装位置 / Choose an installation parent')
        if folder:
            try:
                dest=install(folder)
                launcher = 'MotriLoom.cmd' if sys.platform == 'win32' else 'MotriLoom.sh'
                messagebox.showinfo('MotriLoom Core', f'已安装 / Installed · {dest}\n运行 / Run {launcher}')
            except Exception as exc:
                messagebox.showerror('MotriLoom Core',str(exc))
        root.destroy()
        return
    Studio(root)
    root.mainloop()
