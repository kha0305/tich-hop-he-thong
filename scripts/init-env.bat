@echo off
setlocal
chcp 65001 >nul
pushd "%~dp0.."

"%SystemRoot%\System32\WindowsPowerShell\v1.0\powershell.exe" -NoProfile -ExecutionPolicy Bypass -File "%~dp0init-env.ps1" %*
set "EXIT_CODE=%errorlevel%"

popd
if "%~1"=="" goto :interactive
echo(%* | "%SystemRoot%\System32\findstr.exe" /I "NonInteractive" >nul
if "%errorlevel%"=="0" exit /b %EXIT_CODE%
:interactive
if not "%EXIT_CODE%"=="0" (
    echo Khoi tao .env that bai ^(ma loi %EXIT_CODE%^).
)
pause
exit /b %EXIT_CODE%
