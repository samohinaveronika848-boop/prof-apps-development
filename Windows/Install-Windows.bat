@echo off
setlocal
cd /d "%~dp0"
set "AV_HOME=%LOCALAPPDATA%\AgroVista-App"
echo AgroVista - desktop setup for Windows x64
if not exist "app\main.py" goto failed
if not exist "%AV_HOME%" mkdir "%AV_HOME%"
for %%D in (app examples) do (
 xcopy ".\%%D\*" "%AV_HOME%\%%D\" /I /E /Y /Q >nul
 if errorlevel 1 goto failed
)
copy /Y "requirements.txt" "%AV_HOME%\" >nul
cd /d "%AV_HOME%" || goto failed
if exist ".venv\Scripts\python.exe" goto deps
py -3.12 -m venv .venv && goto deps
py -3.11 -m venv .venv && goto deps
python -c "import sys; assert (3,10) < sys.version_info[:2] < (3,14)" && python -m venv .venv && goto deps
echo Python is required. Install Python 3.12 using Windows Package Manager?
choice /C YN
if errorlevel 2 goto failed
winget install -e --id Python.Python.3.12 --scope user || goto failed
"%LOCALAPPDATA%\Programs\Python\Python312\python.exe" -m venv .venv || goto failed
:deps
.venv\Scripts\python.exe -m pip install -r requirements.txt || goto failed
.venv\Scripts\python.exe -c "from PySide6.QtWidgets import QApplication" || goto failed
powershell.exe -NoProfile -Command "$w=New-Object -ComObject WScript.Shell; $s=$w.CreateShortcut((Join-Path ([Environment]::GetFolderPath('Desktop')) 'AgroVista.lnk')); $s.TargetPath=(Join-Path $env:AV_HOME '.venv\Scripts\pythonw.exe'); $s.Arguments='app\main.py'; $s.WorkingDirectory=$env:AV_HOME; $s.IconLocation=(Join-Path $env:AV_HOME 'app\AgroVista.ico'); $s.Save()" || goto failed
echo Installed. Use the AgroVista desktop shortcut.
start "" ".venv\Scripts\pythonw.exe" "app\main.py"
exit /b 0
:failed
echo Setup incomplete. Extract the entire ZIP, install Python 3.12 x64 and retry with Internet access.
pause
exit /b 1
