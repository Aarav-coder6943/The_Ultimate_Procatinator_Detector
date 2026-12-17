@echo off
if not exist venv\Scripts\python.exe (
    echo Virtual environment not found. Running setup first...
    call setup.bat
)
venv\Scripts\python.exe run.py
