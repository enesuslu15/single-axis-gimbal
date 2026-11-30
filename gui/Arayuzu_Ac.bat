@echo off
rem Gimbal arayüzünü konsol penceresi olmadan açar. Çift tıklayın.
cd /d "%~dp0"
start "" pythonw gimbal_gui.py
