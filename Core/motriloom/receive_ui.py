"""Tk controls for read-only plan reception. Work in bounded chunks between UI events."""
from pathlib import Path
from tkinter import ttk, filedialog
from .common import Problem, check
from .lesson_review import is_tray
from .receiving import receive, render, output, copy_lesson


class Receiver:
    def __init__(self,window,actions,body,notice,project,selection,expected):
        self.win,self.actions,self.body,self.notice=window,actions,body,notice
        self.project,self.selection,self.expected=project,selection,expected
        self.row=ttk.Frame(window,padding=4)
        self.buttons=[]
        for label,op in [('核对离线包 / Files','files'),('另存核验 / JSON','report'),('练习副本 / Copy','copy')]:
            button=ttk.Button(self.row,text=label,command=lambda op=op:self.choose(op))
            button.pack(side='left',expand=True,fill='x')
            self.buttons.append(button)
        self.stream=None
        window.bind('<Destroy>',self.cleanup,add='+')

    def cleanup(self,event):
        if event.widget is self.win and self.stream is not None:
            self.stream.close()
            self.stream=None

    def show(self,text):
        self.body.configure(state='normal')
        self.body.delete('1.0','end')
        self.body.insert('1.0',text)
        self.body.configure(state='disabled')
        self.body.yview_moveto(0)

    def reset(self):
        self.row.pack_forget()
        self.report=self.folder=self.slip=None
        self.show('请选择相互配套的交接单和未执行项目。保留原件，勿修改摘要。 / Check the original receipt and unused project.')

    def start(self,path):
        self.reset()
        self.slip=path
        self.scan(None)

    def busy(self,active):
        for b in [*self.buttons,*self.actions.winfo_children()]:
            if 'Close' not in b.cget('text'):
                b.configure(state='disabled' if active else 'normal')
        if not is_tray(self.project):
            self.buttons[-1].configure(state='disabled')

    def failure(self,exc):
        self.busy(False)
        self.reset()
        self.notice.configure(text=str(exc) if isinstance(exc,Problem) else
                              '请核对本机文件并重试。 / Check local files and retry.')

    def choose(self,op):
        try:
            if op=='report':
                path=filedialog.asksaveasfilename(parent=self.win,defaultextension='.json',filetypes=[('JSON','*.json')])
            else:
                path=filedialog.askdirectory(parent=self.win,mustexist=True,
                    title='请选择可信的本机 wheel 目录，仅核对 / Trusted wheels, read only' if op=='files'
                    else '另存合成练习 / Copy synthetic lesson')
            if not path:
                self.notice.configure(text='已取消，保留上次显示内容。 / Cancelled. Previous view retained.')
            elif op=='copy':
                clone=copy_lesson(self.project,self.selection(),self.slip,Path(path),self.expected)
                self.notice.configure(text='另存完成。要修改请在主窗口打开新副本。 / Open this copy in the main window to edit. '+clone.path.name)
            elif op=='files':
                self.scan(Path(path))
            else:
                self.scan(self.folder,Path(path))
        except (ValueError,OSError,TypeError,KeyError) as exc:
            self.failure(exc)

    def scan(self,folder,dest=None):
        self.busy(True)
        self.folder=folder
        self.show('正在本机核对。关闭可取消。 / Checking locally. Close to cancel.')
        self.stream=receive(self.project,self.selection(),self.slip,folder,expected=self.expected)
        def step():
            try:
                try:
                    name=next(self.stream)
                except StopIteration as done:
                    report=done.value
                    self.stream=None
                    self.busy(False)
                    if dest:
                        check(self.report==report,'核验结果已变，请重新核对。','Review changed. Verify again.')
                        output(self.project,dest,report)
                    self.report=report
                    self.show(render(report))
                    self.row.pack(before=self.body,side='top',fill='x')
                    self.notice.configure(text='已另存核验 / Saved JSON' if dest else
                        '交接单相符 / Matched · 未安装，未训练 / No installation or training.')
                    self.body.focus_set()
                    return
                self.notice.configure(text='仅核对文件 / Checking · '+name)
                self.win.after(2,step)
            except (ValueError,OSError,TypeError,KeyError) as exc:
                self.failure(exc)
        step()


def inbox(root,*,standalone=False):
    """Review a pair without changing the Studio project's active or draft state."""
    import tkinter as tk
    from .receiving import open_project,local_folder
    win=tk.Toplevel(root)
    win.title('融训 · 离线接收 / Offline review')
    if not standalone:
        win.transient(root)
    win.geometry('680x500' if standalone else f'{min(720,root.winfo_width())}x{min(560,root.winfo_height())}')
    actions=ttk.Frame(win,padding=5)
    actions.pack(side='bottom',fill='x')
    status=ttk.Label(win,text='只读核对，不安装、不训练。 / Read only. No installation or training.',wraplength=540)
    status.pack(side='bottom',fill='x',padx=8,pady=3)
    scroll=ttk.Scrollbar(win)
    scroll.pack(side='right',fill='y')
    body=tk.Text(win,wrap='word',font='TkDefaultFont',bg='white',fg='#102B45',
                 padx=10,pady=8,yscrollcommand=scroll.set,takefocus=True)
    body.pack(fill='both',expand=True)
    scroll.configure(command=body.yview)
    session=Receiver(win,actions,body,status,None,None,None)
    intro=('先准备两份本地资料 / Two local items required\n\n'
           '1  交接单 .mlplan 只记录摘要，不含数据、模型或可执行设置。\n'
           'The receipt contains fingerprints only.\n\n'
           '2  请备好相应项目的完整副本。选择其中的 project.motriloom，保留 raw、runs 和划分记录。\n'
           'Select project.motriloom inside the complete, unused project. Keep its folders together.\n\n'
           '3  核对后可另存报告。仅在已有可信 wheel 目录时选择核对离线包。无需安装即可复算。\n'
           'Save the report or check trusted local files. The exercise needs no training extension.\n\n'
           '取消或关闭不会替换当前项目。 / Cancel or close to leave your current project unchanged.')
    session.show(intro)

    def pick():
        session.reset()
        session.project=session.selection=session.expected=None
        try:
            slip=filedialog.askopenfilename(parent=win,title='1/2 交接单 / Receipt',
                                             filetypes=[('Plan','*.mlplan')])
            if slip:
                local_folder(Path(slip).parent)
                path=filedialog.askopenfilename(parent=win,title='2/2 配套项目 / Paired project',
                                                filetypes=[('Project','project.motriloom')])
            if not slip or not path:
                session.show(intro)
                status.configure(text='已取消，未写入。 / Cancelled. No changes.')
                return
            project=open_project(Path(path))
            session.project=project
            session.selection=lambda:project.meta['config']
            session.start(Path(slip))
            if session.report:
                session.expected=session.report['receipt']
        except (ValueError,OSError,TypeError,KeyError) as exc:
            session.failure(exc)
    def close():
        if standalone:
            root.destroy()
        else:
            win.destroy()
    choose=ttk.Button(actions,text='选择交接单和项目 / Choose pair',command=pick)
    choose.pack(side='left')
    ttk.Button(actions,text='关闭 / Close',command=close).pack(side='right')
    choose.bind('<Return>',lambda _:choose.invoke())
    body.bind('<Tab>',lambda e:(e.widget.tk_focusNext().focus_set(),'break')[1])
    win.bind('<Configure>',lambda e:status.configure(wraplength=max(220,e.width-36)) if e.widget is win else None)
    win.bind('<Escape>',lambda _:close())
    win.protocol('WM_DELETE_WINDOW',close)
    win.grab_set()
    choose.focus_set()
    return win
