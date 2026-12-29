"""Generate static download references and offline checkers. No downloads."""
from html import escape
import json
from pathlib import Path
import re
from urllib.parse import unquote, urlparse

REFERENCE = ('python-3.12.10-amd64.exe',26964224,
             '67b5635e80ea51072b87941312d00ec8927c4db9ba18938f7ad2d27b328b95fb')


def windows_check(folder,entries):
    # Trusted names and hashes are embedded, never read commands from a supplied file.
    checks=[]
    for n,size,sha in entries:
        checks.append("CheckFile '"+n+"' "+str(size)+" '"+sha+"'")
    script = r"""@echo off
setlocal DisableDelayedExpansion
set "KIT_INPUT=%~dp0@FOLDER@"
"%SystemRoot%\System32\WindowsPowerShell\v1.0\powershell.exe" -NoProfile -NonInteractive -Command "$ErrorActionPreference='Stop'; $script:bad=0; function FileDigest($path){ $sha=[Security.Cryptography.SHA256]::Create(); $stream=[IO.File]::OpenRead($path); try{ return [BitConverter]::ToString($sha.ComputeHash($stream)).Replace('-','') } finally { $stream.Dispose(); $sha.Dispose() } }; function CheckFile($name,$bytes,$hash){ $p=Join-Path $env:KIT_INPUT $name; if(!(Test-Path -LiteralPath $p -PathType Leaf)){ $s='MISSING' } elseif(((Get-Item -LiteralPath $p).Attributes -band [IO.FileAttributes]::ReparsePoint) -or (Get-Item -LiteralPath $p).Length -ne $bytes){ $s='WRONG SIZE OR LINK' } elseif((FileDigest $p) -ne $hash){ $s='WRONG SHA256' } else { $s='OK' }; if($s -ne 'OK'){ $script:bad++ }; Write-Host $s $name }; if(!(Test-Path -LiteralPath $env:KIT_INPUT -PathType Container) -or ((Get-Item -LiteralPath $env:KIT_INPUT).Attributes -band [IO.FileAttributes]::ReparsePoint)){ Write-Host 'Use a local folder named @FOLDER@'; exit 2 }; @CHECKS@; if($bad){exit 1}"
if errorlevel 1 goto failed
echo All expected files matched. Nothing installed. See Prepare.html.
pause
exit /b 0
:failed
echo Incomplete or unreadable. See Prepare.html. No download or installation.
pause
exit /b 1
"""
    line=script.replace('@FOLDER@',folder).replace('@CHECKS@','; '.join(checks))
    if max(map(len,line.splitlines()))>7500:
        raise ValueError('Command too long')
    return line.replace('\n','\r\n').encode()


def linux_check(entries):
    script="""#!/bin/sh
set -eu
base=$(dirname "$(readlink -f "$0")")
folder="$base/Training-Linux"
if [ ! -d "$folder" ] || [ -L "$folder" ]; then
    echo 'Use a local folder named Training-Linux. See Prepare.html.'
    exit 2
fi
cd "$folder"
bad=0
check_file() {
    if [ -L "$1" ] || [ ! -f "$1" ]; then status='MISSING OR LINK'
    elif [ "$(wc -c < "$1")" != "$2" ]; then status='WRONG SIZE'
    elif [ "$(sha256sum "$1")" != "$3  $1" ]; then status='WRONG SHA256'
    else status=OK
    fi
    echo "$status $1"
    if [ "$status" != OK ]; then bad=1; fi
}
"""
    for name,size,sha in entries:
        script+=f"check_file '{name}' {size} {sha}\n"
    return (script+"""if [ "$bad" != 0 ]; then echo 'Incomplete. See Prepare.html.'; exit 1; fi
echo 'All expected files matched. Nothing installed.'
""").encode()


def prepare(core):
    sizes=json.loads(Path(__file__).with_name('starter_sizes.json').read_bytes())
    items={'Verify-Python.cmd':windows_check('Python-Windows',[REFERENCE])}
    page=Path(__file__).with_name('prepare.html').read_text('utf8')
    for platform,title in [('win','Windows'),('linux','Linux')]:
        rows=[]
        entries=[]
        for r in json.loads(core[f'locks/{platform}-core-cpu.json']):
            url=urlparse(r['url'])
            name=unquote(url.path.split('/')[-1])
            if (url.scheme!='https' or url.netloc not in ('files.pythonhosted.org','download-r2.pytorch.org','download.pytorch.org')
                    or not re.fullmatch(r'[a-zA-Z0-9_.+-]+\.whl',name) or not re.fullmatch('[0-9a-f]{64}',r['sha256'])):
                raise ValueError('Unexpected source')
            entries.append((name,sizes[name],r['sha256']))
            rows.append(f"""<li><a href="{escape(r['url'])}" rel="noreferrer">{escape(name)}</a>
            <br>{url.netloc} · {sizes[name]:,} bytes · {escape(r['license'])}
            <br><code>{r['sha256']}</code></li>""")
        if len(entries)!=13:
            raise ValueError('Unexpected wheel count')
        page+=f'<details><summary>{title} · 13 files · {sum(s for _,s,_ in entries):,} bytes</summary><ol>'+''.join(rows)+'</ol></details>\n'
        if platform=='win':
            items['Verify-CPU.cmd']=windows_check('Training-Windows',entries)
        else:
            items['Verify-CPU.sh']=linux_check(entries)
    items['Prepare.html']=(page+'</html>\n').encode()
    return items
