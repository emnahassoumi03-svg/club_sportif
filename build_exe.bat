@echo off
cd /d "%~dp0"
set PYVER=3.15
py -V:%PYVER% -m pip install fpdf2 pyinstaller
py -V:%PYVER% -m PyInstaller --onefile --name ClubSportif --collect-all fpdf main.py
echo.
echo Executable cree : dist\ClubSportif.exe
pause
