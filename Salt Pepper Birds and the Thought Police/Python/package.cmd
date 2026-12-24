@echo off
chcp 65001 >nul
cd /d "%~dp0"
python -m PyInstaller --onefile --windowed --noconfirm --distpath . --name "Salt Pepper Birds and the Thought Police" player.py
