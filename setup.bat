@echo off
echo ============================================
echo   Procrastination Detector - Setup
echo ============================================
echo.

where python >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python not found. Install Python 3.10+ and add it to PATH.
    pause
    exit /b 1
)

echo Creating virtual environment...
if not exist venv (
    python -m venv venv
    if errorlevel 1 (
        echo ERROR: Failed to create venv.
        pause
        exit /b 1
    )
) else (
    echo venv already exists, skipping creation.
)

echo Upgrading pip...
venv\Scripts\python.exe -m pip install --upgrade pip

echo.
echo Installing PySide6 (large download, please be patient)...
venv\Scripts\pip.exe install --timeout 600 --retries 3 PySide6>=6.6.0
if errorlevel 1 (
    echo ERROR: PySide6 install failed. Check your internet connection.
    pause
    exit /b 1
)

echo Installing psutil and pywin32...
venv\Scripts\pip.exe install --timeout 300 psutil>=5.9.0 pywin32>=306
if errorlevel 1 (
    echo ERROR: Failed to install remaining packages.
    pause
    exit /b 1
)

echo.
echo ============================================
echo   Setup complete!
echo   Run 'run.bat' to launch the app.
echo ============================================
pause
