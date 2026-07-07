@echo off
chcp 65001 >nul
setlocal EnableDelayedExpansion

echo ========================================
echo   NDI Key Mouse Overlay  一键安装
echo ========================================
echo.

set "INSTALL_DIR=%LOCALAPPDATA%\NDI-Key-Mouse"
set "EXE_NAME=NDI-Key-Mouse.exe"
set "SOURCE=%~dp0%EXE_NAME%"

if not exist "%SOURCE%" (
    echo [错误] 找不到 %EXE_NAME%
    echo 请确保安装包内包含该文件后再运行本脚本。
    pause
    exit /b 1
)

echo [1/5] 创建安装目录...
if not exist "%INSTALL_DIR%" mkdir "%INSTALL_DIR%"

echo [2/5] 复制程序文件...
copy /Y "%SOURCE%" "%INSTALL_DIR%\%EXE_NAME%" >nul

echo [3/5] 创建桌面快捷方式...
powershell -NoProfile -Command ^
  "$s=(New-Object -ComObject WScript.Shell).CreateShortcut([Environment]::GetFolderPath('Desktop') + '\NDI Key Mouse.lnk');" ^
  "$s.TargetPath='%INSTALL_DIR%\%EXE_NAME%';" ^
  "$s.WorkingDirectory='%INSTALL_DIR%';" ^
  "$s.Description='键盘鼠标 Overlay 服务 (端口 8765)';" ^
  "$s.Save()"

echo [4/5] 创建开始菜单快捷方式...
set "START_MENU=%APPDATA%\Microsoft\Windows\Start Menu\Programs\NDI Key Mouse"
if not exist "!START_MENU!" mkdir "!START_MENU!"
powershell -NoProfile -Command ^
  "$s=(New-Object -ComObject WScript.Shell).CreateShortcut('!START_MENU!\NDI Key Mouse.lnk');" ^
  "$s.TargetPath='%INSTALL_DIR%\%EXE_NAME%';" ^
  "$s.WorkingDirectory='%INSTALL_DIR%';" ^
  "$s.Save()"
powershell -NoProfile -Command ^
  "$s=(New-Object -ComObject WScript.Shell).CreateShortcut('!START_MENU!\卸载 NDI Key Mouse.lnk');" ^
  "$s.TargetPath='%~dp0卸载.bat';" ^
  "$s.WorkingDirectory='%~dp0';" ^
  "$s.Save()"

echo [5/5] 添加防火墙规则 (端口 8765)...
netsh advfirewall firewall delete rule name="NDI Key Mouse Overlay" >nul 2>&1
netsh advfirewall firewall add rule name="NDI Key Mouse Overlay" dir=in action=allow protocol=TCP localport=8765 >nul 2>&1
if errorlevel 1 (
    echo       防火墙规则添加失败，可忽略；TriCaster 同机访问不受影响。
) else (
    echo       防火墙规则已添加。
)

echo.
echo ========================================
echo   安装完成！
echo ========================================
echo.
echo 安装位置: %INSTALL_DIR%
echo 访问地址: http://127.0.0.1:8765/
echo TriCaster Browser 填: http://本机IP:8765/
echo.
echo 提示: 若按键无反应，请右键快捷方式 -^> 以管理员身份运行
echo.

set /p RUN_NOW=是否立即启动服务? (Y/N): 
if /i "%RUN_NOW%"=="Y" (
    start "" "%INSTALL_DIR%\%EXE_NAME%"
    echo 服务已启动，请在浏览器打开 http://127.0.0.1:8765/
)

echo.
pause
