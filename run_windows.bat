@echo off
setlocal
echo ==========================================
echo Gesture Portal AR - Windows Launcher
echo ==========================================
echo.

where py >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python launcher was not found.
    echo Install Python from python.org and enable "Add Python to PATH".
    pause
    exit /b 1
)

echo Checking Python...
py --version
if errorlevel 1 (
    echo ERROR: Python could not be started.
    pause
    exit /b 1
)

if not exist .venv (
    echo Creating virtual environment...
    py -m venv .venv
    if errorlevel 1 (
        echo ERROR: Could not create virtual environment.
        pause
        exit /b 1
    )
)

call .venv\Scripts\activate.bat
if errorlevel 1 (
    echo ERROR: Could not activate virtual environment.
    pause
    exit /b 1
)

python --version
echo.
echo Installing/updating dependencies...
python -m pip install --upgrade pip
if errorlevel 1 (
    echo ERROR: pip upgrade failed.
    pause
    exit /b 1
)

python -m pip install -r requirements.txt
if errorlevel 1 (
    echo.
    echo ERROR: Dependency installation failed.
    echo Check the error above.
    pause
    exit /b 1
)

echo.
echo Starting Gesture Portal AR...
echo.
python main.py
set EXITCODE=%ERRORLEVEL%

echo.
if not "%EXITCODE%"=="0" echo Program exited with code %EXITCODE%.
pause
exit /b %EXITCODE%
