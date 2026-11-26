@echo off
setlocal
rem Integracion actual: Overlay, Animations 1.4.2 y nuevas metricas de postpartido.
title Piruleta Studio 0.8.7
cd /d "%~dp0"
if exist "%~dp0portable\Piruleta Studio\Piruleta Studio.exe" (
    start "Piruleta Studio 0.8.7" "%~dp0portable\Piruleta Studio\Piruleta Studio.exe"
    exit /b
)
if exist "C:\Python313\pythonw.exe" (
    start "Piruleta Studio 0.8.7" "C:\Python313\pythonw.exe" -B -E "%~dp0launcher.py"
    exit /b
)
where pythonw.exe >nul 2>&1
if not errorlevel 1 (
    start "Piruleta Studio 0.8.7" pythonw.exe -B -E "%~dp0launcher.py"
    exit /b
)
python -B -E "%~dp0launcher.py"
if errorlevel 1 pause