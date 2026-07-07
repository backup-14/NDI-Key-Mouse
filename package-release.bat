@echo off
chcp 65001 >nul
cd /d "%~dp0"

echo 正在生成发布包...

set "RELEASE=release\NDI-Key-Mouse-Setup"
if not exist "dist\NDI-Key-Mouse.exe" (
    echo 未找到 dist\NDI-Key-Mouse.exe，请先运行 build.bat 打包。
    pause
    exit /b 1
)

if exist "release" rd /s /q "release"
mkdir "%RELEASE%"

copy /Y "dist\NDI-Key-Mouse.exe" "%RELEASE%\"
copy /Y "installer\一键安装.bat" "%RELEASE%\"
copy /Y "installer\卸载.bat" "%RELEASE%\"
copy /Y "installer\使用说明.txt" "%RELEASE%\"

powershell -NoProfile -Command "Compress-Archive -Path 'release\NDI-Key-Mouse-Setup\*' -DestinationPath 'release\NDI-Key-Mouse-Setup.zip' -Force"

echo.
echo 发布包已生成:
echo   文件夹: %RELEASE%
echo   压缩包: release\NDI-Key-Mouse-Setup.zip
echo.
echo 将 zip 复制到目标电脑，解压后双击「一键安装.bat」即可。
pause
