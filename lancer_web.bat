@echo off
chcp 65001 >nul
cd /d "%~dp0"
py -m pip install flask fpdf2
py app.py
pause
