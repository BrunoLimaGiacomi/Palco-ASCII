@echo off
setlocal
set "player=%~dp0Execute.SingAlone(Me)\bin\Release\Execute.SingAlone(Me).exe"
if not exist "%player%" (
    powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%~dp0build.ps1"
    if errorlevel 1 goto failed
)
"%player%" %*
if errorlevel 1 goto failed
exit /b 0
:failed
if "%~1"=="" pause
exit /b 1
