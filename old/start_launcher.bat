@echo off
chcp 65001 >nul
cd /d "%~dp0"

where pythonw >nul 2>&1
if %errorlevel%==0 (
    start "" pythonw "launcher_gui.py"
    exit /b 0
)

where pyw >nul 2>&1
if %errorlevel%==0 (
    start "" pyw -3 "launcher_gui.py"
    exit /b 0
)

where python >nul 2>&1
if %errorlevel%==0 (
    python "launcher_gui.py"
    if errorlevel 1 pause
    exit /b %errorlevel%
)

where py >nul 2>&1
if %errorlevel%==0 (
    py -3 "launcher_gui.py"
    if errorlevel 1 pause
    exit /b %errorlevel%
)

echo FEHLER: Python wurde nicht gefunden. Bitte Python installieren oder in VS Code ausfuehren.
pause
exit /b 1
