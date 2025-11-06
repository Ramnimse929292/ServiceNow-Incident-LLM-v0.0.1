@echo off
echo ========================================
echo   ServiceNow AI Assistant
echo ========================================
echo.

REM Add Node.js to PATH
set "PATH=C:\Program Files\nodejs;%PATH%"

REM Check if config.py exists
if not exist "config.py" (
    echo Error: config.py not found!
    echo Please copy config.py.example to config.py and configure your ServiceNow settings.
    echo.
    pause
    exit /b 1
)

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo Error: Python is not installed or not in PATH
    echo Please install Python 3.8+ from https://python.org/downloads/
    pause
    exit /b 1
)

REM Check if Node.js is installed
node --version >nul 2>&1
if errorlevel 1 (
    echo Error: Node.js is not installed or not in PATH
    echo Please install Node.js 16+ from https://nodejs.org/
    pause
    exit /b 1
)

REM Check if dependencies are installed
if not exist "frontend\node_modules" (
    echo Installing frontend dependencies...
    cd frontend
    npm install
    cd ..
)

echo Checking Ollama...
curl -s http://localhost:11434 >nul 2>&1
if errorlevel 1 (
    echo ERROR: Ollama is not running!
    echo Please start Ollama first: ollama serve
    pause
    exit /b 1
)
echo OK: Ollama is running

echo Starting backend server...
start /B cmd /c "cd /d "%~dp0backend" && python api.py > backend.log 2>&1"

echo Waiting for backend to start...
timeout /t 5 /nobreak >nul

echo Starting frontend server...
cd /d "%~dp0frontend"
npm run dev
echo.
echo ========================================
echo  ServiceNow AI Assistant Started!
echo ========================================
echo  Frontend: http://localhost:3000
echo  Backend:  http://localhost:5000
echo  
echo  Backend is running in background
echo  Press Ctrl+C to stop all services
echo ========================================
echo.

echo Backend:  http://localhost:5000
echo Frontend: http://localhost:3000
echo.
echo Opening browser in 5 seconds...
timeout /t 5 /nobreak >nul

start http://localhost:3000

echo.
echo Press any key to exit...
pause >nul
