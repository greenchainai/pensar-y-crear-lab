@echo off
setlocal
cd /d "%~dp0"
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%~dp0scripts\start.ps1" %*
set "RESULT=%ERRORLEVEL%"
echo.
if not "%RESULT%"=="0" echo El arranque no ha terminado correctamente. Revisa el mensaje anterior.
echo Pulsa una tecla para cerrar esta ventana.
pause >nul
exit /b %RESULT%
