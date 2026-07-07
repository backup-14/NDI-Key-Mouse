@echo off
cd /d "%~dp0"
call venv\Scripts\activate.bat

echo 安装打包依赖...
pip install pyinstaller -q

echo 开始打包，请稍候...
pyinstaller --noconfirm --clean ^
  --name "NDI-Key-Mouse" ^
  --console ^
  --onefile ^
  --collect-all uvicorn ^
  --collect-all fastapi ^
  --collect-all starlette ^
  --collect-all websockets ^
  --collect-all anyio ^
  --collect-submodules pynput ^
  --hidden-import=pynput.keyboard._win32 ^
  --hidden-import=pynput.mouse._win32 ^
  ndi_key_mouse.py

if exist "dist\NDI-Key-Mouse.exe" (
    echo.
    echo 打包成功: dist\NDI-Key-Mouse.exe
) else (
    echo.
    echo 打包失败，请检查上方错误信息。
)
pause
