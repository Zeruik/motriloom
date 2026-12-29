"""Build an offline companion for the fixed, audited v0.1.14 source tree."""
from pathlib import Path
import hashlib
import io
import json
import sys
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

def sha(b):
    return hashlib.sha256(b).hexdigest()


def pack(entries):
    out=io.BytesIO()
    with ZipFile(out,'w') as z:
        for name,data in sorted(entries.items()):
            meta=ZipInfo(name)
            meta.create_system=3
            meta.external_attr=(0o100755 if name.endswith('.sh') else 0o100644)<<16
            z.writestr(meta,data,compress_type=ZIP_DEFLATED,compresslevel=9)
    return out.getvalue()


def build(root):
    sums=(root/'SHA256SUMS').read_bytes()
    if sha(sums)!='705d3314562cf61f2e494847873e07c976e52e84a6f564e37383e6391ced5b21':
        raise ValueError('Expected public v0.1.14')
    core={}
    for line in sums.decode().splitlines():
        h,n=line.split('  ',1)
        b=(root/n).read_bytes()
        if sha(b)!=h:
            raise ValueError(n)
        if n.startswith('MotriLoom-Core/'):
            core[n.split('/',1)[1]]=b
    if len(core)!=57:
        raise ValueError('Incomplete Core')
    sbom=json.loads(core['SBOM.json'])
    sbom['metadata']['component']['name']='MotriLoom Starter for Core'
    sbom['components']=[json.loads(core['SBOM.json'])['metadata']['component'],*sbom['components']]
    items={'Core.zip':pack(core),'Starter.py':Path(__file__).with_name('starter_manager.py').read_bytes().replace(b'\r\n',b'\n'),
           'START.html':Path(__file__).with_name('starter.html').read_bytes().replace(b'\r\n',b'\n'),
           'NOTICE.md':core['NOTICE.md'],'LICENSE':core['LICENSE'],
           'SBOM.json':json.dumps(sbom,indent=2).encode()}
    for name,option in [('Setup',''),('Check',' --check')]:
        bat=r"""@echo off
setlocal DisableDelayedExpansion
set PYLAUNCHER_ALLOW_INSTALL=
set PYLAUNCHER_ALWAYS_INSTALL=
set NoDefaultCurrentDirectoryInExePath=1
"%SystemRoot%\System32\where.exe" /Q "$PATH:py.exe"
if errorlevel 1 goto launcher
py.exe -0p 2>nul | "%SystemRoot%\System32\findstr.exe" /L /C:"3.12" >nul
if errorlevel 1 goto missing
py.exe -3.12 -ISB -X utf8 "%~dp0Starter.py"@OPTION@
if errorlevel 1 goto failed
@WAIT@
exit /b 0
:launcher
echo Windows Python launcher missing. No installation requested.
goto failed
:missing
echo Python 3.12 not listed by Windows launcher. No installation requested.
:failed
echo Open START.html for offline help. No PyTorch needed for lessons.
pause
exit /b 1
"""
        sh="""#!/bin/sh
base=$(dirname "$(readlink -f "$0")") || exit 1
if ! command -v python3.12 >/dev/null 2>&1; then
    echo '缺少 Python 3.12。请查看 START.html。 / Python 3.12 missing. See START.html. No downloads.' >&2
    exit 1
fi
exec python3.12 -ISB -X utf8 "$base/Starter.py"@OPTION@
"""
        items[name+'.cmd']=bat.replace('@OPTION@',option).replace('@WAIT@','pause' if option else '').replace('\n','\r\n').encode()
        items[name+'.sh']=sh.replace('@OPTION@',option).encode()
    sys.path.insert(0,str(Path(__file__).resolve().parent))
    from starter_prepare import prepare
    items.update(prepare(core))
    items['SHA256SUMS']=''.join(sha(b)+'  '+n+'\n' for n,b in sorted(items.items())).encode()
    return pack(items)


if __name__=='__main__':
    b=build(Path(sys.argv[1]))
    with Path(sys.argv[2]).open('xb') as target:
        target.write(b)
    print(len(b),sha(b))
