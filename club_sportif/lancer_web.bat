@echo off
chcp 65001 >nul
cd /d "%~dp0"
py -V:3.15 -m pip install flask fpdf2
py -V:3.15 app.py
pause