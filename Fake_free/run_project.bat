@echo off
echo ==========================================
echo      Fake-Free Job Platform Launcher
echo ==========================================

echo [1/3] Installing dependencies...
pip install -r requirements.txt
if %errorlevel% neq 0 (
    echo [ERROR] Failed to install dependencies. Please ensure Python and pip are installed and added to PATH.
    pause
    exit /b
)

echo [2/3] Initializing database...
python populate_db.py
if %errorlevel% neq 0 (
    echo [ERROR] Failed to populate database.
    pause
    exit /b
)

echo [3/3] Starting Flask Server...
echo.
echo Application will run at: http://127.0.0.1:5000
echo Press Ctrl+C to stop the server.
echo.
python app.py > server_log.txt 2>&1

if %errorlevel% neq 0 (
    echo [ERROR] Server crashed! Check server_log.txt for details.
    type server_log.txt
)

pause
