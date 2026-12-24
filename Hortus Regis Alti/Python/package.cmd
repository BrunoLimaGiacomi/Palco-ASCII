@echo off
chcp 65001 >nul
cd /d "%~dp0"
python -m PyInstaller --onefile --windowed --noconfirm --distpath . --name "Hortus Regis Alti" player.py
