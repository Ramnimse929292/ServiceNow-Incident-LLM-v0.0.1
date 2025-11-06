# ServiceNow AI Assistant - Complete Build Prompt

## Project Overview
Create a professional ServiceNow AI Assistant with intelligent incident management, team-based dashboards, and SOP knowledge integration. This is a full-stack application with React frontend, Python Flask backend, and AI capabilities.

## Core Requirements

### 🎯 Main Features to Build
1. **Professional Command Center Dashboard**
   - Team performance overview with clean team cards
   - Advanced filtering (search, assignment groups, priority, state)
   - Multiple view modes (teams overview, card view, table view)
   - Real-time statistics and incident counts

2. **AI-Powered Capabilities**
   - Natural language querying of incidents and SOPs
   - SOP document upload and search functionality
   - Context-aware conversational chat
   - Smart recommendations and insights

3. **Incident Management System**
   - Full CRUD operations (resolve, assign, change priority, add notes)
   - Permission handling for read-only access
   - Related content search (incidents, KB articles, P-Tasks)
   - Professional executive-ready UI

4. **Advanced Analytics**
   - Team workload analysis
   - Priority distribution (P1-P4 breakdown)
   - Pattern detection for recurring issues
   - Actionable business insights

## 🛠️ Technology Stack

### Frontend Requirements
- **Framework**: React 18 with Vite
- **Styling**: TailwindCSS for modern, responsive design
- **Icons**: Lucide React for consistent iconography
- **State Management**: React hooks and context
- **HTTP Client**: Axios for API calls

### Backend Requirements
- **Framework**: Python Flask with RESTful API design
- **ServiceNow Integration**: REST API client with proper error handling
- **AI Integration**: Ollama LLM for natural language processing
- **Vector Database**: ChromaDB for SOP embeddings and semantic search
- **File Processing**: Support for PDF, DOCX, TXT, MD files

### Infrastructure
- **AI Model**: Ollama with models like llama3.2:1b, llama3.2:3b, llama3.1:8b
- **Database**: ChromaDB for vector storage
- **Caching**: In-memory caching for performance
- **Logging**: Comprehensive logging system

## 📋 Detailed Implementation Guide

### 1. Project Structure
```
servicenow-ai-assistant/
├── frontend/                 # React application
│   ├── src/
│   │   ├── components/      # Reusable UI components
│   │   ├── pages/          # Main application pages
│   │   ├── hooks/          # Custom React hooks
│   │   ├── utils/          # Utility functions
│   │   └── styles/         # TailwindCSS styles
│   ├── package.json
│   └── vite.config.js
├── backend/                 # Flask API server
│   ├── api.py              # Main Flask application
│   ├── servicenow_client.py # ServiceNow API client
│   ├── ai_service.py       # Ollama integration
│   └── vector_store.py     # ChromaDB operations
├── src/                    # Shared utilities
├── config.py              # Master configuration file
├── requirements.txt       # Python dependencies
└── README.md
```

### 2. Configuration System
Create a comprehensive `config.py` file with these sections:
- ServiceNow instance configuration (URL, credentials, timeouts)
- AI model settings (Ollama configuration, model selection)
- Dashboard and UI customization
- Security and performance settings
- Feature toggles for different capabilities
- File upload and processing options
- Logging and monitoring configuration

### 3. Frontend Implementation

#### Core Pages to Build:
1. **Dashboard** (`/`) - Main incident overview with team cards
2. **Incident Details** (`/incident/:id`) - Detailed incident view with actions
3. **Ask AI** (`/ask-ai`) - Natural language query interface
4. **Upload SOP** (`/upload-sop`) - Document upload and management
5. **Analytics** (`/analytics`) - Advanced reporting and insights

#### Key Components:
- `IncidentCard` - Individual incident display
- `TeamCard` - Team performance metrics
- `FilterBar` - Advanced filtering controls
- `ChatInterface` - AI conversation component
- `ActionButtons` - Incident management actions
- `AnalyticsCharts` - Data visualization components

#### UI/UX Requirements:
- Modern, professional design suitable for executives
- Responsive layout for desktop and mobile
- Dark theme with customizable colors
- Loading states and error handling
- Accessibility compliance (ARIA labels, keyboard navigation)

### 4. Backend Implementation

#### Core API Endpoints:
```python
# Incident Management
GET /api/incidents - Fetch incidents with filtering
GET /api/incidents/:id - Get specific incident details
PUT /api/incidents/:id - Update incident (resolve, assign, etc.)
POST /api/incidents/:id/notes - Add notes to incident

# AI Features
POST /api/chat - AI chat conversation
POST /api/query - Natural language incident queries
POST /api/sop/upload - Upload SOP documents
GET /api/sop/search - Search SOPs

# Analytics
GET /api/analytics/teams - Team performance data
GET /api/analytics/trends - Incident trends and patterns
GET /api/analytics/insights - AI-generated insights

# Related Content
GET /api/related/:id - Find related incidents/KB articles
```

#### ServiceNow Integration:
- Robust REST API client with retry logic
- Proper error handling for permissions and connectivity
- Support for different ServiceNow versions
- Efficient data fetching with pagination
- Connection pooling for performance

#### AI Service Implementation:
- Ollama client for LLM interactions
- Context-aware prompt engineering
- Conversation memory management
- Fallback model support
- Response streaming for better UX

#### Vector Store Operations:
- Document chunking and embedding
- Semantic search capabilities
- Metadata extraction and storage
- Efficient similarity matching
- Batch processing for large documents

### 5. Key Features Implementation

#### Team-Based Dashboard:
- Aggregate incidents by assignment groups
- Calculate team metrics (open, resolved, average time)
- Color-coded priority indicators
- Sortable team cards by various metrics
- Drill-down capability to team-specific views

#### Advanced Filtering:
- Text search across incident fields
- Multi-select assignment group filtering
- Priority and state filtering
- Date range selection
- Saved filter preferences

#### AI Chat System:
- Context-aware responses using incident data
- SOP knowledge integration
- Conversation history management
- Suggested actions and next steps
- Multi-turn conversation support

#### SOP Management:
- File upload with validation
- Document parsing and chunking
- Automatic metadata extraction
- Full-text and semantic search
- Version control for documents

#### Analytics Engine:
- Real-time metric calculations
- Trend analysis over time periods
- Pattern recognition for recurring issues
- Predictive insights using AI
- Exportable reports and visualizations

### 6. Security and Performance

#### Security Measures:
- Input sanitization and validation
- Secure credential storage
- Rate limiting on API endpoints
- CORS configuration for frontend
- Audit logging for all actions

#### Performance Optimizations:
- Response caching for frequently accessed data
- Connection pooling for ServiceNow API
- Lazy loading for large datasets
- Background processing for heavy operations
- Efficient database queries and indexing

### 7. Configuration and Deployment

#### Environment Setup:
- Python 3.8+ with virtual environment
- Node.js 16+ for frontend development
- Ollama installation and model setup
- ServiceNow instance with proper permissions

#### Configuration Management:
- Single config.py file for all settings
- Environment-specific configurations
- Feature toggles for easy customization
- Validation and error checking
- Documentation for all configuration options

#### Deployment Options:
- Local development setup
- Docker containerization
- Cloud deployment (AWS, Azure, GCP)
- Reverse proxy configuration
- SSL/TLS setup for production

## 🎨 UI/UX Design Guidelines

### Design Principles:
- **Professional**: Executive-ready interface suitable for C-level presentations
- **Clean**: Minimal clutter with focus on essential information
- **Responsive**: Works seamlessly on desktop, tablet, and mobile
- **Accessible**: WCAG 2.1 compliance with proper contrast and navigation
- **Consistent**: Unified design language across all components

### Color Scheme:
- Primary: Professional blue (#3B82F6)
- Accent: Purple (#8B5CF6)
- Success: Green (#10B981)
- Warning: Orange (#F59E0B)
- Error: Red (#EF4444)
- Background: Dark theme with proper contrast

### Typography:
- Headers: Bold, clear hierarchy
- Body text: Readable font sizes (14px+)
- Code/data: Monospace font for technical content
- Proper line spacing and margins

## 🔧 Development Workflow

### Phase 1: Foundation (Week 1)
1. Set up project structure and configuration
2. Implement basic ServiceNow API client
3. Create core React components and routing
4. Set up Ollama integration and basic AI chat

### Phase 2: Core Features (Week 2-3)
1. Build incident dashboard with team views
2. Implement filtering and search functionality
3. Add incident management actions
4. Create SOP upload and search system

### Phase 3: Advanced Features (Week 4)
1. Develop analytics and reporting
2. Enhance AI capabilities with context awareness
3. Add related content search
4. Implement advanced UI features

### Phase 4: Polish and Optimization (Week 5)
1. Performance optimization and caching
2. Security hardening and testing
3. UI/UX refinements
4. Documentation and deployment preparation

## 🧪 Testing Strategy

### Frontend Testing:
- Component unit tests with Jest and React Testing Library
- Integration tests for API interactions
- E2E tests with Cypress for critical user flows
- Accessibility testing with axe-core

### Backend Testing:
- Unit tests for API endpoints and business logic
- Integration tests with mock ServiceNow responses
- Performance testing for concurrent users
- Security testing for vulnerabilities

### AI Testing:
- Response quality evaluation
- Context accuracy testing
- Performance benchmarking
- Fallback mechanism validation

## 📚 Documentation Requirements

### User Documentation:
- Installation and setup guide
- Configuration reference
- User manual with screenshots
- Troubleshooting guide
- FAQ section

### Developer Documentation:
- API reference with examples
- Architecture overview
- Code style guidelines
- Contributing guidelines
- Deployment instructions

## 🚀 Success Metrics

### Performance Targets:
- Page load time < 2 seconds
- API response time < 500ms
- AI response time < 10 seconds
- 99.9% uptime for production

### User Experience Goals:
- Intuitive navigation requiring minimal training
- Comprehensive incident management capabilities
- Accurate AI responses with high relevance
- Professional appearance suitable for executive demos

## 💡 Additional Considerations

### Extensibility:
- Plugin architecture for custom features
- Configurable business rules
- Integration points for other ITSM tools
- Customizable UI themes and layouts

### Scalability:
- Support for large ServiceNow instances (10k+ incidents)
- Efficient handling of concurrent users
- Horizontal scaling capabilities
- Database optimization for growth

### Maintenance:
- Automated testing and CI/CD pipeline
- Monitoring and alerting system
- Regular security updates
- Performance monitoring and optimization

---

## 🎯 Final Deliverables

When complete, this ServiceNow AI Assistant should provide:

1. **Professional Dashboard** - Executive-ready incident management interface
2. **AI Integration** - Natural language querying and intelligent insights
3. **Team Management** - Comprehensive team-based incident tracking
4. **SOP Knowledge Base** - Searchable document repository with AI integration
5. **Advanced Analytics** - Business intelligence and reporting capabilities
6. **Mobile Responsive** - Full functionality across all device types
7. **Production Ready** - Secure, scalable, and maintainable codebase

This prompt provides a complete blueprint for recreating the ServiceNow AI Assistant with all its advanced features and professional capabilities.
