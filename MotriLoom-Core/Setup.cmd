@echo off
setlocal
set PYLAUNCHER_ALLOW_INSTALL=
set PYLAUNCHER_ALWAYS_INSTALL=
py.exe -3.12 -I -S -B -c "import tkinter" >nul 2>&1
if errorlevel 1 goto missing
py.exe -3.12 -I -S -B "%~dp0core.py" setup
if errorlevel 1 goto error
exit /b 0
:missing
echo Requires local Python 3.12 with Tcl/Tk. See START-HERE.txt.
goto help
:error
echo MotriLoom Core could not start. See START-HERE.txt.
:help
pause
exit /b 1
