@echo off
setlocal
cd /d "%~dp0"

if not exist ".venv_subhub_nueva\Scripts\python.exe" (
    echo ERROR: Primero ejecuta 01_instalar_subhub_nuevo.bat
    pause
    exit /b 1
)

if not exist "main.py" (
    echo ERROR: No encuentro main.py en esta carpeta.
    echo Este archivo BAT debe estar junto a main.py.
    pause
    exit /b 1
)

".venv_subhub_nueva\Scripts\python.exe" main.py
if errorlevel 1 (
    echo.
    echo SUBHUB termino con un error. Copia el mensaje anterior.
    pause
)
