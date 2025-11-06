# ServiceNow AI Assistant - PowerShell Launcher
# Enhanced startup script with comprehensive checks and error handling

param(
    [switch]$SkipChecks,
    [switch]$Verbose,
    [string]$BackendPort = "5000",
    [string]$FrontendPort = "3000"
)

# Set error action preference
$ErrorActionPreference = "Stop"

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "  ServiceNow AI Assistant v2.0" -ForegroundColor Cyan
Write-Host "  Enhanced PowerShell Launcher" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# Function to write colored output
function Write-Status {
    param($Message, $Status = "Info")
    switch ($Status) {
        "Success" { Write-Host "✓ $Message" -ForegroundColor Green }
        "Error" { Write-Host "✗ $Message" -ForegroundColor Red }
        "Warning" { Write-Host "⚠ $Message" -ForegroundColor Yellow }
        "Info" { Write-Host "ℹ $Message" -ForegroundColor Cyan }
        default { Write-Host "$Message" -ForegroundColor White }
    }
}

# Function to check if port is available
function Test-Port {
    param($Port)
    try {
        $connection = Test-NetConnection -ComputerName "localhost" -Port $Port -WarningAction SilentlyContinue
        return -not $connection.TcpTestSucceeded
    } catch {
        return $true
    }
}

# Refresh environment variables
Write-Status "Refreshing environment variables..." "Info"
$env:Path = [System.Environment]::GetEnvironmentVariable("Path","Machine") + ";" + [System.Environment]::GetEnvironmentVariable("Path","User")

if (-not $SkipChecks) {
    Write-Host ""
    Write-Status "Running system checks..." "Info"
    
    # Check Python
    Write-Host "Checking Python..." -ForegroundColor Yellow
    try {
        $pythonVersion = python --version 2>$null
        if ($pythonVersion -match "Python (\d+)\.(\d+)") {
            $major = [int]$matches[1]
            $minor = [int]$matches[2]
            if ($major -ge 3 -and $minor -ge 8) {
                Write-Status "Python $pythonVersion installed" "Success"
            } else {
                Write-Status "Python version too old. Need 3.8+, found $pythonVersion" "Error"
                exit 1
            }
        }
    } catch {
        Write-Status "Python not found! Please install Python 3.8+" "Error"
        Write-Host "  Download from: https://python.org/downloads/" -ForegroundColor Yellow
        Read-Host "Press Enter to exit"
        exit 1
    }

    # Check Node.js
    Write-Host "Checking Node.js..." -ForegroundColor Yellow
    try {
        $nodeVersion = node --version 2>$null
        if ($nodeVersion -match "v(\d+)\.") {
            $major = [int]$matches[1]
            if ($major -ge 16) {
                Write-Status "Node.js $nodeVersion installed" "Success"
            } else {
                Write-Status "Node.js version too old. Need 16+, found $nodeVersion" "Error"
                exit 1
            }
        }
    } catch {
        Write-Status "Node.js not found!" "Error"
        Write-Host "  Download from: https://nodejs.org/" -ForegroundColor Yellow
        Write-Host "  After installation, restart your terminal" -ForegroundColor Yellow
        Read-Host "Press Enter to exit"
        exit 1
    }

    # Check config.py
    Write-Host "Checking configuration..." -ForegroundColor Yellow
    if (Test-Path "config.py") {
        Write-Status "Configuration file found" "Success"
        
        # Check if config has placeholder values
        $configContent = Get-Content "config.py" -Raw
        if ($configContent -match "your-instance.service-now.com" -or $configContent -match "your-username") {
            Write-Status "Configuration contains placeholder values" "Warning"
            Write-Host "  Please update config.py with your ServiceNow details" -ForegroundColor Yellow
        } else {
            Write-Status "Configuration appears to be customized" "Success"
        }
    } else {
        Write-Status "config.py not found!" "Error"
        Write-Host "  Please copy config.py.example to config.py and configure" -ForegroundColor Yellow
        Read-Host "Press Enter to exit"
        exit 1
    }

    # Check dependencies
    Write-Host "Checking Python dependencies..." -ForegroundColor Yellow
    try {
        python -c "import flask, requests, langchain" 2>$null
        Write-Status "Python dependencies installed" "Success"
    } catch {
        Write-Status "Python dependencies missing" "Warning"
        Write-Host "  Installing dependencies..." -ForegroundColor Yellow
        pip install -r requirements.txt
    }

    # Check frontend dependencies
    Write-Host "Checking frontend dependencies..." -ForegroundColor Yellow
    if (Test-Path "frontend/node_modules") {
        Write-Status "Frontend dependencies installed" "Success"
    } else {
        Write-Status "Frontend dependencies missing" "Warning"
        Write-Host "  Installing frontend dependencies..." -ForegroundColor Yellow
        Set-Location "frontend"
        npm install
        Set-Location ".."
    }

    # Check Ollama
    Write-Host "Checking Ollama..." -ForegroundColor Yellow
    try {
        $ollamaCheck = Invoke-WebRequest -Uri "http://localhost:11434" -Method Get -TimeoutSec 3 -ErrorAction Stop
        Write-Status "Ollama is running" "Success"
        
        # Check if model is available
        try {
            $modelCheck = ollama list 2>$null
            if ($modelCheck -match "llama3.2:1b") {
                Write-Status "AI model (llama3.2:1b) available" "Success"
            } else {
                Write-Status "AI model not found" "Warning"
                Write-Host "  Run: ollama pull llama3.2:1b" -ForegroundColor Yellow
            }
        } catch {
            Write-Status "Could not check Ollama models" "Warning"
        }
    } catch {
        Write-Status "Ollama is not running!" "Error"
        Write-Host "  Please start Ollama first:" -ForegroundColor Yellow
        Write-Host "  1. Open new terminal" -ForegroundColor Yellow
        Write-Host "  2. Run: ollama serve" -ForegroundColor Yellow
        Write-Host "  3. Run: ollama pull llama3.2:1b" -ForegroundColor Yellow
        Read-Host "Press Enter to exit"
        exit 1
    }

    # Check ports
    Write-Host "Checking ports..." -ForegroundColor Yellow
    if (Test-Port $BackendPort) {
        Write-Status "Port $BackendPort available for backend" "Success"
    } else {
        Write-Status "Port $BackendPort is already in use!" "Error"
        Write-Host "  Kill the process or use different port" -ForegroundColor Yellow
        exit 1
    }

    if (Test-Port $FrontendPort) {
        Write-Status "Port $FrontendPort available for frontend" "Success"
    } else {
        Write-Status "Port $FrontendPort is already in use!" "Error"
        Write-Host "  Kill the process or use different port" -ForegroundColor Yellow
        exit 1
    }
}

Write-Host ""
Write-Status "All checks passed! Starting services..." "Success"
Write-Host ""

# Start backend in new window
Write-Status "Starting Backend (Flask API)..." "Info"
$backendScript = @"
cd '$PSScriptRoot'
Write-Host '========================================' -ForegroundColor Green
Write-Host '  ServiceNow AI Assistant - Backend' -ForegroundColor Green
Write-Host '========================================' -ForegroundColor Green
Write-Host ''
Write-Host 'Starting Flask Backend on port $BackendPort...' -ForegroundColor Yellow
python backend/api.py
"@
Start-Process powershell -ArgumentList "-NoExit", "-Command", $backendScript

# Wait for backend to start
Write-Status "Waiting for backend to initialize..." "Info"
$backendReady = $false
$attempts = 0
$maxAttempts = 15

while (-not $backendReady -and $attempts -lt $maxAttempts) {
    Start-Sleep -Seconds 2
    try {
        $healthCheck = Invoke-WebRequest -Uri "http://localhost:$BackendPort/api/health" -Method Get -TimeoutSec 2 -ErrorAction Stop
        if ($healthCheck.StatusCode -eq 200) {
            $backendReady = $true
            Write-Status "Backend is ready!" "Success"
        }
    } catch {
        $attempts++
        Write-Host "." -NoNewline -ForegroundColor Yellow
    }
}

if (-not $backendReady) {
    Write-Status "Backend failed to start within 30 seconds" "Error"
    Write-Host "  Check the backend window for error messages" -ForegroundColor Yellow
    Read-Host "Press Enter to continue anyway"
}

# Start frontend in new window
Write-Status "Starting Frontend (React + Vite)..." "Info"
$frontendScript = @"
`$env:Path = [System.Environment]::GetEnvironmentVariable('Path','Machine') + ';' + [System.Environment]::GetEnvironmentVariable('Path','User')
cd '$PSScriptRoot\frontend'
Write-Host '========================================' -ForegroundColor Blue
Write-Host '  ServiceNow AI Assistant - Frontend' -ForegroundColor Blue
Write-Host '========================================' -ForegroundColor Blue
Write-Host ''
Write-Host 'Starting Vite Dev Server on port $FrontendPort...' -ForegroundColor Yellow
npm run dev
"@
Start-Process powershell -ArgumentList "-NoExit", "-Command", $frontendScript

# Wait for frontend to start
Write-Status "Waiting for frontend to initialize..." "Info"
Start-Sleep -Seconds 8

Write-Host ""
Write-Host "========================================" -ForegroundColor Green
Write-Host "  🚀 ServiceNow AI Assistant Started!" -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Green
Write-Host ""
Write-Host "📡 Backend API:  http://localhost:$BackendPort" -ForegroundColor Cyan
Write-Host "🌐 Frontend UI:  http://localhost:$FrontendPort" -ForegroundColor Cyan
Write-Host "🤖 AI Model:     llama3.2:1b (via Ollama)" -ForegroundColor Cyan
Write-Host ""
Write-Host "📚 Documentation: docs/README.md" -ForegroundColor Yellow
Write-Host "⚙️  Configuration: config.py" -ForegroundColor Yellow
Write-Host "🔧 Troubleshooting: docs/TROUBLESHOOTING.md" -ForegroundColor Yellow
Write-Host ""

# Open browser
Write-Status "Opening browser in 3 seconds..." "Info"
Start-Sleep -Seconds 3

try {
    Start-Process "http://localhost:$FrontendPort"
    Write-Status "Browser opened successfully" "Success"
} catch {
    Write-Status "Could not open browser automatically" "Warning"
    Write-Host "  Please manually open: http://localhost:$FrontendPort" -ForegroundColor Yellow
}

Write-Host ""
Write-Host "🎯 Quick Actions:" -ForegroundColor Magenta
Write-Host "  • Upload SOPs: http://localhost:$FrontendPort/upload-sop" -ForegroundColor White
Write-Host "  • Ask AI: http://localhost:$FrontendPort/ask-ai" -ForegroundColor White
Write-Host "  • Analytics: http://localhost:$FrontendPort/advanced-analytics" -ForegroundColor White
Write-Host ""
Write-Host "💡 Tips:" -ForegroundColor Magenta
Write-Host "  • Update config.py with your ServiceNow credentials" -ForegroundColor White
Write-Host "  • Check docs/CONFIG_GUIDE.md for all configuration options" -ForegroundColor White
Write-Host "  • Use Ctrl+C in the terminal windows to stop services" -ForegroundColor White
Write-Host ""

if ($Verbose) {
    Write-Host "🔍 System Information:" -ForegroundColor Magenta
    Write-Host "  • Python: $(python --version)" -ForegroundColor White
    Write-Host "  • Node.js: $(node --version)" -ForegroundColor White
    Write-Host "  • PowerShell: $($PSVersionTable.PSVersion)" -ForegroundColor White
    Write-Host "  • OS: $([System.Environment]::OSVersion.VersionString)" -ForegroundColor White
    Write-Host ""
}

Write-Host "Press any key to exit this launcher..." -ForegroundColor Gray
$null = $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown")

Write-Status "Launcher exited. Services continue running in background windows." "Info"
