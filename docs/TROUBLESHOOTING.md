# 🔧 Troubleshooting Guide - ServiceNow AI Assistant

This guide covers common issues and their solutions for the ServiceNow AI Assistant across all platforms.

## 🚨 Common Issues

### **1. Backend Connection Errors**

#### **Error: ECONNREFUSED (Frontend can't connect to backend)**
```
[vite] http proxy error: /api/incidents?limit=50
AggregateError [ECONNREFUSED]
```

**Causes & Solutions:**
- ✅ **Backend not running**: Start with `python backend/api.py`
- ✅ **Wrong port**: Check `config.py` - `FLASK_PORT = 5000`
- ✅ **Firewall blocking**: Allow port 5000 in firewall
- ✅ **Process conflict**: Kill existing process on port 5000

**Quick Fix:**
```bash
# Check if backend is running
curl http://localhost:5000/api/health

# If not responding, restart backend
python backend/api.py
```

### **2. ServiceNow Connection Issues**

#### **Error: Empty incidents/assignment groups**
```json
{"incidents": [], "count": 0}
```

**Causes & Solutions:**
- ✅ **Invalid credentials**: Check `SERVICENOW_USER` and `SERVICENOW_PASSWORD`
- ✅ **Wrong instance URL**: Verify `SERVICENOW_INSTANCE` format
- ✅ **Network connectivity**: Test connection to ServiceNow
- ✅ **Insufficient permissions**: User needs `incident.read` role

**Quick Fix:**
```python
# Test ServiceNow connection
python -c "
import sys; sys.path.append('src')
from servicenow import test_connection
test_connection()
"
```

#### **Error: SSL Certificate verification failed**
```
requests.exceptions.SSLError: certificate verify failed
```

**Solution:**
```python
# In config.py
SERVICENOW_VERIFY_SSL = False  # For self-signed certificates
```

### **3. Ollama/AI Model Issues**

#### **Error: Ollama connection failed**
```
ConnectionError: Failed to connect to Ollama
```

**Causes & Solutions:**
- ✅ **Ollama not running**: Start with `ollama serve`
- ✅ **Model not downloaded**: Run `ollama pull llama3.2:1b`
- ✅ **Wrong URL**: Check `OLLAMA_BASE_URL` in config
- ✅ **Port conflict**: Ollama uses port 11434

**Quick Fix:**
```bash
# Check Ollama status
ollama list

# Start Ollama if not running
ollama serve

# Test model
ollama run llama3.2:1b "Hello"
```

#### **Error: Model not found**
```
Error: model 'llama3.2:1b' not found
```

**Solution:**
```bash
# Download the model
ollama pull llama3.2:1b

# Or try alternative model
ollama pull phi3:mini
```

### **4. Python/Node.js Issues**

#### **Error: Python module not found**
```
ModuleNotFoundError: No module named 'flask'
```

**Solutions:**
```bash
# Install dependencies
pip install -r requirements.txt

# Use virtual environment (recommended)
python -m venv venv
source venv/bin/activate  # Linux/macOS
venv\Scripts\activate     # Windows
pip install -r requirements.txt
```

#### **Error: Node.js modules missing**
```
Error: Cannot find module 'react'
```

**Solution:**
```bash
cd frontend
npm install
```

#### **Error: Permission denied (Linux/macOS)**
```
EACCES: permission denied
```

**Solutions:**
```bash
# Use user directory for npm
npm config set prefix ~/.npm-global

# Or use sudo (not recommended)
sudo npm install -g <package>

# Fix permissions
sudo chown -R $(whoami) ~/.npm
```

### **5. Port Conflicts**

#### **Error: Port already in use**
```
Error: listen EADDRINUSE: address already in use :::5000
```

**Solutions:**

**Windows:**
```powershell
# Find process using port
netstat -ano | findstr :5000

# Kill process
taskkill /PID <PID> /F
```

**Linux/macOS:**
```bash
# Find and kill process
lsof -ti:5000 | xargs kill -9

# Or use different port in config.py
FLASK_PORT = 5001
```

### **6. File Upload Issues**

#### **Error: File type not allowed**
```json
{"error": "File type not allowed"}
```

**Solution:**
```python
# In config.py, add file extension
ALLOWED_EXTENSIONS = {'pdf', 'docx', 'txt', 'md', 'your_extension'}
```

#### **Error: File too large**
```json
{"error": "File too large"}
```

**Solution:**
```python
# In config.py, increase limit
MAX_FILE_SIZE = 32 * 1024 * 1024  # 32MB
```

### **7. Database/ChromaDB Issues**

#### **Error: ChromaDB initialization failed**
```
sqlite3.OperationalError: database is locked
```

**Solutions:**
```bash
# Remove and recreate database
rm -rf chroma_db/
# Restart application to recreate
```

#### **Error: Embedding model download failed**
```
OSError: Can't load tokenizer for 'sentence-transformers/all-mpnet-base-v2'
```

**Solution:**
```bash
# Install with internet connection
pip install sentence-transformers
python -c "from sentence_transformers import SentenceTransformer; SentenceTransformer('all-mpnet-base-v2')"
```

## 🔍 Diagnostic Commands

### **System Health Check:**
```bash
# Check all prerequisites
python --version    # Should be 3.8+
node --version      # Should be 16+
ollama --version    # Should be installed
git --version       # Should be installed

# Check application health
curl http://localhost:5000/api/health
curl http://localhost:3000  # Should return HTML
```

### **Configuration Validation:**
```python
# Test configuration
python -c "
import config
print(f'ServiceNow: {config.SERVICENOW_INSTANCE}')
print(f'Model: {config.OLLAMA_MODEL}')
print(f'Port: {config.FLASK_PORT}')
"
```

### **Network Connectivity:**
```bash
# Test ServiceNow connectivity
ping your-instance.service-now.com

# Test local services
curl http://localhost:5000/api/health
curl http://localhost:11434  # Ollama
```

## 📊 Log Analysis

### **Backend Logs:**
```bash
# Check application logs
tail -f logs/app.log

# Check for specific errors
grep -i error logs/app.log
grep -i servicenow logs/app.log
```

### **Frontend Logs:**
```bash
# Check Vite dev server logs
# Look in terminal where you ran 'npm run dev'

# Check browser console
# Open Developer Tools (F12) → Console tab
```

### **System Logs:**

**Windows:**
```powershell
# Check Event Viewer
eventvwr.msc
```

**Linux:**
```bash
# Check system logs
journalctl -u servicenow-ai  # If using systemd
tail -f /var/log/syslog
```

**macOS:**
```bash
# Check system logs
log show --predicate 'process == "python3"' --last 1h
```

## 🛠️ Advanced Troubleshooting

### **Clean Installation:**
```bash
# Complete cleanup and reinstall
rm -rf node_modules/ chroma_db/ logs/ __pycache__/
pip uninstall -r requirements.txt -y
npm cache clean --force

# Reinstall
pip install -r requirements.txt
cd frontend && npm install
```

### **Environment Isolation:**
```bash
# Create isolated environment
python -m venv fresh_env
source fresh_env/bin/activate  # Linux/macOS
fresh_env\Scripts\activate     # Windows

# Install in clean environment
pip install -r requirements.txt
```

### **Debug Mode:**
```python
# In config.py
DEBUG = True
LOG_LEVEL = "DEBUG"

# Enable verbose logging
ENABLE_DEBUG_TOOLBAR = True
ENABLE_PROFILING = True
```

## 🔧 Platform-Specific Issues

### **Windows:**
- **Antivirus blocking**: Add project folder to exclusions
- **PowerShell execution policy**: `Set-ExecutionPolicy RemoteSigned`
- **Long path issues**: Enable long path support in Windows

### **Linux:**
- **Permission issues**: Check file ownership and permissions
- **SELinux**: May block network connections
- **Firewall**: Configure iptables/ufw for ports 3000, 5000

### **macOS:**
- **Gatekeeper**: Allow unsigned binaries
- **Homebrew issues**: Update with `brew update && brew upgrade`
- **Xcode tools**: Install with `xcode-select --install`

## 📞 Getting Help

### **Before Asking for Help:**
1. ✅ Check this troubleshooting guide
2. ✅ Verify all prerequisites are installed
3. ✅ Test with minimal configuration
4. ✅ Check logs for error messages
5. ✅ Try clean installation

### **When Reporting Issues:**
Include the following information:
- **Operating System** and version
- **Python version** (`python --version`)
- **Node.js version** (`node --version`)
- **Error messages** (full stack trace)
- **Configuration** (sanitized, no passwords)
- **Steps to reproduce** the issue

### **Quick Fixes Summary:**

| Issue | Quick Fix |
|-------|-----------|
| Backend not responding | `python backend/api.py` |
| Frontend errors | `cd frontend && npm install && npm run dev` |
| Empty ServiceNow data | Check credentials in `config.py` |
| Ollama errors | `ollama serve && ollama pull llama3.2:1b` |
| Port conflicts | Change ports in `config.py` |
| Permission errors | Use virtual environment |
| SSL errors | Set `SERVICENOW_VERIFY_SSL = False` |

---

**💡 Pro Tip:** Most issues can be resolved by ensuring all prerequisites are properly installed and the configuration file has correct values. When in doubt, try a clean installation!
