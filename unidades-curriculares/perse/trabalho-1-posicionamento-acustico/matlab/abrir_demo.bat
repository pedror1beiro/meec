@echo off
rem Abre o MATLAB nesta pasta e corre a demo_interativa.
rem Usado pelo botao "Abrir a demo no MATLAB" do slide 14 da apresentacao.
title Demo PERSE
cd /d "%~dp0"
set "ML=matlab"
where matlab >nul 2>nul
if errorlevel 1 set "ML=C:\Program Files\MATLAB\R2023b\bin\matlab.exe"
if not "%ML%"=="matlab" if not exist "%ML%" goto naoha
echo.
echo   A abrir o MATLAB com a demo_interativa...
echo   O MATLAB demora uns 20-30 segundos a aparecer.
echo.
start "" "%ML%" -sd "%~dp0." -r "demo_interativa"
timeout /t 8 >nul
exit /b
:naoha
echo MATLAB nao encontrado. Abra o MATLAB nesta pasta e escreva: demo_interativa
pause
