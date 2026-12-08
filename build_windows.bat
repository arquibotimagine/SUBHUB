@echo off
cd /d "%~dp0"
call .venv\Scripts\activate.bat
pip install pyinstaller
pyinstaller --noconfirm --windowed --name SUBHUB --collect-all PySide6 main.py
echo EXE: dist\SUBHUB\SUBHUB.exe
pause
