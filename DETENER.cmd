@echo off
setlocal
cd /d "%~dp0"
docker compose down
set "RESULT=%ERRORLEVEL%"
if "%RESULT%"=="0" echo Pensar y Crear Lab detenido. Los datos se conservan.
pause >nul
exit /b %RESULT%
