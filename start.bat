@echo off
echo ========================================
echo  Discord Combat Bot - Iniciando...
echo ========================================
echo.

REM Verificar si Python está instalado
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python no esta instalado o no esta en el PATH
    echo Por favor instala Python 3.8 o superior desde python.org
    pause
    exit /b 1
)

REM Verificar si las dependencias están instaladas
pip show discord.py >nul 2>&1
if errorlevel 1 (
    echo Instalando dependencias...
    pip install -r requirements.txt
    echo.
)

REM Ejecutar el bot
echo Iniciando bot...
echo.
python main.py

pause
