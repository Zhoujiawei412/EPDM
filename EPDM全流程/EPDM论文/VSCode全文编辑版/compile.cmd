@echo off
cd /d "%~dp0"
for %%i in (1 2) do (
 xelatex -synctex=1 -interaction=nonstopmode -halt-on-error EPDM.tex
 if errorlevel 1 (pause & exit /b 1)
)
echo Updated EPDM.pdf
pause
