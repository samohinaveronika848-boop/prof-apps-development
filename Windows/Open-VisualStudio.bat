@echo off
setlocal
cd /d "%~dp0" || exit /b 1
if exist ".venv\Scripts\python.exe" goto ready
py -3.12 -m venv .venv
if not errorlevel 1 goto ready
py -3.11 -m venv .venv
if not errorlevel 1 goto ready
python -m venv .venv
if errorlevel 1 goto failed
:ready
".venv\Scripts\python.exe" -m pip install -r requirements.txt
if errorlevel 1 goto failed
".venv\Scripts\python.exe" -c "import PySide6.QtWidgets"
if errorlevel 1 goto failed
start "" "%~dp0AgroVista.sln"
if errorlevel 1 goto failed
exit /b 0
:failed
echo Check Python 3.12 x64, Internet access and Visual Studio with Python development.
pause
exit /b 1
