@echo off
chcp 65001 >nul 2>&1
title Base Follow Bot

echo.
echo   ╔══════════════════════════════════╗
echo   ║      Base Follow Bot v1.0        ║
echo   ╚══════════════════════════════════╝
echo.

:: Python kontrolü
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo   [!] Python bulunamadi!
    echo.
    echo   Python'u indirmek icin asagidaki link aciliyor...
    echo   Kurulumda "Add Python to PATH" kutusunu isaretlemeyi unutma!
    echo.
    start https://www.python.org/downloads/
    echo   Python kurduktan sonra bu dosyaya tekrar cift tikla.
    echo.
    pause
    exit /b
)

echo   [OK] Python bulundu.

:: İlk çalıştırma mı kontrol et
if not exist ".installed" (
    echo.
    echo   Ilk calistirma - gerekli paketler kuruluyor...
    echo   (Bu islem sadece bir kez yapilir, birkaç dakika surebilir)
    echo.
    pip install flask pywebview opencv-python numpy >nul 2>&1
    if %errorlevel% neq 0 (
        echo   [!] Paket kurulumu basarisiz. Internet baglantin var mi?
        pause
        exit /b
    )
    echo ok > .installed
    echo   [OK] Paketler kuruldu!
)

echo   [OK] Uygulama baslatiliyor...
echo.

:: ADB kontrolü (BlueStacks ile gelir genelde)
where adb >nul 2>&1
if %errorlevel% neq 0 (
    :: BlueStacks'in kendi ADB'sini dene
    if exist "C:\Program Files\BlueStacks_nxt\HD-Adb.exe" (
        set "PATH=%PATH%;C:\Program Files\BlueStacks_nxt"
        copy "C:\Program Files\BlueStacks_nxt\HD-Adb.exe" "C:\Program Files\BlueStacks_nxt\adb.exe" >nul 2>&1
    )
)

:: Uygulamayı başlat
python app.py

if %errorlevel% neq 0 (
    echo.
    echo   [!] Uygulama hatasi olustu.
    echo   BlueStacks'in acik olduguna emin ol.
    echo.
    pause
)
