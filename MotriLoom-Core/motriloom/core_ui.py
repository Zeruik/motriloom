"""Small local Tk interface. No web server, Qt, media decoder or ML import at startup."""
from pathlib import Path
import sys
import subprocess
import tempfile
import tkinter as tk
from tkinter import ttk,filedialog,messagebox
from . import ROOT
from .common import Problem,check,new_id,read_json
from .project import Project
from .core_local import install,imported,inspect_project,review_clocks,site,NOTICE,CPU_NOTE
from .report import saved_report
from .control import TEXT,phase,recovery_text

NAVY='#102B45'
MINT='#38CFA3'
PAPER='#F5F8FA'

WINDOW_HINTS = {
    'empty': '有集合没有窗口。请在第 3 步缩短窗口，检查间断和目标。 / Empty split. Check window, gaps and targets in step 3.',
    'classes': '训练窗口需覆盖 2–128 类，请检查标签和步长。 / Check labels and stride. Training requires 2–128 classes.',
    'unseen': '训练窗口未覆盖所有类别，请核对标签或补充独立训练记录。 / Check labels or add independent training data.',
    'missing_input': '某输入在训练窗口中全为空，请核对字段及可见时间。 / Check inputs and visibility in training windows.',
    'budget': '窗口总量过大，请增大步长或缩短窗口。 / Increase stride or shorten the window.',
}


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
        self.status=tk.StringVar(value='选择合成示例或导入一份本地表格。 / Choose the sample or a local table.')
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
        label(p,'从一份虚构的双髋观测记录开始。无需摄像头、显卡或联网。\nStart with synthetic sensor and visual features.')
        button(p,'demo','创建合成示例  /  Start a synthetic lesson',self.demo,True)
        button(p,'import','导入 CSV、TSV 或 JSONL  /  Import a local table',self.load)
        button(p,'pair','导入主表和视觉特征表 / Import two tables',self.pair)
        button(p,'open','继续项目  /  Reopen project',self.reopen)
        button(p,'optional','视频、Qt 和 CPU 组件说明  /  Optional components',self.components)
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
        button(p,'inspect','核对时间与分组  /  Check clock and groups',self.inspect,True)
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
        ttk.Label(options,text='输入列 ↓ / Inputs ↓').pack(side='right')
        self.inputs=tk.Listbox(p,selectmode='multiple',exportselection=False,height=4,fg=NAVY,bg='white',
                               selectbackground=NAVY,selectforeground='white',borderwidth=0)
        self.inputs.pack(fill='both',expand=True)
        self.aux_inputs=tk.Listbox(p,selectmode='multiple',exportselection=False,height=3)
        self.aux_inputs.bind('<<ListboxSelect>>',lambda _:self.invalidate())
        self.accept=ttk.Checkbutton(p,text='已核对目标、分组和时间  /  Confirm labels, groups and clocks',variable=self.confirm,
                                    command=lambda:None if self.confirm.get() else self.invalidate())
        self.accept.pack(anchor='w')
        button(p,'review','预览划分  /  Preview group split',self.review,True)
        p=pages[3]
        self.audit=label(p,'')
        self.extension=label(p,'')
        button(p,'cpu','选择已核验的离线依赖文件夹  /  Add offline CPU wheels',self.cpu)
        button(p,'train','开始或恢复线性基线  /  Start or resume baseline',self.train,True)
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
        self.toggle=ttk.Checkbutton(p,text='指标明细 / Metric details',variable=self.details,
                                    command=self.render_report)
        self.toggle.pack(anchor='w',pady=3)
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

    def refresh(self):
        ready=site().is_dir()
        self.extension.configure(text='CPU 扩展已安装 / CPU extension installed' if ready else CPU_NOTE)
        active=self.proc is not None
        training=active and self.op=='train'
        for key,b in self.buttons.items():
            state=(training if key in ('pause','stop') else not active)
            if key=='train' and not self.config:state=False
            b.configure(state='normal' if state else 'disabled')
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
        self.toggle.configure(state='disabled')
        self.render_report()

    def load_report(self):
        self.clear_report()
        self.report=saved_report(self.project,self.run)
        if self.report:
            self.toggle.configure(state='normal')
            self.render_report()
            self.status.set('已打开本地报告 / Saved report · '+self.run.name)
        else:
            self.status.set('训练完成，未找到导出报告。 / Training complete. No saved report.')

    def invalidate(self):
        if self.config:
            self.status.set('设置已更改，请重新核对并预览。 / Review changes before training.')
        self.clear_report()
        self.confirm.set(False)
        self.config=None
        self.run=None
        self.audit.configure(text='')
        self.buttons['train'].configure(state='disabled')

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

    def reopen(self):
        f=filedialog.askopenfilename(filetypes=[('MotriLoom','*.motriloom')])
        if f:self.show(Project(f))

    def show(self,p,primary_name=None):
        check(not p.media and all(not n.lower().endswith('.xlsx') for n in p.tables),NOTICE,'Core accepts table-only projects.')
        c=p.meta.get('config') or p.defaults()
        if not p.meta.get('config') and not p.synthetic and len(p.tables)==2:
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
                w.set(role.get(key,suggest(names,'visible') if key=='visible' else ''))
        if aux:
            self.aux_box.configure(text='视觉 / Visual · '+aux['file'])
            self.aux_box.pack(fill='x',before=self.buttons['inspect'])
            self.aux_inputs.delete(0,'end')
            for f in p.table(aux['file']).fields:
                self.aux_inputs.insert('end','视觉 / Visual · '+f)
                if f in aux['features']:self.aux_inputs.selection_set('end')
            self.aux_inputs.pack(fill='x',before=self.accept)
        else:self.preview.pack(fill='x',before=self.buttons['inspect'])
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
        if p.meta.get('latest'):
            self.run=p.run()
            self.config=c
            state=phase(self.run,False)
            self.tabs.select(4 if state=='finished' else 3)
            self.status.set(recovery_text(self.run,state))
            self.refresh()
            if state=='finished':self.load_report()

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

    def inspect(self):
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
        self.status.set(text)
        self.tabs.select(2)

    def review(self):
        m,aux=self.mapping()
        check(self.confirm.get(),'请核对并勾选确认。','Confirm the field mapping.')
        m['features']=[self.inputs.get(i) for i in self.inputs.curselection()]
        c={**self.base,'primary':m,'target':self.target.get(),'task':['classification','forecast'][self.task.current()],
           'group':'person' if m['person'] else 'session','confirmed':True,'model':'linear','device':'cpu'}
        if c['secondary']:
            names=self.project.table(aux['file']).fields
            aux['features']=[names[i] for i in self.aux_inputs.curselection()]
            c['secondary']=aux
        for key,field in [('window',self.window),('stride',self.stride)]:
            value=field.get().strip()
            check(1<=len(value)<=3 and value.isascii() and value.isdecimal() and 1<=int(value)<=256,
                  '窗口和步长请填 1–256 的整数。','Use whole numbers from 1 to 256 for window and stride.')
            c[key]=int(value)
        _,r=inspect_project(self.project,c)
        from .common import save
        save(self.project.path/'split-review.json',r)
        if not self.project.meta.get('latest'):
            self.project.meta['config']=c
            self.project.save()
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
        self.audit.configure(text=f"主表 / 视觉 Primary / Visual · 迟到 Late {late['primary']} / {late['secondary']} · 未知 Unknown {unknown['primary']} / {unknown['secondary']}\n"
                             f"split-v1 · {c['group']} · {r['groups']} 独立组 / groups · 先分组再开窗。外部划分须逐组核对。\n"
                             f"窗口数 Train/Val/Test {totals} · 窗口 {c['window']} · 步长 {c['stride']} · split-review.json")
        self.clear_report()
        self.config=c
        self.run=None
        self.refresh()
        s=r['split_sequences']
        self.status.set(f"训练 / 验证 / 测试  {s['train']} / {s['validation']} / {s['test']} 条序列   ·   {r['matched']} 条视觉匹配   ·   未查询 Unqueried {r['unqueried']} / {r['secondary_rows']}   ·   缺失 {r['missing']}   ·   迟到 Late {r['late']} · 未知 Unknown {r['unknown_visibility']} · 不证明实时性")
        self.tabs.select(3)

    def components(self):
        self.status.set(NOTICE+'  '+self.extension.cget('text'))

    def cpu(self):
        check(not site().exists(),'当前版本已有 CPU 扩展。','This version has its own CPU extension.')
        folder=pick_folder('已核验的本地 CPU wheel 文件夹 / Verified offline wheels')
        if folder:self.spawn('cpu',folder)

    def train(self):
        check(site().is_dir(),CPU_NOTE,'No model has been trained.')
        check(self.config and self.project,'请先确认任务并预览划分。','Review the task first.')
        if not self.run:self.run=self.project.new_run(self.config)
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
                if h:text+=f"   {len(h)}    loss {h[-1]['loss']:.4f}    validation {h[-1]['validation']:.4f}"
                self.status.set(text)
            self.root.after(250,self.tick)
            return
        self.errors.seek(0)
        err=self.errors.read(64000).decode('utf8','replace')
        self.errors.close()
        code=self.proc.returncode
        self.proc=None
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
