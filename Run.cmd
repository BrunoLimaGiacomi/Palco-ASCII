@echo off
setlocal
if not exist "%~dp0.venv\Scripts\python.exe" (
    call "%~dp0setup.cmd"
    if errorlevel 1 goto failed
)
"%~dp0.venv\Scripts\python.exe" "%~dp0player.py" %*
if not errorlevel 1 exit /b 0
:failed
pause
exit /b 1
