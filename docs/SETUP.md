# 🚀 ServiceNow AI Assistant - Setup Guide

## 📋 Prerequisites Checklist

Before starting, ensure you have:

- [ ] **ServiceNow Instance** (Developer or Production)
- [ ] **ServiceNow User Account** with appropriate permissions
- [ ] **Python 3.8+** installed
- [ ] **Node.js 16+** installed  
- [ ] **Git** installed (for cloning)

## 🔧 Step-by-Step Installation

### Step 1: Download/Clone Repository
```bash
# Option A: Clone with Git
git clone <repository-url>
cd servicenow-ai-assistant

# Option B: Download ZIP and extract
# Download ZIP file and extract to desired folder
```

### Step 2: Install Python Dependencies
```bash
# Install required Python packages
pip install -r requirements.txt

# Verify installation
python -c "import flask, requests, langchain; print('✅ Dependencies installed successfully')"
```

### Step 3: Install Node.js Dependencies
```bash
# Navigate to frontend folder
cd frontend

# Install frontend dependencies
npm install

# Verify installation
npm list --depth=0
```

### Step 4: Install and Setup Ollama
```bash
# Download Ollama from https://ollama.ai/
# After installation, start Ollama service
ollama serve

# In a new terminal, pull a model (choose one):
ollama pull llama3.2:1b    # Fastest, 1GB
ollama pull llama3.2:3b    # Balanced, 2GB  
ollama pull llama3.1:8b    # Most capable, 4GB

# Test Ollama
ollama run llama3.2:1b "Hello, how are you?"
```

### Step 5: Configure ServiceNow Connection
```bash
# Copy configuration template
copy config.py.example config.py

# Edit config.py with your details:
# - SERVICENOW_INSTANCE = "https://your-instance.service-now.com"
# - SERVICENOW_USER = "your-username"  
# - SERVICENOW_PASSWORD = "your-password"
# - OLLAMA_MODEL = "llama3.2:1b"  # or your preferred model
```

### Step 6: Test ServiceNow Connection
```bash
# Test your ServiceNow connection
python -c "
import sys
sys.path.append('src')
from servicenow import get_incidents
try:
    incidents = get_incidents(limit=1)
    print('✅ ServiceNow connection successful!')
    print(f'Found {len(incidents)} incident(s)')
except Exception as e:
    print('❌ ServiceNow connection failed:', e)
"
```

## 🚀 Running the Application

### Option 1: Use Start Script (Recommended)
```bash
# Windows
start.bat

# The script will:
# 1. Check all prerequisites
# 2. Install missing dependencies
# 3. Start backend server
# 4. Start frontend server
# 5. Open browser automatically
```

### Option 2: Manual Start
```bash
# Terminal 1: Start Backend
python backend/api.py

# Terminal 2: Start Frontend  
cd frontend
npm run dev

# Open browser to http://localhost:3000
```

## ✅ Verification Steps

### 1. Check Backend Health
Visit: http://localhost:5000/api/incidents?limit=1
- Should return JSON with incident data
- If error, check ServiceNow credentials

### 2. Check Frontend Loading
Visit: http://localhost:3000
- Should show professional dashboard
- Teams should load without JSON objects
- No console errors

### 3. Test AI Features
1. Go to "Upload SOP" page
2. Upload a test document
3. Go to "Ask AI" page  
4. Ask a question about incidents
5. Verify AI responds correctly

## 🔧 Troubleshooting

### Backend Issues

**"ModuleNotFoundError"**
```bash
pip install -r requirements.txt
```

**"ServiceNow connection failed"**
- Check SERVICENOW_INSTANCE URL (no trailing slash)
- Verify username/password
- Test network connectivity: `ping your-instance.service-now.com`
- Check user permissions in ServiceNow

**"Ollama connection failed"**
```bash
# Check if Ollama is running
curl http://localhost:11434

# Start Ollama if not running
ollama serve

# Check available models
ollama list
```

### Frontend Issues

**"npm install fails"**
```bash
# Clear cache and retry
npm cache clean --force
rm -rf node_modules package-lock.json
npm install
```

**"Port 3000 already in use"**
```bash
# Kill existing process
npx kill-port 3000

# Or use different port
npm run dev -- --port 3001
```

### Common Errors

| Error | Solution |
|-------|----------|
| 403 Forbidden | User lacks ServiceNow permissions |
| 502 Bad Gateway | Backend not running |
| CORS errors | Check backend CORS configuration |
| "Teams showing JSON" | Backend returning objects instead of names |

## 🎯 Next Steps

After successful setup:

1. **Explore Dashboard** - Navigate through team views
2. **Upload SOPs** - Add your organization's procedures  
3. **Test AI Chat** - Ask questions about incidents
4. **Configure Teams** - Set up assignment groups in ServiceNow
5. **Customize Settings** - Adjust models and limits in config.py

## 📞 Getting Help

If you encounter issues:

1. **Check Prerequisites** - Ensure all software is installed
2. **Review Logs** - Check terminal output for errors
3. **Test Components** - Verify ServiceNow, Ollama, and dependencies individually
4. **Check Network** - Ensure connectivity to ServiceNow instance

## 🔒 Security Notes

- **Never commit config.py** to version control
- **Use service accounts** for ServiceNow integration
- **Restrict ServiceNow permissions** to minimum required
- **Run on secure networks** in production environments

---

**🎉 Congratulations! Your ServiceNow AI Assistant is ready to use!**
