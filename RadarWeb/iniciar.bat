@echo off
chcp 65001 >nul
title Radar TSR20 - Servidor Web
color 0A

echo ==================================================
echo 🚦 Radar TSR20 - Panel de Configuración Web
echo ==================================================
echo.
echo.

REM Verificar si Python está instalado
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Error: Python no está instalado.
    echo.
    echo Por favor, descarga e instala Python desde:
    echo https://www.python.org/downloads/
    echo.
    echo Asegúrate de marcar "Add Python to PATH" durante la instalación.
    echo.
    pause
    exit /b 1
)

REM Verificar dependencias
echo 📦 Verificando dependencias...
pip show flask >nul 2>&1
if errorlevel 1 (
    echo 📥 Instalando Flask...
    pip install flask
    if errorlevel 1 (
        echo ❌ Error instalando Flask.
        pause
        exit /b 1
    )
)

pip show pyserial >nul 2>&1
if errorlevel 1 (
    echo 📥 Instalando PySerial...
    pip install pyserial
    if errorlevel 1 (
        echo ❌ Error instalando PySerial.
        pause
        exit /b 1
    )
)

echo ✅ Dependencias verificadas.
echo.
echo 🌐 El servidor se iniciará en breve...
echo.
echo   Para acceder al panel:
echo   → Abre tu navegador web
echo   → Escribe: http://localhost:5000
echo.
echo   Para detener el servidor:
echo   → Presiona Ctrl+C en esta ventana
echo.
echo ==================================================
echo.

REM Ejecutar el servidor
python radar_server.py

if errorlevel 1 (
    echo.
    echo ❌ El servidor tuvo un error.
    pause
)
