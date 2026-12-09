@echo off
chcp 65001 >nul
cd /d "%~dp0"
title Neon Race 2D - Lanzador

where py >nul 2>nul
if not errorlevel 1 (
    set "PY=py"
) else (
    where python >nul 2>nul
    if errorlevel 1 goto no_python
    set "PY=python"
)

if not exist ".venv\Scripts\python.exe" (
    echo Creando entorno virtual...
    %PY% -m venv .venv
    if errorlevel 1 goto error
)

echo Instalando/verificando pygame...
".venv\Scripts\python.exe" -m pip install --upgrade pip >nul
".venv\Scripts\python.exe" -m pip install -r requirements.txt
if errorlevel 1 goto error

echo.
echo Iniciando Neon Race 2D...
".venv\Scripts\python.exe" Juego.py
if errorlevel 1 goto error

exit /b 0

:no_python
echo.
echo No se encontro Python.
choice /c SN /m "Deseas instalar Python 3.12 automaticamente usando winget"
if errorlevel 2 goto manual_python
echo.
echo Instalando Python 3.12 con winget...
winget install -e --id Python.Python.3.12 --accept-package-agreements --accept-source-agreements
if errorlevel 1 goto error
echo.
echo Instalacion de Python 3.12 completada.
echo Cierra esta ventana y vuelve a abrir INICIAR_WINDOWS.bat para cargar el nuevo PATH.
echo.
pause
exit /b 0

:manual_python
echo.
echo Instala Python 3.10 o superior desde https://www.python.org/downloads/
echo Marca la opcion "Add Python to PATH" durante la instalacion.
echo.
pause
exit /b 1

:error
echo.
echo Ocurrio un error. Revisa los mensajes anteriores.
pause
exit /b 1

