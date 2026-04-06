@echo off
chcp 65001 >nul 2>&1
title Base Follow Bot - EXE Olusturucu

echo.
echo   ╔══════════════════════════════════╗
echo   ║    EXE Dosyasi Olusturuluyor     ║
echo   ╚══════════════════════════════════╝
echo.

:: Python kontrolü
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo   [!] Oncelikle Baslat.bat dosyasini calistir!
    pause
    exit /b
)

echo   PyInstaller kuruluyor...
pip install pyinstaller >nul 2>&1

echo   EXE olusturuluyor (bu birkaç dakika surebilir)...
echo.

pyinstaller --onefile --windowed --name "BaseFollowBot" ^
    --add-data "web;web" ^
    --add-data "templates;templates" ^
    --icon=NONE ^
    --hidden-import=flask ^
    --hidden-import=webview ^
    --hidden-import=cv2 ^
    --hidden-import=numpy ^
    app.py

if %errorlevel% equ 0 (
    echo.
    echo   ╔══════════════════════════════════╗
    echo   ║         BASARILI!                ║
    echo   ╚══════════════════════════════════╝
    echo.
    echo   EXE dosyasi: dist\BaseFollowBot.exe
    echo.
    echo   Bu dosyayi istedigin yere kopyalayabilirsin.
    echo   Calistirmak icin cift tikla!
    echo.
) else (
    echo.
    echo   [!] EXE olusturma basarisiz oldu.
    echo.
)

pause
