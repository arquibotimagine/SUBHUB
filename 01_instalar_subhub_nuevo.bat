@echo off
setlocal
cd /d "%~dp0"

echo ==========================================
echo SUBHUB - Instalador de dependencias NUEVO
echo ==========================================
echo.

if not exist "main.py" (
    echo ERROR: No encuentro main.py en esta carpeta.
    echo Copia este archivo BAT y requirements_subhub_nuevo.txt
    echo dentro de la carpeta donde esta main.py.
    pause
    exit /b 1
)

if not exist ".venv_subhub_nueva\Scripts\python.exe" (
    echo Creando un entorno virtual nuevo...
    py -3 -m venv .venv_subhub_nueva
    if errorlevel 1 (
        echo ERROR: No se pudo crear el entorno virtual.
        echo Comprueba que Python 3 este instalado y disponible con el comando py.
        pause
        exit /b 1
    )
)

echo.
echo Actualizando pip en el entorno nuevo...
".venv_subhub_nueva\Scripts\python.exe" -m pip install --upgrade pip
if errorlevel 1 (
    echo ERROR al actualizar pip.
    pause
    exit /b 1
)

echo.
echo Instalando dependencias desde requirements_subhub_nuevo.txt...
".venv_subhub_nueva\Scripts\python.exe" -m pip install -r requirements_subhub_nuevo.txt
if errorlevel 1 (
    echo ERROR al instalar dependencias. Copia el mensaje y envialo.
    pause
    exit /b 1
)

echo.
echo INSTALACION COMPLETADA.
echo Para abrir SUBHUB, ejecuta 02_iniciar_subhub_nuevo.bat
pause
