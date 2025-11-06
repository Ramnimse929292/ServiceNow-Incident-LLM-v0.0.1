# 🔌 API Documentation - ServiceNow AI Assistant

This document provides comprehensive documentation for the backend API endpoints.

## 📋 Base Information

- **Base URL**: `http://localhost:5000/api`
- **Content-Type**: `application/json`
- **CORS**: Enabled for `http://localhost:3000`

## 🔍 Health & Status

### **GET /api/health**
Check if the backend service is running and healthy.

**Response:**
```json
{
  "status": "healthy",
  "model": "llama3.2:1b"
}
```

## 🎫 Incident Management

### **GET /api/incidents**
Retrieve incidents from ServiceNow.

**Parameters:**
- `limit` (optional): Number of incidents to fetch (default: from config)

**Example:**
```bash
GET /api/incidents?limit=25
```

**Response:**
```json
{
  "incidents": [
    {
      "sys_id": "abc123",
      "number": "INC0000123",
      "short_description": "Email server down",
      "description": "Users cannot access email",
      "priority": "2",
      "state": "New",
      "sys_created_on": "2024-11-05 12:00:00",
      "assigned_to": "John Doe",
      "assignment_group": "IT Support",
      "category": "Network"
    }
  ],
  "count": 1
}
```

### **GET /api/incidents/{incident_id}**
Get detailed information for a specific incident.

**Example:**
```bash
GET /api/incidents/INC0000123
```

**Response:**
```json
{
  "incident": {
    "sys_id": "abc123",
    "number": "INC0000123",
    "short_description": "Email server down",
    "description": "Detailed description...",
    "priority": "2",
    "state": "New",
    "work_notes": "Investigation started...",
    "resolution_notes": "",
    "sys_created_on": "2024-11-05 12:00:00",
    "assigned_to": "John Doe",
    "assignment_group": "IT Support"
  }
}
```

### **POST /api/incidents/{incident_id}/resolve**
Mark an incident as resolved.

**Request Body:**
```json
{
  "resolution_notes": "Issue resolved by restarting email service"
}
```

**Response:**
```json
{
  "success": true,
  "message": "Incident INC0000123 resolved successfully",
  "simulated": true,
  "note": "Your ServiceNow user has read-only access..."
}
```

### **POST /api/incidents/{incident_id}/assign**
Assign an incident to a team.

**Request Body:**
```json
{
  "assignment_group": "Network Team"
}
```

**Response:**
```json
{
  "success": true,
  "message": "Incident INC0000123 assigned to Network Team",
  "simulated": true
}
```

### **POST /api/incidents/{incident_id}/priority**
Change incident priority.

**Request Body:**
```json
{
  "priority": "1"
}
```

**Response:**
```json
{
  "success": true,
  "message": "Priority updated to Critical",
  "simulated": true
}
```

### **POST /api/incidents/{incident_id}/notes**
Add work notes to an incident.

**Request Body:**
```json
{
  "notes": "Contacted user, issue confirmed"
}
```

**Response:**
```json
{
  "success": true,
  "message": "Notes added to incident INC0000123"
}
```

## 👥 Assignment Groups

### **GET /api/assignment-groups**
Get list of assignment groups/teams.

**Response:**
```json
{
  "assignment_groups": [
    "Network Team",
    "Application Team",
    "Database Team",
    "Security Team",
    "Infrastructure Team"
  ],
  "count": 5
}
```

## 🔗 Related Content

### **GET /api/incidents/{incident_id}/related**
Find incidents related to the specified incident.

**Response:**
```json
{
  "related_incidents": [
    {
      "number": "INC0000124",
      "short_description": "Similar email issue",
      "similarity_score": 0.85,
      "state": "Resolved"
    }
  ],
  "count": 1
}
```

### **GET /api/incidents/{incident_id}/kb-articles**
Get knowledge base articles related to an incident.

**Response:**
```json
{
  "kb_articles": [
    {
      "number": "KB0000456",
      "title": "Email Server Troubleshooting",
      "short_description": "Steps to diagnose email issues",
      "url": "https://instance.service-now.com/kb_view.do?sys_id=..."
    }
  ],
  "count": 1
}
```

### **GET /api/incidents/{incident_id}/problem-tasks**
Get problem tasks related to an incident.

**Response:**
```json
{
  "problem_tasks": [
    {
      "number": "PTASK0000789",
      "short_description": "Investigate email server capacity",
      "state": "Work in Progress",
      "assigned_to": "System Admin"
    }
  ],
  "count": 1
}
```

## 🤖 AI Features

### **POST /api/chat**
Chat with AI about incidents and SOPs.

**Request Body:**
```json
{
  "message": "How do I troubleshoot email server issues?",
  "incident": {
    "number": "INC0000123",
    "short_description": "Email server down"
  },
  "model": "llama3.2:1b"
}
```

**Response:**
```json
{
  "response": "Based on the incident and our SOPs, here are the troubleshooting steps..."
}
```

### **POST /api/ask-ai**
Ask AI questions about incidents and procedures.

**Request Body:**
```json
{
  "query": "What are the common causes of email server failures?",
  "model": "llama3.2:1b"
}
```

**Response:**
```json
{
  "response": "Common causes of email server failures include..."
}
```

## 📄 Document Management

### **POST /api/upload-sop**
Upload Standard Operating Procedure documents.

**Request:**
- **Content-Type**: `multipart/form-data`
- **file**: Document file (PDF, DOCX, TXT, MD)
- **category**: Document category (optional)
- **tags**: Comma-separated tags (optional)

**Response:**
```json
{
  "success": true,
  "message": "Document processed successfully",
  "filename": "email_troubleshooting.pdf",
  "chunks": 15
}
```

### **GET /api/documents**
List uploaded SOP documents.

**Response:**
```json
{
  "documents": [
    {
      "filename": "email_troubleshooting.pdf",
      "category": "Network",
      "tags": "email,troubleshooting",
      "upload_date": "2024-11-05T12:00:00Z",
      "chunks": 15
    }
  ],
  "count": 1
}
```

## 📊 Analytics

### **GET /api/analytics/trends**
Get incident trend analysis.

**Parameters:**
- `days` (optional): Number of days to analyze (default: 7)

**Response:**
```json
{
  "trend_report": {
    "total_incidents": 150,
    "daily_average": 21.4,
    "trend": "increasing",
    "peak_day": "Monday",
    "common_categories": ["Network", "Application", "Hardware"]
  }
}
```

### **GET /api/analytics/priority-distribution**
Get incidents grouped by priority.

**Response:**
```json
{
  "priority_distribution": {
    "1": {"count": 5, "label": "Critical"},
    "2": {"count": 15, "label": "High"},
    "3": {"count": 45, "label": "Medium"},
    "4": {"count": 85, "label": "Low"}
  }
}
```

### **GET /api/incidents/{incident_id}/analyze**
Get AI-powered incident analysis.

**Response:**
```json
{
  "analysis": {
    "severity_assessment": "High impact on business operations",
    "root_cause_suggestions": [
      "Hardware failure",
      "Configuration issue",
      "Network connectivity"
    ],
    "recommended_actions": [
      "Check server hardware status",
      "Review recent configuration changes",
      "Test network connectivity"
    ],
    "similar_incidents": ["INC0000124", "INC0000098"]
  }
}
```

### **GET /api/incidents/{incident_id}/rca**
Generate Root Cause Analysis report.

**Response:**
```json
{
  "rca_report": {
    "incident_summary": "Email server outage affecting 500+ users",
    "timeline": [
      "12:00 - First reports received",
      "12:05 - Issue confirmed",
      "12:30 - Root cause identified"
    ],
    "root_cause": "Disk space exhaustion on mail server",
    "contributing_factors": ["Lack of monitoring", "No disk cleanup policy"],
    "resolution": "Cleared disk space and implemented monitoring",
    "prevention": "Set up automated disk cleanup and alerting"
  }
}
```

## 🔧 Administrative

### **GET /api/stats**
Get application statistics and performance metrics.

**Response:**
```json
{
  "stats": {
    "total_actions": 156,
    "actions_by_type": {
      "resolve": 45,
      "assign": 67,
      "priority_change": 23,
      "notes": 21
    },
    "unique_incidents": 89,
    "average_rating": 4.2,
    "cache_stats": {
      "hits": 234,
      "misses": 45,
      "hit_ratio": 0.84
    }
  }
}
```

## 🚨 Error Responses

### **Standard Error Format:**
```json
{
  "error": "Error description",
  "code": "ERROR_CODE",
  "details": "Additional error details"
}
```

### **Common HTTP Status Codes:**
- **200**: Success
- **400**: Bad Request (invalid parameters)
- **401**: Unauthorized (ServiceNow credentials)
- **403**: Forbidden (insufficient permissions)
- **404**: Not Found (incident/resource not found)
- **500**: Internal Server Error

### **Example Error Responses:**

**ServiceNow Connection Error:**
```json
{
  "error": "Failed to connect to ServiceNow",
  "code": "SERVICENOW_CONNECTION_ERROR",
  "details": "Check your SERVICENOW_INSTANCE and credentials"
}
```

**Ollama Connection Error:**
```json
{
  "error": "AI service unavailable",
  "code": "OLLAMA_CONNECTION_ERROR",
  "details": "Ensure Ollama is running on http://localhost:11434"
}
```

**Permission Error:**
```json
{
  "success": false,
  "simulated": true,
  "message": "Action simulated - no write permissions",
  "note": "Contact your ServiceNow administrator for write access"
}
```

## 🔒 Security Considerations

### **Authentication:**
- Currently uses ServiceNow credentials from config
- Future versions may include API key authentication

### **Rate Limiting:**
- Configurable via `config.py`
- Default: 100 requests/minute for general API
- AI endpoints: 20 requests/minute

### **CORS Policy:**
- Restricted to frontend origin by default
- Configurable via `CORS_ORIGINS` in config

### **Data Sanitization:**
- All inputs are sanitized if `SANITIZE_INPUTS = True`
- Sensitive data masked in logs if `MASK_SENSITIVE_DATA = True`

## 📝 Usage Examples

### **Python Client:**
```python
import requests

# Get incidents
response = requests.get('http://localhost:5000/api/incidents?limit=10')
incidents = response.json()

# Chat with AI
chat_data = {
    "message": "How do I resolve this issue?",
    "incident": incidents['incidents'][0]
}
response = requests.post('http://localhost:5000/api/chat', json=chat_data)
ai_response = response.json()
```

### **JavaScript/Frontend:**
```javascript
// Fetch incidents
const incidents = await fetch('/api/incidents?limit=10')
  .then(res => res.json());

// Resolve incident
const result = await fetch(`/api/incidents/${incidentId}/resolve`, {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({ resolution_notes: 'Fixed by restart' })
}).then(res => res.json());
```

### **cURL Examples:**
```bash
# Health check
curl http://localhost:5000/api/health

# Get incidents
curl "http://localhost:5000/api/incidents?limit=5"

# Resolve incident
curl -X POST http://localhost:5000/api/incidents/INC0000123/resolve \
  -H "Content-Type: application/json" \
  -d '{"resolution_notes": "Issue resolved"}'

# Chat with AI
curl -X POST http://localhost:5000/api/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "How to troubleshoot email issues?"}'
```

---

**🔗 Base URL**: `http://localhost:5000/api`  
**📊 Total Endpoints**: 20+ endpoints covering incidents, AI, analytics, and administration  
**🔒 Authentication**: ServiceNow credentials via configuration  
**📝 Format**: All responses in JSON format with consistent error handling
