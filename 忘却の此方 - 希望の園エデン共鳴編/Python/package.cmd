@echo off
chcp 65001 >nul
cd /d "%~dp0"
python -m PyInstaller --onefile --windowed --noconfirm --distpath . --name "忘却の此方 - 希望の園エデン共鳴編" player.py
