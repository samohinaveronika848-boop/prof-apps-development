@echo off
setlocal
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
  echo Run Start-Windows.bat first and close the app.
  pause
  exit /b 1
)
.venv\Scripts\python.exe -m pip install pyinstaller || goto err
.venv\Scripts\python.exe -m PyInstaller --windowed --onedir --name AgroVista --icon "app\AgroVista.ico" --add-data "app\brand.png;." --add-data "app\PTF76F.ttf;." --add-data "examples;examples" --add-data "app\tiles.png;." --add-data "app\views.png;." --add-data "app\valley.png;." --add-data "app\PTF75F.ttf;." --paths app app\main.py || goto err
echo Result: dist\AgroVista\AgroVista.exe
pause
exit /b 0
:err
pause
exit /b 1
