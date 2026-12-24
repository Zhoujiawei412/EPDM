@echo off
setlocal
cd /d "%~dp0"
set "PY=%USERPROFILE%\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe"
if not exist "%PY%" set "PY=python"
if "%~1"=="" (
 echo Drag a B3 JSON file onto this command file.
) else (
 "%PY%" build.py "%~f1"
)
pause
