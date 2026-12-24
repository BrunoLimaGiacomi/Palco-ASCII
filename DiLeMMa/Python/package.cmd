@echo off
setlocal
cd /d "%~dp0"
call setup.cmd
if errorlevel 1 exit /b 1
".venv\Scripts\python.exe" -m pip install --only-binary=:all: pyinstaller==6.22.3
if errorlevel 1 exit /b 1
".venv\Scripts\python.exe" -m PyInstaller --onefile --windowed --noconfirm --name "DiLeMMa" --add-data "dilemma.tsv;." --distpath . --log-level WARN "DiLeMMa.py"
exit /b %errorlevel%
