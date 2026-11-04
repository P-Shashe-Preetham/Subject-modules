@echo off
title Sign Language Interpreter - Stream Receiver
cd /d "%~dp0"
chcp 65001 >nul
call .\.venv\Scripts\activate.bat
python stream_receiver_laptop.py
pause
