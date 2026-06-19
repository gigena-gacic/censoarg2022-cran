@echo off
echo ========================================================
echo Iniciando Dashboard del Censo Nacional 2022 (Argentina)
echo ========================================================
echo.

:: Buscar el comando de python
set PYTHON_CMD=python
python --version >nul 2>&1
if %ERRORLEVEL% EQU 0 goto found_python

set PYTHON_CMD=py
py --version >nul 2>&1
if %ERRORLEVEL% EQU 0 goto found_python

if exist "%LOCALAPPDATA%\Programs\Python\Python311\python.exe" (
    set "PYTHON_CMD=%LOCALAPPDATA%\Programs\Python\Python311\python.exe"
    goto found_python
)

echo ERROR: No se encontro Python en el PATH del sistema.
echo Por favor agregalo al PATH o verifica tu instalacion.
pause
exit /b 1

:found_python
echo Usando ejecutable: "%PYTHON_CMD%"

:: Crear entorno virtual si no existe
if exist ".venv\Scripts\activate.bat" goto activate_venv

echo Creando entorno virtual aislado...
"%PYTHON_CMD%" -m venv .venv

:activate_venv
call .venv\Scripts\activate.bat

echo Verificando dependencias (puede tardar un poco)...
python -m pip install --upgrade pip >nul 2>&1
pip install geopandas pyarrow pandas >nul 2>&1

echo.
echo Generando datos geoespaciales web-optimizados (si hay cambios)...
python scripts\generar_visor.py

echo.
echo Lanzando Visor Estático...
python visor\servir.py
pause
