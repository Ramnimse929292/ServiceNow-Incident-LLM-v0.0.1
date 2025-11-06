# 🌍 Cross-Platform Setup Guide - ServiceNow AI Assistant

This guide provides step-by-step instructions for setting up the ServiceNow AI Assistant on **Windows**, **Linux**, and **macOS**.

## 📋 Prerequisites (All Platforms)

Before starting, ensure you have:
- **ServiceNow Instance** (Developer or Production access)
- **ServiceNow User Account** with incident read permissions
- **Internet connection** for downloading dependencies
- **Administrator/sudo privileges** for software installation

---

## 🖥️ Windows Setup

### **Step 1: Install Prerequisites**

#### **Install Python 3.8+**
```powershell
# Download from https://python.org/downloads/
# During installation, check "Add Python to PATH"
# Verify installation:
python --version
pip --version
```

#### **Install Node.js 16+**
```powershell
# Download from https://nodejs.org/
# Choose LTS version
# Verify installation:
node --version
npm --version
```

#### **Install Git**
```powershell
# Download from https://git-scm.com/download/win
# Verify installation:
git --version
```

#### **Install Ollama**
```powershell
# Download from https://ollama.ai/
# Run installer and follow prompts
# Verify installation:
ollama --version
```

### **Step 2: Clone and Setup Project**

```powershell
# Clone repository
git clone <repository-url>
cd servicenow-ai-assistant

# Install Python dependencies
pip install -r requirements.txt

# Install frontend dependencies
cd frontend
npm install
cd ..

# Configure application
copy config.py.example config.py
# Edit config.py with your ServiceNow details
```

### **Step 3: Setup Ollama Model**

```powershell
# Start Ollama service
ollama serve

# In new PowerShell window, pull AI model
ollama pull llama3.2:1b

# Test model
ollama run llama3.2:1b "Hello, how are you?"
```

### **Step 4: Start Application**

#### **Option A: Use Startup Script (Recommended)**
```powershell
# Use provided batch file
start.bat
```

#### **Option B: Manual Start**
```powershell
# Terminal 1: Start backend
python backend/api.py

# Terminal 2: Start frontend
cd frontend
npm run dev
```

### **Step 5: Access Application**
- **Frontend**: http://localhost:3000
- **Backend API**: http://localhost:5000

---

## 🐧 Linux Setup

### **Step 1: Install Prerequisites**

#### **Ubuntu/Debian:**
```bash
# Update package list
sudo apt update

# Install Python and pip
sudo apt install python3 python3-pip python3-venv

# Install Node.js and npm
curl -fsSL https://deb.nodesource.com/setup_lts.x | sudo -E bash -
sudo apt install nodejs

# Install Git
sudo apt install git

# Verify installations
python3 --version
pip3 --version
node --version
npm --version
git --version
```

#### **CentOS/RHEL/Fedora:**
```bash
# Install Python and pip
sudo dnf install python3 python3-pip

# Install Node.js and npm
sudo dnf install nodejs npm

# Install Git
sudo dnf install git

# Verify installations
python3 --version
pip3 --version
node --version
npm --version
```

#### **Install Ollama:**
```bash
# Install Ollama
curl -fsSL https://ollama.ai/install.sh | sh

# Verify installation
ollama --version
```

### **Step 2: Clone and Setup Project**

```bash
# Clone repository
git clone <repository-url>
cd servicenow-ai-assistant

# Create virtual environment (recommended)
python3 -m venv venv
source venv/bin/activate

# Install Python dependencies
pip3 install -r requirements.txt

# Install frontend dependencies
cd frontend
npm install
cd ..

# Configure application
cp config.py.example config.py
# Edit config.py with your ServiceNow details
nano config.py  # or use your preferred editor
```

### **Step 3: Setup Ollama Model**

```bash
# Start Ollama service
ollama serve &

# Pull AI model
ollama pull llama3.2:1b

# Test model
ollama run llama3.2:1b "Hello, how are you?"
```

### **Step 4: Create Startup Script**

```bash
# Create startup script
cat > start.sh << 'EOF'
#!/bin/bash
echo "Starting ServiceNow AI Assistant..."

# Activate virtual environment if using one
if [ -d "venv" ]; then
    source venv/bin/activate
fi

# Start backend in background
echo "Starting backend server..."
python3 backend/api.py &
BACKEND_PID=$!

# Wait for backend to start
sleep 5

# Start frontend
echo "Starting frontend server..."
cd frontend
npm run dev &
FRONTEND_PID=$!

echo "Backend PID: $BACKEND_PID"
echo "Frontend PID: $FRONTEND_PID"
echo "Frontend: http://localhost:3000"
echo "Backend: http://localhost:5000"

# Wait for user input to stop
read -p "Press Enter to stop servers..."

# Kill processes
kill $BACKEND_PID $FRONTEND_PID
echo "Servers stopped."
EOF

# Make script executable
chmod +x start.sh
```

### **Step 5: Start Application**

```bash
# Use startup script
./start.sh

# Or manual start:
# Terminal 1: python3 backend/api.py
# Terminal 2: cd frontend && npm run dev
```

### **Step 6: Optional - Create System Service**

```bash
# Create systemd service for backend
sudo tee /etc/systemd/system/servicenow-ai.service > /dev/null << EOF
[Unit]
Description=ServiceNow AI Assistant Backend
After=network.target

[Service]
Type=simple
User=$USER
WorkingDirectory=$(pwd)
ExecStart=$(which python3) backend/api.py
Restart=always

[Install]
WantedBy=multi-user.target
EOF

# Enable and start service
sudo systemctl enable servicenow-ai
sudo systemctl start servicenow-ai
sudo systemctl status servicenow-ai
```

---

## 🍎 macOS Setup

### **Step 1: Install Prerequisites**

#### **Install Homebrew (if not installed):**
```bash
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
```

#### **Install Dependencies:**
```bash
# Install Python
brew install python3

# Install Node.js
brew install node

# Install Git (usually pre-installed)
brew install git

# Install Ollama
brew install ollama

# Verify installations
python3 --version
pip3 --version
node --version
npm --version
git --version
ollama --version
```

### **Step 2: Clone and Setup Project**

```bash
# Clone repository
git clone <repository-url>
cd servicenow-ai-assistant

# Create virtual environment (recommended)
python3 -m venv venv
source venv/bin/activate

# Install Python dependencies
pip3 install -r requirements.txt

# Install frontend dependencies
cd frontend
npm install
cd ..

# Configure application
cp config.py.example config.py
# Edit config.py with your ServiceNow details
nano config.py  # or use VS Code: code config.py
```

### **Step 3: Setup Ollama Model**

```bash
# Start Ollama service
ollama serve &

# Pull AI model
ollama pull llama3.2:1b

# Test model
ollama run llama3.2:1b "Hello, how are you?"
```

### **Step 4: Create Startup Script**

```bash
# Create startup script
cat > start.sh << 'EOF'
#!/bin/bash
echo "🚀 Starting ServiceNow AI Assistant on macOS..."

# Activate virtual environment if using one
if [ -d "venv" ]; then
    source venv/bin/activate
fi

# Start backend in background
echo "📡 Starting backend server..."
python3 backend/api.py &
BACKEND_PID=$!

# Wait for backend to start
sleep 5

# Start frontend
echo "🌐 Starting frontend server..."
cd frontend
npm run dev &
FRONTEND_PID=$!

echo "✅ Servers started successfully!"
echo "Backend PID: $BACKEND_PID"
echo "Frontend PID: $FRONTEND_PID"
echo "🌐 Frontend: http://localhost:3000"
echo "📡 Backend: http://localhost:5000"

# Open browser automatically
sleep 3
open http://localhost:3000

# Wait for user input to stop
read -p "Press Enter to stop servers..."

# Kill processes
kill $BACKEND_PID $FRONTEND_PID
echo "🛑 Servers stopped."
EOF

# Make script executable
chmod +x start.sh
```

### **Step 5: Start Application**

```bash
# Use startup script
./start.sh

# Or manual start:
# Terminal 1: python3 backend/api.py
# Terminal 2: cd frontend && npm run dev
```

### **Step 6: Optional - Create LaunchAgent**

```bash
# Create LaunchAgent for auto-start
mkdir -p ~/Library/LaunchAgents

cat > ~/Library/LaunchAgents/com.servicenow.ai.plist << EOF
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
    <key>Label</key>
    <string>com.servicenow.ai</string>
    <key>ProgramArguments</key>
    <array>
        <string>$(which python3)</string>
        <string>$(pwd)/backend/api.py</string>
    </array>
    <key>WorkingDirectory</key>
    <string>$(pwd)</string>
    <key>RunAtLoad</key>
    <true/>
    <key>KeepAlive</key>
    <true/>
</dict>
</plist>
EOF

# Load the service
launchctl load ~/Library/LaunchAgents/com.servicenow.ai.plist
```

---

## 🐳 Docker Setup (Universal)

For a consistent experience across all platforms:

### **Create Dockerfile:**
```dockerfile
# Backend Dockerfile
FROM python:3.11-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .
EXPOSE 5000

CMD ["python", "backend/api.py"]
```

### **Create docker-compose.yml:**
```yaml
version: '3.8'
services:
  backend:
    build: .
    ports:
      - "5000:5000"
    environment:
      - FLASK_HOST=0.0.0.0
    volumes:
      - ./config.py:/app/config.py
      - ./sops:/app/sops
      - ./chroma_db:/app/chroma_db

  frontend:
    build: ./frontend
    ports:
      - "3000:3000"
    depends_on:
      - backend
```

### **Start with Docker:**
```bash
# All platforms
docker-compose up -d
```

---

## 🔧 Configuration (All Platforms)

### **Edit config.py:**
```python
# Essential settings to update:
SERVICENOW_INSTANCE = "https://your-instance.service-now.com"
SERVICENOW_USER = "your-username"
SERVICENOW_PASSWORD = "your-password"
OLLAMA_MODEL = "llama3.2:1b"

# Platform-specific adjustments (if needed):
# Windows
FLASK_HOST = "127.0.0.1"

# Linux/macOS (for external access)
FLASK_HOST = "0.0.0.0"
```

---

## 🔍 Troubleshooting

### **Common Issues:**

#### **Python not found:**
```bash
# Linux/macOS: Use python3 instead of python
python3 --version

# Windows: Ensure Python is in PATH
where python
```

#### **Permission denied:**
```bash
# Linux/macOS: Use sudo for global installs
sudo npm install -g <package>

# Or use user directory
npm config set prefix ~/.npm-global
```

#### **Port already in use:**
```bash
# Find and kill process using port
# Linux/macOS:
lsof -ti:5000 | xargs kill -9

# Windows:
netstat -ano | findstr :5000
taskkill /PID <PID> /F
```

#### **Ollama not starting:**
```bash
# Check if service is running
# Linux:
systemctl status ollama

# macOS:
brew services list | grep ollama

# Windows:
# Check Task Manager for ollama.exe
```

---

## 🎯 Platform-Specific Tips

### **Windows:**
- Use **PowerShell** instead of Command Prompt
- **Windows Defender** might flag Python scripts
- Use **WSL2** for Linux-like experience

### **Linux:**
- Use **virtual environments** to avoid conflicts
- Consider **systemd services** for production
- **Firewall rules** may need adjustment

### **macOS:**
- **Homebrew** is the easiest package manager
- **Gatekeeper** might block unsigned binaries
- Use **Terminal** or **iTerm2** for best experience

---

## 🚀 Quick Start Commands

### **Windows:**
```powershell
git clone <repo> && cd servicenow-ai-assistant && pip install -r requirements.txt && cd frontend && npm install && cd .. && copy config.py.example config.py && start.bat
```

### **Linux/macOS:**
```bash
git clone <repo> && cd servicenow-ai-assistant && pip3 install -r requirements.txt && cd frontend && npm install && cd .. && cp config.py.example config.py && ./start.sh
```

---

**🎉 Your ServiceNow AI Assistant is now ready to run on any platform!**

Choose the setup method that best fits your operating system and environment. All platforms provide the same powerful features and professional dashboard experience.
