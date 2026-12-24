@echo off
setlocal
cd /d "%~dp0"
"console\Quartet.exe" dilemma %*
if errorlevel 1 (
    if "%~1"=="" pause
    exit /b 1
)
