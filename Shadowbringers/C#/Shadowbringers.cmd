@echo off
setlocal
cd /d "%~dp0"
"console\Player.exe" %*
if errorlevel 1 (
 if "%~1"=="" pause
 exit /b 1
)
