"""Offline user install and receipt-bound removal for the reviewed Core 0.1.14 archive."""
import argparse
from hashlib import sha256
import json
import os
from pathlib import Path
import secrets
import sys
import tempfile
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parent
ARCHIVE = ROOT / 'Core.zip'
MANIFEST = 'core-files.json'
RECEIPT = '.motriloom-starter.json'
PIN = '97beb703f7b878c99a6a8292e4ed335e29bfd6c233cb3e38370d667da486596f'
NAME = 'MotriLoom Core 0.1.14'


def require(ok, message='安装包损坏，请重新核对。 / Check the original kit.'):
    if not ok:
        raise ValueError(message)


def digest(data):
    return sha256(data).hexdigest()


def files():
    require(ARCHIVE.is_file() and ARCHIVE.stat().st_size < 2000000)
    with ZipFile(ARCHIVE) as z:
        require(len(z.infolist()) == 57 and sum(f.file_size for f in z.infolist()) < 5000000)
        manifest = z.read(MANIFEST)
        require(digest(manifest) == PIN)
        known = json.loads(manifest)
        require(sorted(z.namelist()) == sorted([MANIFEST, *known]))
        result = {MANIFEST: manifest}
        for name, expected in known.items():
            result[name] = z.read(name)
            require(digest(result[name]) == expected)
        return result


def local(folder):
    folder = Path(folder).absolute()
    require(not str(folder).startswith(('\\\\','//')) and folder.is_dir(),
            '选择本机已有目录。 / Choose a local folder.')
    for part in [folder, *folder.parents]:
        require(not part.is_symlink() and not part.is_junction(), '不支持链接目录。 / No linked folders.')
    folder = folder.resolve()
    require(not folder.is_relative_to(ROOT),
            '请在安装包之外选择位置。 / Choose a location outside the kit.')
    return folder


def install(parent):
    parent = local(parent)
    payload = files()
    dest = parent / NAME
    if os.path.lexists(dest):
        dest = parent / (NAME+'-'+secrets.token_hex(4))
    with tempfile.TemporaryDirectory(dir=parent,prefix='.starter-') as temp:
        stage = Path(temp)/'copy'
        for n, data in payload.items():
            path = stage/n
            path.parent.mkdir(parents=True,exist_ok=True)
            path.write_bytes(data)
            require(path.read_bytes()==data)
            if n.endswith('.sh') and os.name=='posix':
                path.chmod(0o755)
        (stage/RECEIPT).write_bytes(receipt(dest))
        require(not os.path.lexists(dest))
        stage.rename(dest)
    return dest


def receipt(dest):
    return json.dumps({'kit': PIN, 'folder': dest.name},sort_keys=True).encode()


def plan(folder):
    dest = local(folder)
    require(not ROOT.is_relative_to(dest) and dest.name.startswith(NAME),
            '请选择本工具创建的副本。 / Select a Starter installation.')
    def safe(path):
        while path != dest:
            require(not path.is_symlink() and not path.is_junction(),
                    '发现链接，未卸载。 / Linked path. Nothing removed.')
            path = path.parent
    marker = dest/RECEIPT
    safe(marker)
    require(marker.is_file() and marker.stat().st_size < 512 and marker.read_bytes()==receipt(dest),
            '没有匹配的安装记录。 / Missing or changed installation receipt.')
    candidates = []
    for n, data in files().items():
        path = dest/n
        safe(path)
        if path.is_file() and path.stat().st_size == len(data) and path.read_bytes()==data:
            candidates.append((path,data))
    return dest, candidates


def remove(folder):
    dest, candidates = plan(folder)
    dirs = set()
    for path,data in candidates:
        if path.is_file() and path.stat().st_size==len(data) and path.read_bytes()==data:
            path.unlink()
            dirs.update(p for p in path.parents if p!=dest and p.is_relative_to(dest))
    for d in sorted(dirs,key=lambda p:len(p.parts),reverse=True):
        try:
            d.rmdir()
        except OSError:
            pass
    (dest/RECEIPT).unlink()
    try:
        dest.rmdir()
    except OSError:
        return '保留目录中的修改、项目或扩展。 / Remaining files kept.'
    return '已移除程序副本。 / Application copy removed.'


def check():
    require(sys.version_info[:2]==(3,12),'需要 Python 3.12 / Python 3.12 required.')
    print('Python',sys.version.split()[0])
    print('Offline Core files',len(files()))
    print('Optional PyTorch CPU + pip: not required for lessons. No downloads.')
    try:
        import tkinter as tk
        patch=tk.Tcl().eval('info patchlevel')
    except Exception as exc:
        raise ValueError('缺少 Tcl/Tk。 / Supply matching Tcl/Tk for Python 3.12.') from exc
    print('Tcl',patch,'Tk module',tk.TkVersion,'(display not tested)')
    return tk


def wizard(tk):
    from tkinter import filedialog, messagebox, ttk
    try:
        root=tk.Tk()
    except tk.TclError as exc:
        raise ValueError('无法打开图形桌面。请在本地图形会话中启动。 / Tk needs a graphical desktop. See START.html. Use --check for an offline check.') from exc
    root.title('融训 · MotriLoom Core 0.1.14')
    root.resizable(True,True)
    def action(uninstall=False):
        folder=filedialog.askdirectory(parent=root,mustexist=True,title=(
            '选择要移除的已安装副本 / Installed copy' if uninstall else '选择安装父目录 / Installation parent'))
        if not folder:
            return
        try:
            if uninstall:
                dest,paths=plan(folder)
                if not messagebox.askyesno('确认移除 / Confirm removal',
                        f'{dest}\n请先关闭融训。仅移除 {len(paths)} 个未改动文件及安装记录。保留新增文件与扩展。\n'
                        'Close the app first. Remove unchanged files and receipt only?',
                        default='no',parent=root):
                    return
                note=remove(dest)
            else:
                dest=install(folder)
                launcher='MotriLoom.cmd' if os.name=='nt' else 'MotriLoom.sh'
                note=f'打开下列文件，选择「双表练习与模板」。\nOpen this file and choose Clock lesson.\n{dest/launcher}'
            messagebox.showinfo('MotriLoom',note,parent=root)
        except Exception as exc:
            messagebox.showerror('操作未完成 / Incomplete',str(exc),parent=root)
    pane=ttk.Frame(root,padding=22)
    pane.pack(fill='both',expand=True)
    ttk.Label(pane,text='融训  ·  MotriLoom Core  0.1.14',font=('TkDefaultFont',16)).pack(anchor='w')
    ttk.Label(pane,text='Python 3.12 + Tk 已就绪。双表练习无需训练扩展。\n'
              'Ready for lessons. CPU training is optional.\n'
              '保留此工具以便卸载。项目请另存。\nKeep this kit for removal. Store projects separately.').pack(anchor='w',pady=14)
    ttk.Button(pane,text='安装到新目录 / Install a separate copy',command=action).pack(fill='x',ipady=6)
    ttk.Button(pane,text='移除已安装的副本 / Remove a copy',command=lambda:action(True)).pack(fill='x',pady=8)
    root.mainloop()


def main():
    parser=argparse.ArgumentParser()
    group=parser.add_mutually_exclusive_group()
    group.add_argument('--check',action='store_true')
    group.add_argument('--install',type=Path)
    group.add_argument('--remove',type=Path)
    parser.add_argument('--confirm',action='store_true')
    args=parser.parse_args()
    if args.remove:
        dest,paths=plan(args.remove)
        print(remove(dest) if args.confirm else f'Preview only: {len(paths)} unchanged files. Use --confirm to remove.')
        return
    tk=check()
    if args.install:
        print(install(args.install))
    elif not args.check:
        wizard(tk)


if __name__=='__main__':
    try:
        main()
    except Exception as error:
        print('MotriLoom / START.html',error,file=sys.stderr)
        sys.exit(1)
