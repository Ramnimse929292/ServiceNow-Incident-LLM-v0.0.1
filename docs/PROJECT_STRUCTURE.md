# 📁 ServiceNow AI Assistant - Project Structure

```
servicenow-ai-assistant/
│
├── 📄 README.md                    # Main documentation and overview
├── 📄 SETUP.md                     # Step-by-step setup instructions  
├── 📄 LICENSE                      # MIT License
├── 📄 .gitignore                   # Git ignore rules
├── 📄 requirements.txt             # Python dependencies
├── 📄 package.json                 # Project metadata and scripts
├── 📄 config.py.example            # Configuration template
├── 📄 config.py                    # Your ServiceNow configuration (not in git)
├── 🚀 start.bat                    # Windows startup script
│
├── 📂 backend/                     # Flask API Server
│   ├── 📄 api.py                   # Main Flask application
│   └── 📄 __init__.py              # Python package marker
│
├── 📂 src/                         # Core Python modules
│   ├── 📄 servicenow.py            # ServiceNow API integration
│   ├── 📄 document_processor.py    # SOP document processing
│   ├── 📄 ai_chat.py               # AI chat functionality
│   └── 📄 __init__.py              # Python package marker
│
├── 📂 frontend/                    # React Frontend Application
│   ├── 📄 package.json             # Frontend dependencies
│   ├── 📄 vite.config.js           # Vite configuration
│   ├── 📄 tailwind.config.js       # TailwindCSS configuration
│   ├── 📄 index.html               # Main HTML template
│   │
│   ├── 📂 src/                     # React source code
│   │   ├── 📄 main.jsx              # React entry point
│   │   ├── 📄 App.jsx               # Main App component
│   │   ├── 📄 index.css             # Global styles
│   │   │
│   │   ├── 📂 components/           # Reusable React components
│   │   │   ├── 📄 Layout.jsx        # Main layout with navigation
│   │   │   └── 📄 ErrorBoundary.jsx # Error handling component
│   │   │
│   │   └── 📂 pages/                # Page components
│   │       ├── 📄 Dashboard.jsx     # Professional team dashboard
│   │       ├── 📄 IncidentAnalysis.jsx # Incident details and actions
│   │       ├── 📄 UploadSOP.jsx     # SOP document upload
│   │       ├── 📄 AskAI.jsx         # AI chat interface
│   │       ├── 📄 AdvancedAnalytics.jsx # Analytics and insights
│   │       └── 📄 ConversationalQuery.jsx # Legacy chat (optional)
│   │
│   ├── 📂 public/                  # Static assets
│   ├── 📂 dist/                    # Build output (generated)
│   └── 📂 node_modules/            # Frontend dependencies (generated)
│
├── 📂 sops/                        # Uploaded SOP documents
│   └── 📄 test_sop.txt             # Example SOP document
│
├── 📂 chroma_db/                   # Vector database storage (generated)
│   └── (ChromaDB files)            # AI embeddings and indexes
│
├── 📂 logs/                        # Application logs (generated)
└── 📂 conversation_logs/           # AI conversation history (generated)
```

## 🎯 Key Components

### **Backend (`backend/`)**
- **`api.py`** - Flask REST API server with all endpoints
- Handles ServiceNow integration, AI chat, SOP processing
- Runs on http://localhost:5000

### **Frontend (`frontend/`)**
- **React + Vite** - Modern frontend framework
- **TailwindCSS** - Professional styling
- **Lucide Icons** - Beautiful icon set
- Runs on http://localhost:3000

### **Core Logic (`src/`)**
- **`servicenow.py`** - ServiceNow REST API integration
- **`document_processor.py`** - SOP document processing with ChromaDB
- **`ai_chat.py`** - Ollama LLM integration for AI responses

### **Configuration**
- **`config.py`** - Your ServiceNow credentials and settings
- **`config.py.example`** - Template for configuration
- **`requirements.txt`** - Python package dependencies

### **Data Storage**
- **`sops/`** - Uploaded Standard Operating Procedures
- **`chroma_db/`** - Vector embeddings for AI search
- **`logs/`** - Application and error logs

## 🚀 Quick Start Commands

```bash
# Setup (first time only)
pip install -r requirements.txt
cd frontend && npm install
cp config.py.example config.py  # Then edit with your settings

# Start application
start.bat  # Windows
# OR manually:
python backend/api.py  # Terminal 1
cd frontend && npm run dev  # Terminal 2

# Access application
# Frontend: http://localhost:3000
# Backend API: http://localhost:5000
```

## 📦 Dependencies

### **Python (Backend)**
- Flask - Web framework
- Requests - HTTP client for ServiceNow
- LangChain - AI framework
- ChromaDB - Vector database
- Sentence Transformers - Text embeddings

### **Node.js (Frontend)**  
- React - UI framework
- Vite - Build tool
- TailwindCSS - Styling
- Axios - HTTP client
- Lucide React - Icons

### **External Services**
- **ServiceNow** - Incident management system
- **Ollama** - Local LLM server
- **ChromaDB** - Vector search database

## 🔧 Development

### **Adding New Features**
1. **Backend**: Add endpoints in `backend/api.py`
2. **Frontend**: Create components in `frontend/src/`
3. **ServiceNow**: Extend functions in `src/servicenow.py`
4. **AI**: Modify chat logic in `src/ai_chat.py`

### **File Locations**
- **Configuration**: `config.py`
- **Styling**: `frontend/src/index.css`
- **Navigation**: `frontend/src/components/Layout.jsx`
- **Main Dashboard**: `frontend/src/pages/Dashboard.jsx`

---

**🎉 Professional, clean, and well-organized codebase ready for production use!**
