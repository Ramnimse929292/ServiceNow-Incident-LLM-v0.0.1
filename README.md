# ServiceNow AI Assistant

A professional, AI-powered ServiceNow incident management system with intelligent analytics, team-based dashboards, and SOP knowledge integration.

## 🚀 Features

### 📊 **Professional Command Center Dashboard**
- **Team Performance Overview** - Clean team cards with key metrics
- **Advanced Filtering** - Search, assignment groups, priority, state filters
- **Multiple View Modes** - Teams overview, card view, and table view
- **Real-time Statistics** - Live incident counts and resolution rates

### 🤖 **AI-Powered Capabilities**
- **Ask AI** - Query incidents and SOPs using natural language
- **SOP Integration** - Upload and search Standard Operating Procedures
- **Conversational Chat** - Context-aware AI responses
- **Smart Recommendations** - AI-generated insights and actions

### 🎯 **Incident Management**
- **Incident Actions** - Resolve, assign, change priority, add notes
- **Permission Handling** - Graceful handling of read-only permissions
- **Related Content Search** - Find related incidents, KB articles, P-Tasks
- **Professional UI** - Executive-ready interface

### 📈 **Advanced Analytics**
- **Team Workload Analysis** - Identify overloaded teams
- **Priority Distribution** - P1-P4 incident breakdown
- **Pattern Detection** - Recurring issue identification
- **Actionable Insights** - Business-focused recommendations

## 🛠️ Technology Stack

- **Frontend**: React 18 + Vite + TailwindCSS
- **Backend**: Python Flask + ServiceNow REST API
- **AI**: Ollama LLM Integration
- **Vector DB**: ChromaDB for SOP embeddings
- **UI Components**: Lucide React Icons

## 📋 Prerequisites

### Required Software
- **Python 3.8+** - [Download Python](https://python.org/downloads/)
- **Node.js 16+** - [Download Node.js](https://nodejs.org/)
- **Ollama** - [Download Ollama](https://ollama.ai/)
- **ServiceNow Instance** - Developer or production instance

### ServiceNow Setup
1. **ServiceNow Instance** with REST API access
2. **User Account** with appropriate permissions:
   - `incident.read` - View incidents
   - `incident.write` - Modify incidents (optional)
   - `kb.read` - Access knowledge base
3. **Assignment Groups** configured in ServiceNow

## 🚀 Quick Start

### 1. Clone Repository
```bash
git clone <repository-url>
cd servicenow-ai-assistant
```

### 2. Backend Setup
```bash
# Install Python dependencies
pip install -r requirements.txt

# Configure ServiceNow connection
cp config.py.example config.py
# Edit config.py with your ServiceNow details
```

### 3. Frontend Setup
```bash
cd frontend
npm install
```

### 4. Start Ollama
```bash
# Install and start Ollama
ollama serve

# Pull a model (choose one)
ollama pull llama3.2:1b    # Fast, lightweight
ollama pull llama3.2:3b    # Balanced
ollama pull llama3.1:8b    # Most capable
```

### 5. Run Application
```bash
# Start backend (from root directory)
python backend/api.py

# Start frontend (in new terminal)
cd frontend
npm run dev
```

### 6. Access Application
- **Frontend**: http://localhost:3000
- **Backend API**: http://localhost:5000

## ⚙️ Configuration

### Master Configuration (`config.py`)

The application uses a **single comprehensive configuration file** that controls all aspects:

```python
# Essential Settings (copy from config.py.example)
SERVICENOW_INSTANCE = "https://your-instance.service-now.com"
SERVICENOW_USER = "your-username" 
SERVICENOW_PASSWORD = "your-password"
OLLAMA_MODEL = "llama3.2:1b"

# Advanced Settings (all configurable in config.py)
- Dashboard behavior and UI theming
- AI model parameters and fallbacks  
- Security and performance settings
- Feature toggles and business logic
- File upload and processing options
- Logging and monitoring configuration
```

**📖 See [docs/CONFIG_GUIDE.md](docs/CONFIG_GUIDE.md) for complete configuration documentation.**

### Frontend Proxy (`frontend/vite.config.js`)
```javascript
export default defineConfig({
  server: {
    proxy: {
      '/api': 'http://localhost:5000'
    }
  }
})
```

## 📖 Usage Guide

### Dashboard Navigation
1. **Teams View** (Default) - Overview of all teams with metrics
2. **Cards View** - Individual incident cards
3. **List View** - Compact incident table

### Team Management
- Click on any team card to view team-specific incidents
- Use assignment group filter to focus on specific teams
- Monitor team workload and performance metrics

### AI Features
- **Upload SOPs**: Go to "Upload SOP" page to add knowledge documents
- **Ask AI**: Use "Ask AI" page to query incidents and SOPs
- **Chat**: Use incident-specific chat for contextual help

### Incident Actions
- **View Details**: Click any incident to see full details
- **Perform Actions**: Resolve, assign, change priority, add notes
- **Search Related**: Find related incidents, KB articles, P-Tasks

## 🔧 Troubleshooting

### Common Issues

#### Backend Won't Start
```bash
# Check Python version
python --version  # Should be 3.8+

# Install missing dependencies
pip install -r requirements.txt

# Check ServiceNow connectivity
python -c "import requests; print(requests.get('https://your-instance.service-now.com').status_code)"
```

#### Frontend Won't Start
```bash
# Check Node.js version
node --version  # Should be 16+

# Clear cache and reinstall
rm -rf node_modules package-lock.json
npm install
```

#### Ollama Connection Issues
```bash
# Check Ollama status
ollama list

# Restart Ollama service
ollama serve

# Test model
ollama run llama3.2:1b "Hello"
```

#### ServiceNow Permission Errors
- Ensure user has proper roles (`incident.read`, `incident.write`)
- Check ServiceNow instance URL and credentials
- Verify network connectivity to ServiceNow

### Error Messages

| Error | Solution |
|-------|----------|
| "Failed to fetch incidents" | Check ServiceNow credentials and connectivity |
| "Ollama connection failed" | Ensure Ollama is running on port 11434 |
| "403 Forbidden" | User lacks write permissions (read-only mode) |
| "502 Bad Gateway" | Backend server not running |

## 🏗️ Architecture

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   React Frontend│    │   Flask Backend │    │   ServiceNow    │
│   (Port 3000)   │◄──►│   (Port 5000)   │◄──►│   REST API      │
└─────────────────┘    └─────────────────┘    └─────────────────┘
                              │
                              ▼
                       ┌─────────────────┐    ┌─────────────────┐
                       │   Ollama LLM    │    │   ChromaDB      │
                       │   (Port 11434)  │    │   (Vector Store)│
                       └─────────────────┘    └─────────────────┘
```

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit changes (`git commit -m 'Add amazing feature'`)
4. Push to branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🆘 Support

For support and questions:
1. Check the troubleshooting section above
2. Review error messages in browser console and terminal
3. Ensure all prerequisites are properly installed
4. Verify ServiceNow connectivity and permissions

## 🎯 Roadmap

- [ ] Advanced incident analytics and reporting
- [ ] Multi-language SOP support
- [ ] Integration with additional ITSM platforms
- [ ] Mobile-responsive design improvements
- [ ] Advanced AI model fine-tuning
- [ ] Real-time notifications and alerts

---

**Built with ❤️ for ServiceNow administrators and IT teams**
