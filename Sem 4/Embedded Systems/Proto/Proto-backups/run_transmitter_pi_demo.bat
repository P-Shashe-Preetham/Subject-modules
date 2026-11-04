@echo off
title Raspberry Pi Stream Transmitter (Simulated)
cd /d "%~dp0"
chcp 65001 >nul
call .\.venv\Scripts\activate.bat
python stream_sender_pi.py
pause
