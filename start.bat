@echo off
cd /d "%~dp0"
call venv\Scripts\activate.bat
python ndi_key_mouse.py
pause
