# 🤝 Contributing to ServiceNow AI Assistant

Thank you for your interest in contributing to the ServiceNow AI Assistant! This guide will help you get started with development and contributions.

## 🎯 Ways to Contribute

### **🐛 Bug Reports**
- Report bugs using GitHub Issues
- Include detailed reproduction steps
- Provide system information and logs
- Use the bug report template

### **💡 Feature Requests**
- Suggest new features or improvements
- Explain the use case and benefits
- Consider implementation complexity
- Use the feature request template

### **📝 Documentation**
- Improve existing documentation
- Add examples and tutorials
- Fix typos and clarify instructions
- Translate documentation

### **💻 Code Contributions**
- Fix bugs and implement features
- Improve performance and security
- Add tests and documentation
- Follow coding standards

## 🚀 Getting Started

### **1. Development Setup**

#### **Fork and Clone:**
```bash
# Fork the repository on GitHub
git clone https://github.com/your-username/servicenow-ai-assistant.git
cd servicenow-ai-assistant
```

#### **Set Up Development Environment:**
```bash
# Create virtual environment
python -m venv dev-env
source dev-env/bin/activate  # Linux/macOS
dev-env\Scripts\activate     # Windows

# Install dependencies
pip install -r requirements.txt
pip install -r requirements-dev.txt  # Development dependencies

# Install frontend dependencies
cd frontend
npm install
cd ..

# Set up pre-commit hooks
pre-commit install
```

#### **Configure for Development:**
```bash
# Copy config template
cp config.py.example config.py

# Set development-specific settings
# Edit config.py:
DEBUG = True
LOG_LEVEL = "DEBUG"
ENABLE_DEBUG_TOOLBAR = True
```

### **2. Development Workflow**

#### **Create Feature Branch:**
```bash
git checkout -b feature/your-feature-name
# or
git checkout -b bugfix/issue-description
```

#### **Make Changes:**
- Follow the coding standards below
- Write tests for new functionality
- Update documentation as needed
- Test thoroughly on your platform

#### **Commit Changes:**
```bash
# Stage changes
git add .

# Commit with descriptive message
git commit -m "feat: add incident priority filtering

- Add priority filter dropdown to dashboard
- Implement backend filtering logic
- Add tests for priority filtering
- Update documentation

Closes #123"
```

#### **Push and Create PR:**
```bash
git push origin feature/your-feature-name
# Create Pull Request on GitHub
```

## 📋 Coding Standards

### **Python (Backend)**

#### **Code Style:**
```python
# Use Black for formatting
black backend/ src/

# Use flake8 for linting
flake8 backend/ src/

# Use isort for import sorting
isort backend/ src/
```

#### **Best Practices:**
```python
# Type hints
def get_incidents(limit: int = 50) -> List[Dict[str, Any]]:
    """Get incidents from ServiceNow with type hints."""
    pass

# Docstrings
def process_incident(incident_data: dict) -> dict:
    """
    Process incident data for display.
    
    Args:
        incident_data: Raw incident data from ServiceNow
        
    Returns:
        Processed incident data with cleaned fields
        
    Raises:
        ValueError: If incident_data is invalid
    """
    pass

# Error handling
try:
    result = risky_operation()
except SpecificException as e:
    logger.error(f"Operation failed: {e}")
    raise
```

### **JavaScript/React (Frontend)**

#### **Code Style:**
```javascript
// Use Prettier for formatting
npm run format

// Use ESLint for linting
npm run lint
```

#### **Best Practices:**
```javascript
// Functional components with hooks
const IncidentCard = ({ incident, onUpdate }) => {
  const [loading, setLoading] = useState(false);
  
  const handleResolve = useCallback(async () => {
    setLoading(true);
    try {
      await resolveIncident(incident.number);
      onUpdate();
    } catch (error) {
      console.error('Failed to resolve incident:', error);
    } finally {
      setLoading(false);
    }
  }, [incident.number, onUpdate]);
  
  return (
    <div className="incident-card">
      {/* Component JSX */}
    </div>
  );
};

// PropTypes for type checking
IncidentCard.propTypes = {
  incident: PropTypes.object.isRequired,
  onUpdate: PropTypes.func.isRequired
};
```

### **Configuration**

#### **Adding New Config Options:**
```python
# In config.py.example, add with documentation
# ==========================================
# 🆕 New Feature Configuration
# ==========================================

# Enable new feature
ENABLE_NEW_FEATURE = True  # Enable the new feature

# New feature parameters
NEW_FEATURE_TIMEOUT = 30  # Timeout in seconds
NEW_FEATURE_MAX_ITEMS = 100  # Maximum items to process
```

#### **Using Config in Code:**
```python
# Always import config, don't import individual values
import config

# Use config values with fallbacks
timeout = getattr(config, 'NEW_FEATURE_TIMEOUT', 30)

# Feature toggles
if config.FEATURES.get('new_feature', False):
    # New feature code
    pass
```

## 🧪 Testing

### **Running Tests:**
```bash
# Backend tests
python -m pytest tests/ -v

# Frontend tests
cd frontend
npm test

# Integration tests
python -m pytest tests/integration/ -v

# Coverage report
python -m pytest --cov=src tests/
```

### **Writing Tests:**

#### **Backend Tests:**
```python
# tests/test_servicenow.py
import pytest
from unittest.mock import patch, MagicMock
from src.servicenow import get_incidents

def test_get_incidents_success():
    """Test successful incident retrieval."""
    with patch('src.servicenow.session') as mock_session:
        mock_response = MagicMock()
        mock_response.json.return_value = {
            'result': [{'number': 'INC0000123'}]
        }
        mock_session.get.return_value = mock_response
        
        incidents = get_incidents(limit=1)
        
        assert len(incidents) == 1
        assert incidents[0]['number'] == 'INC0000123'

def test_get_incidents_connection_error():
    """Test handling of connection errors."""
    with patch('src.servicenow.session') as mock_session:
        mock_session.get.side_effect = ConnectionError("Connection failed")
        
        with pytest.raises(ConnectionError):
            get_incidents()
```

#### **Frontend Tests:**
```javascript
// frontend/src/components/__tests__/IncidentCard.test.js
import { render, screen, fireEvent, waitFor } from '@testing-library/react';
import IncidentCard from '../IncidentCard';

const mockIncident = {
  number: 'INC0000123',
  short_description: 'Test incident',
  priority: '2',
  state: 'New'
};

test('renders incident information', () => {
  render(<IncidentCard incident={mockIncident} onUpdate={() => {}} />);
  
  expect(screen.getByText('INC0000123')).toBeInTheDocument();
  expect(screen.getByText('Test incident')).toBeInTheDocument();
});

test('handles resolve action', async () => {
  const mockOnUpdate = jest.fn();
  
  render(<IncidentCard incident={mockIncident} onUpdate={mockOnUpdate} />);
  
  fireEvent.click(screen.getByText('Resolve'));
  
  await waitFor(() => {
    expect(mockOnUpdate).toHaveBeenCalled();
  });
});
```

## 📚 Documentation Standards

### **Code Documentation:**
```python
# Comprehensive docstrings
def complex_function(param1: str, param2: int = 10) -> Dict[str, Any]:
    """
    Perform complex operation with detailed documentation.
    
    This function demonstrates proper documentation standards
    for the ServiceNow AI Assistant project.
    
    Args:
        param1: Description of first parameter
        param2: Description of second parameter with default
        
    Returns:
        Dictionary containing:
            - 'result': Operation result
            - 'status': Success/failure status
            - 'metadata': Additional information
            
    Raises:
        ValueError: When param1 is empty
        ConnectionError: When external service unavailable
        
    Example:
        >>> result = complex_function("test", 20)
        >>> print(result['status'])
        'success'
        
    Note:
        This function requires external service connectivity.
        
    Todo:
        - Add caching for improved performance
        - Support batch operations
    """
    pass
```

### **Markdown Documentation:**
```markdown
# Use clear headings hierarchy
## Main sections with ##
### Subsections with ###

# Code blocks with language specification
```python
def example_function():
    return "Hello, World!"
```

# Tables for structured information
| Feature | Status | Notes |
|---------|--------|-------|
| Authentication | ✅ Complete | OAuth2 support |
| Caching | 🚧 In Progress | Redis integration |

# Callout boxes for important information
> **⚠️ Warning:** This feature requires admin privileges.

> **💡 Tip:** Use virtual environments for development.

> **📝 Note:** Configuration changes require restart.
```

## 🔄 Pull Request Process

### **Before Submitting:**
- [ ] Code follows project standards
- [ ] Tests pass locally
- [ ] Documentation updated
- [ ] No merge conflicts
- [ ] Commit messages are descriptive

### **PR Description Template:**
```markdown
## Description
Brief description of changes made.

## Type of Change
- [ ] Bug fix (non-breaking change)
- [ ] New feature (non-breaking change)
- [ ] Breaking change (fix or feature that would cause existing functionality to not work as expected)
- [ ] Documentation update

## Testing
- [ ] Unit tests added/updated
- [ ] Integration tests pass
- [ ] Manual testing completed

## Screenshots (if applicable)
Add screenshots for UI changes.

## Checklist
- [ ] Code follows style guidelines
- [ ] Self-review completed
- [ ] Documentation updated
- [ ] No new warnings introduced

## Related Issues
Closes #123
Relates to #456
```

### **Review Process:**
1. **Automated Checks**: CI/CD pipeline runs tests
2. **Code Review**: Maintainers review code quality
3. **Testing**: Manual testing if needed
4. **Approval**: At least one maintainer approval required
5. **Merge**: Squash and merge to main branch

## 🏗️ Architecture Guidelines

### **Backend Architecture:**
```
backend/
├── api.py              # Main Flask application
├── routes/             # API route modules
│   ├── incidents.py    # Incident-related endpoints
│   ├── ai.py          # AI/chat endpoints
│   └── admin.py       # Administrative endpoints
├── services/          # Business logic
│   ├── servicenow.py  # ServiceNow integration
│   ├── ai_service.py  # AI/LLM integration
│   └── analytics.py   # Analytics and reporting
└── models/            # Data models
    ├── incident.py    # Incident data model
    └── user.py        # User data model
```

### **Frontend Architecture:**
```
frontend/src/
├── components/        # Reusable UI components
│   ├── common/       # Generic components
│   ├── incident/     # Incident-specific components
│   └── dashboard/    # Dashboard components
├── pages/            # Page-level components
├── hooks/            # Custom React hooks
├── services/         # API integration
├── utils/            # Utility functions
└── styles/           # CSS/styling
```

### **Design Patterns:**

#### **Backend Patterns:**
- **Repository Pattern**: For data access
- **Service Layer**: For business logic
- **Factory Pattern**: For component creation
- **Observer Pattern**: For event handling

#### **Frontend Patterns:**
- **Component Composition**: Build complex UIs from simple components
- **Custom Hooks**: Encapsulate stateful logic
- **Context API**: For global state management
- **Error Boundaries**: For graceful error handling

## 🔒 Security Guidelines

### **Backend Security:**
```python
# Input validation
from marshmallow import Schema, fields, validate

class IncidentSchema(Schema):
    priority = fields.Str(validate=validate.OneOf(['1', '2', '3', '4']))
    notes = fields.Str(validate=validate.Length(max=1000))

# SQL injection prevention (use parameterized queries)
# XSS prevention (sanitize inputs)
# CSRF protection (use Flask-WTF)
```

### **Frontend Security:**
```javascript
// XSS prevention
const sanitizeHtml = require('sanitize-html');

const SafeContent = ({ content }) => {
  const cleanContent = sanitizeHtml(content, {
    allowedTags: ['b', 'i', 'em', 'strong'],
    allowedAttributes: {}
  });
  
  return <div dangerouslySetInnerHTML={{ __html: cleanContent }} />;
};

// CSRF token handling
const apiCall = async (url, data) => {
  const csrfToken = document.querySelector('meta[name="csrf-token"]').content;
  
  return fetch(url, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
      'X-CSRF-Token': csrfToken
    },
    body: JSON.stringify(data)
  });
};
```

## 📊 Performance Guidelines

### **Backend Performance:**
```python
# Use caching for expensive operations
from functools import lru_cache

@lru_cache(maxsize=100)
def expensive_operation(param):
    # Expensive computation
    return result

# Database query optimization
# Use connection pooling
# Implement pagination for large datasets
```

### **Frontend Performance:**
```javascript
// Use React.memo for expensive components
const ExpensiveComponent = React.memo(({ data }) => {
  return <div>{/* Expensive rendering */}</div>;
});

// Use useMemo for expensive calculations
const ExpensiveCalculation = ({ items }) => {
  const result = useMemo(() => {
    return items.reduce((acc, item) => acc + item.value, 0);
  }, [items]);
  
  return <div>Total: {result}</div>;
};

// Lazy loading for large components
const LazyComponent = lazy(() => import('./HeavyComponent'));
```

## 🎯 Release Process

### **Version Numbering:**
- **Major**: Breaking changes (1.0.0 → 2.0.0)
- **Minor**: New features (1.0.0 → 1.1.0)
- **Patch**: Bug fixes (1.0.0 → 1.0.1)

### **Release Checklist:**
- [ ] All tests pass
- [ ] Documentation updated
- [ ] CHANGELOG.md updated
- [ ] Version bumped in package.json
- [ ] Release notes prepared
- [ ] Security review completed

## 🆘 Getting Help

### **Development Questions:**
- Check existing documentation
- Search GitHub Issues
- Ask in discussions
- Contact maintainers

### **Maintainers:**
- **Lead Developer**: @maintainer1
- **Frontend Lead**: @maintainer2
- **Documentation**: @maintainer3

---

**🎉 Thank you for contributing to the ServiceNow AI Assistant!** Your contributions help make this tool better for everyone in the ServiceNow community.
