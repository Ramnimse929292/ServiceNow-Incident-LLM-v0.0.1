# 🔧 Configuration Guide - ServiceNow AI Assistant

## 📋 Overview

The `config.py` file is your **single source of truth** for all application settings. This comprehensive configuration system allows you to control every aspect of the ServiceNow AI Assistant from one file.

## 🚀 Quick Setup

1. **Copy the template:**
   ```bash
   copy config.py.example config.py
   ```

2. **Edit essential settings:**
   ```python
   SERVICENOW_INSTANCE = "https://your-instance.service-now.com"
   SERVICENOW_USER = "your-username"
   SERVICENOW_PASSWORD = "your-password"
   OLLAMA_MODEL = "llama3.2:1b"  # Choose your AI model
   ```

3. **Start the application:**
   ```bash
   start.bat
   ```

## 🔗 ServiceNow Configuration

### Basic Connection
```python
SERVICENOW_INSTANCE = "https://dev12345.service-now.com"
SERVICENOW_USER = "integration.user"
SERVICENOW_PASSWORD = "secure-password"
```

### Advanced ServiceNow Settings
```python
SERVICENOW_TIMEOUT = 30           # Request timeout (seconds)
SERVICENOW_VERIFY_SSL = True      # SSL certificate verification
SERVICENOW_MAX_RETRIES = 3        # Retry failed requests
SERVICENOW_POOL_SIZE = 10         # Connection pool size
```

**💡 Tips:**
- Use a **service account** for production
- Set `SERVICENOW_VERIFY_SSL = False` for self-signed certificates
- Increase `SERVICENOW_TIMEOUT` for slow networks

## 🤖 AI Model Configuration

### Model Selection
```python
# Fast models (1-2GB RAM)
OLLAMA_MODEL = "llama3.2:1b"      # Fastest, good quality
OLLAMA_MODEL = "phi3:mini"        # Alternative fast model

# Balanced models (4-6GB RAM)  
OLLAMA_MODEL = "llama3.2:3b"      # Best balance
OLLAMA_MODEL = "mistral:7b"       # Alternative balanced

# Powerful models (8-16GB RAM)
OLLAMA_MODEL = "llama3.1:8b"      # Most capable
```

### AI Behavior
```python
OLLAMA_TEMPERATURE = 0.7          # Creativity (0.0-1.0)
OLLAMA_MAX_TOKENS = 2000          # Response length
OLLAMA_TIMEOUT = 60               # Response timeout
FALLBACK_MODELS = ["llama3.2:3b", "mistral:7b"]  # Backup models
```

**💡 Tips:**
- Start with `llama3.2:1b` for testing
- Use `llama3.2:3b` for production
- Lower temperature (0.3) for factual responses
- Higher temperature (0.8) for creative responses

## 📊 Dashboard Customization

### Default Behavior
```python
DEFAULT_INCIDENT_LIMIT = 50       # Incidents to load
DEFAULT_VIEW_MODE = "teams"       # Default view: teams/cards/table
REFRESH_INTERVAL = 30             # Auto-refresh (seconds, 0=disabled)
```

### Team Display
```python
CLEAN_TEAM_NAMES = True           # Remove prefixes/suffixes
SHOW_EMPTY_TEAMS = False          # Hide teams with 0 incidents
TEAM_SORT_BY = "total"            # Sort by: total/critical/open/name
```

### UI Theming
```python
THEME_PRIMARY_COLOR = "#3B82F6"   # Primary blue
THEME_ACCENT_COLOR = "#8B5CF6"    # Purple accent
SHOW_ADVANCED_FILTERS = True      # Show all filter options
ENABLE_DARK_MODE = True           # Dark theme (recommended)
```

## 🔍 Search & Analytics

### Vector Search
```python
RETRIEVAL_K = 3                   # Similar documents to retrieve
SIMILARITY_THRESHOLD = 0.7        # Minimum similarity (0.0-1.0)
ENABLE_SEMANTIC_SEARCH = True     # AI-powered search
```

### Analytics Performance
```python
ANALYTICS_CACHE_DURATION = 300    # Cache for 5 minutes
ENABLE_PREDICTIVE_ANALYTICS = True # AI insights
TREND_ANALYSIS_DAYS = 30          # Days of data for trends
```

## 📁 File & Document Settings

### Upload Configuration
```python
ALLOWED_EXTENSIONS = {'pdf', 'docx', 'txt', 'md'}
MAX_FILE_SIZE = 16 * 1024 * 1024  # 16MB limit
SOP_UPLOAD_DIR = "sops"           # Upload directory
ENABLE_FILE_VALIDATION = True     # Validate content
```

### Document Processing
```python
CHUNK_SIZE = 1000                 # Text chunk size
CHUNK_OVERLAP = 200               # Overlap between chunks
AUTO_EXTRACT_METADATA = True      # Extract file info
ENABLE_OCR = False                # OCR for scanned docs
```

## 🗄️ Database & Storage

### Vector Database
```python
CHROMA_PERSIST_DIR = "chroma_db"
CHROMA_COLLECTION_NAME = "servicenow_sops"
ENABLE_CHROMA_PERSISTENCE = True
```

### Logging
```python
LOG_LEVEL = "INFO"                # DEBUG/INFO/WARNING/ERROR
LOG_FILE = "logs/app.log"
ENABLE_CONVERSATION_LOGS = True   # Save AI chats
LOG_RETENTION_DAYS = 30           # Keep logs for 30 days
```

## 🌐 Server Configuration

### Flask Server
```python
FLASK_HOST = "127.0.0.1"          # localhost only
FLASK_HOST = "0.0.0.0"            # Allow external access
FLASK_PORT = 5000                 # Server port
DEBUG = True                      # Development mode
```

### Security
```python
FLASK_SECRET_KEY = "change-this-key"  # Session security
CORS_ORIGINS = ["http://localhost:3000"]  # Allowed origins
RATE_LIMIT_ENABLED = True         # Enable rate limiting
RATE_LIMIT_DEFAULT = 100          # Requests per minute
```

## 🔧 Feature Toggles

Enable/disable features as needed:

```python
FEATURES = {
    "dashboard": True,            # Team dashboard
    "incident_analysis": True,    # Incident details
    "ai_chat": True,             # AI functionality
    "sop_upload": True,          # Document upload
    "advanced_analytics": True,   # Analytics page
    "team_filtering": True,      # Team filters
    "priority_actions": True,    # Priority changes
    "assignment_actions": True,  # Assignments
    "notes_feature": True,       # Add notes
    "kb_search": True,           # KB search
    "related_search": True,      # Related content
    "export_data": False,        # Data export (future)
    "mobile_view": True,         # Mobile responsive
}
```

## 🎯 Custom Business Logic

### Priority Customization
```python
PRIORITY_MAPPING = {
    "1": {"label": "Critical", "color": "red", "sla_hours": 4},
    "2": {"label": "High", "color": "orange", "sla_hours": 8},
    "3": {"label": "Medium", "color": "yellow", "sla_hours": 24},
    "4": {"label": "Low", "color": "green", "sla_hours": 72},
}
```

### Team Configuration
```python
TEAM_CONFIGS = {
    "Network Team": {
        "escalation_email": "network@company.com",
        "sla_multiplier": 1.0
    },
    "Security Team": {
        "escalation_email": "security@company.com", 
        "sla_multiplier": 0.5  # Faster response required
    }
}
```

## 🚀 Performance Tuning

### For Small Deployments
```python
DEFAULT_INCIDENT_LIMIT = 25
OLLAMA_MODEL = "llama3.2:1b"
ENABLE_CACHING = True
CACHE_TIMEOUT = 600
MAX_WORKER_THREADS = 2
```

### For Large Deployments
```python
DEFAULT_INCIDENT_LIMIT = 100
OLLAMA_MODEL = "llama3.1:8b"
SERVICENOW_POOL_SIZE = 20
MAX_WORKER_THREADS = 8
ENABLE_BACKGROUND_TASKS = True
```

### For Slow Networks
```python
SERVICENOW_TIMEOUT = 60
SERVICENOW_MAX_RETRIES = 5
REFRESH_INTERVAL = 60
CACHE_TIMEOUT = 900
```

## 🔐 Security Hardening

### Production Security
```python
DEBUG = False
REQUIRE_HTTPS = True
MASK_SENSITIVE_DATA = True
ENABLE_AUDIT_LOG = True
SANITIZE_INPUTS = True
FLASK_SECRET_KEY = "complex-random-key-here"
```

### Network Security
```python
ALLOWED_IPS = ["192.168.1.0/24"]  # Restrict access
CORS_ORIGINS = ["https://your-domain.com"]
RATE_LIMIT_ENABLED = True
ENABLE_API_KEY = True
API_KEY = "secure-api-key"
```

## 🧪 Development & Testing

### Development Mode
```python
DEBUG = True
ENABLE_DEBUG_TOOLBAR = True
ENABLE_PROFILING = True
TEST_MODE = True
ENABLE_TEST_ENDPOINTS = True
```

### Mock Data (for testing without ServiceNow)
```python
MOCK_SERVICENOW = True
TEST_DATA_DIR = "test_data"
SIMULATE_SLOW_RESPONSES = True
```

## 🔄 Configuration Validation

The config automatically validates settings:

```python
# Auto-validation (built-in)
- ServiceNow URL format checking
- Model availability warnings  
- Directory creation
- Dependency verification
```

### Manual Validation
```python
# Uncomment in config.py to see startup summary
print_config_summary()
```

## 📋 Configuration Checklist

### ✅ Essential Settings
- [ ] ServiceNow instance URL
- [ ] ServiceNow credentials  
- [ ] Ollama model selection
- [ ] Flask host/port

### ✅ Recommended Settings
- [ ] Enable caching for performance
- [ ] Set appropriate timeouts
- [ ] Configure logging level
- [ ] Enable security features

### ✅ Production Settings
- [ ] Set `DEBUG = False`
- [ ] Use strong secret key
- [ ] Enable HTTPS requirements
- [ ] Configure rate limiting
- [ ] Set up audit logging

## 🆘 Troubleshooting

### Common Issues

**Config file not found:**
```bash
copy config.py.example config.py
```

**ServiceNow connection fails:**
- Check `SERVICENOW_INSTANCE` URL
- Verify credentials
- Test network connectivity
- Check SSL settings

**AI model not working:**
- Verify Ollama is running
- Check model is downloaded: `ollama list`
- Try different model in `OLLAMA_MODEL`

**Performance issues:**
- Enable caching: `ENABLE_CACHING = True`
- Reduce incident limit: `DEFAULT_INCIDENT_LIMIT = 25`
- Use faster model: `OLLAMA_MODEL = "llama3.2:1b"`

---

**💡 Pro Tip:** Start with default settings and gradually customize based on your needs. The configuration is designed to work out-of-the-box with minimal changes!
