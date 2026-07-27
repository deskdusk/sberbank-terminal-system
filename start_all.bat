@echo off
chcp 65001 >nul
echo =================================
echo  🏦 ЗАПУСК СИСТЕМЫ СБЕРБАНК
echo =================================
echo.

if not exist "shared_database" mkdir shared_database
if not exist "terminal" mkdir terminal
if not exist "web_interface" mkdir web_interface

echo.
echo 1. Запускаем API банкомата (порт 5001)...
start "API Банкомата" /min python terminal/terminal_api.py
timeout /t 3 /nobreak >nul

echo 2. Запускаем веб-интерфейс (порт 5000)...
start "Веб-интерфейс" /min python web_interface/app.py
timeout /t 3 /nobreak >nul

echo 3. Запускаем банкомат...
start "Банкомат Сбера" python terminal/terminal.py

echo.
echo =================================
echo ✅ ВСЕ СЕРВИСЫ ЗАПУЩЕНЫ!
echo =================================
echo.
echo 📱 Веб-интерфейс: http://localhost:5000
echo 🏧 API Банкомата: http://localhost:5001/api/terminal/status
echo 🖥️ Банкомат запущен в новом окне
echo.
echo 📝 Тестовые карты:
echo   1111222233334444 | PIN: 1234
echo   5555666677778888 | PIN: 5678
echo   9999000011112222 | PIN: 9012
echo   4444555566667777 | PIN: 3456
echo   7777888899990000 | PIN: 7890
echo.
echo =================================
echo.
pause