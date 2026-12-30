@echo off
title RexMonster
python --version >nul 2>&1 || (echo Python install karo: https://python.org & pause & exit)
pip install -r requirements.txt
python rexmonster.py
pause
