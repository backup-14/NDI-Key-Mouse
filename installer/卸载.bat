@echo off
chcp 65001 >nul

echo ========================================
echo   NDI Key Mouse Overlay  卸载
echo ========================================
echo.

set "INSTALL_DIR=%LOCALAPPDATA%\NDI-Key-Mouse"

taskkill /F /IM NDI-Key-Mouse.exe >nul 2>&1

if exist "%INSTALL_DIR%" (
    echo 删除程序文件...
    rd /s /q "%INSTALL_DIR%"
)

echo 删除快捷方式...
del /f /q "%USERPROFILE%\Desktop\NDI Key Mouse.lnk" >nul 2>&1
rd /s /q "%APPDATA%\Microsoft\Windows\Start Menu\Programs\NDI Key Mouse" >nul 2>&1

echo 删除防火墙规则...
netsh advfirewall firewall delete rule name="NDI Key Mouse Overlay" >nul 2>&1

echo.
echo 卸载完成。
pause
