"""
Middleware Service Layer
Handles data transformation, routing, and caching between ServiceNow and LLM
"""

import json
import hashlib
import time
from typing import Dict, Any, Optional, List
from datetime import datetime, timedelta
from collections import OrderedDict


class SimpleCache:
    """Simple in-memory cache with TTL (Time To Live)"""
    
    def __init__(self, max_size: int = 100, default_ttl: int = 300):
        self.cache = OrderedDict()
        self.max_size = max_size
        self.default_ttl = default_ttl  # seconds
        self.timestamps = {}
    
    def get(self, key: str) -> Optional[Any]:
        """Get value from cache if not expired"""
        if key not in self.cache:
            return None
        
        # Check if expired
        if time.time() - self.timestamps[key] > self.default_ttl:
            self.delete(key)
            return None
        
        # Move to end (most recently used)
        self.cache.move_to_end(key)
        return self.cache[key]
    
    def set(self, key: str, value: Any, ttl: Optional[int] = None):
        """Set value in cache with TTL"""
        if key in self.cache:
            del self.cache[key]
        
        self.cache[key] = value
        self.timestamps[key] = time.time()
        
        # Remove oldest if over max size
        if len(self.cache) > self.max_size:
            oldest_key = next(iter(self.cache))
            self.delete(oldest_key)
    
    def delete(self, key: str):
        """Delete key from cache"""
        if key in self.cache:
            del self.cache[key]
        if key in self.timestamps:
            del self.timestamps[key]
    
    def clear(self):
        """Clear all cache"""
        self.cache.clear()
        self.timestamps.clear()
    
    def get_stats(self) -> Dict:
        """Get cache statistics"""
        return {
            "size": len(self.cache),
            "max_size": self.max_size,
            "keys": list(self.cache.keys())
        }


class IncidentContextBuilder:
    """Builds comprehensive context for incidents"""
    
    def __init__(self):
        self.required_fields = [
            'number', 'short_description', 'description', 'priority',
            'state', 'category', 'subcategory', 'assignment_group',
            'assigned_to', 'impact', 'urgency', 'sys_created_on'
        ]
    
    def build_context(self, incident: Dict[str, Any], 
                     related_incidents: Optional[List[Dict]] = None,
                     kb_articles: Optional[List[Dict]] = None) -> Dict[str, Any]:
        """Build comprehensive context for LLM"""
        
        context = {
            "incident_details": self._extract_incident_details(incident),
            "metadata": self._extract_metadata(incident),
            "timeline": self._build_timeline(incident),
            "relationships": self._build_relationships(incident, related_incidents),
            "knowledge": self._build_knowledge_context(kb_articles),
            "context_summary": self._generate_summary(incident)
        }
        
        return context
    
    def _extract_incident_details(self, incident: Dict) -> Dict:
        """Extract key incident details"""
        details = {}
        for field in self.required_fields:
            value = incident.get(field, 'N/A')
            if isinstance(value, dict):
                value = value.get('display_value', value.get('value', 'N/A'))
            details[field] = value
        return details
    
    def _extract_metadata(self, incident: Dict) -> Dict:
        """Extract metadata"""
        return {
            "ci": incident.get('cmdb_ci', {}).get('display_value', 'N/A'),
            "caller": incident.get('caller_id', {}).get('display_value', 'N/A'),
            "opened_by": incident.get('opened_by', {}).get('display_value', 'N/A'),
            "location": incident.get('location', {}).get('display_value', 'N/A'),
            "company": incident.get('company', {}).get('display_value', 'N/A')
        }
    
    def _build_timeline(self, incident: Dict) -> Dict:
        """Build incident timeline"""
        return {
            "created": incident.get('sys_created_on', 'N/A'),
            "updated": incident.get('sys_updated_on', 'N/A'),
            "resolved": incident.get('resolved_at', 'N/A'),
            "closed": incident.get('closed_at', 'N/A')
        }
    
    def _build_relationships(self, incident: Dict, related: Optional[List]) -> Dict:
        """Build relationships context"""
        return {
            "related_count": len(related) if related else 0,
            "related_incidents": [r.get('number') for r in (related or [])[:5]],
            "parent": incident.get('parent_incident', {}).get('display_value', None),
            "child_count": incident.get('child_incidents', {}).get('count', 0)
        }
    
    def _build_knowledge_context(self, kb_articles: Optional[List]) -> Dict:
        """Build knowledge base context"""
        if not kb_articles:
            return {"available": False, "count": 0}
        
        return {
            "available": True,
            "count": len(kb_articles),
            "articles": [
                {
                    "number": kb.get('number'),
                    "title": kb.get('short_description')
                }
                for kb in kb_articles[:3]
            ]
        }
    
    def _generate_summary(self, incident: Dict) -> str:
        """Generate context summary"""
        number = incident.get('number', 'Unknown')
        priority = incident.get('priority', 'Unknown')
        state = incident.get('state', 'Unknown')
        category = incident.get('category', 'Unknown')
        
        summary = f"Incident {number} (Priority: {priority}, State: {state}, Category: {category})"
        return summary


class DataTransformer:
    """Transform data between ServiceNow and application format"""
    
    @staticmethod
    def servicenow_to_app(incident: Dict) -> Dict:
        """Transform ServiceNow incident to app format"""
        def safe_get(obj, key, default='N/A'):
            value = obj.get(key, default)
            if isinstance(value, dict):
                return value.get('display_value', value.get('value', default))
            return value
        
        return {
            "number": safe_get(incident, 'number'),
            "short_description": safe_get(incident, 'short_description'),
            "description": safe_get(incident, 'description'),
            "priority": safe_get(incident, 'priority'),
            "state": safe_get(incident, 'state'),
            "category": safe_get(incident, 'category'),
            "subcategory": safe_get(incident, 'subcategory'),
            "assignment_group": safe_get(incident, 'assignment_group'),
            "assigned_to": safe_get(incident, 'assigned_to'),
            "impact": safe_get(incident, 'impact'),
            "urgency": safe_get(incident, 'urgency'),
            "sys_created_on": safe_get(incident, 'sys_created_on'),
            "sys_updated_on": safe_get(incident, 'sys_updated_on')
        }
    
    @staticmethod
    def app_to_servicenow(incident: Dict) -> Dict:
        """Transform app format to ServiceNow format"""
        return {
            key: value for key, value in incident.items()
            if value != 'N/A' and value is not None
        }


class AuditLogger:
    """Audit and logging for all chatbot actions"""
    
    def __init__(self, log_file: str = "logs/audit.log"):
        self.log_file = log_file
        import os
        os.makedirs(os.path.dirname(log_file), exist_ok=True)
    
    def log_action(self, action: str, user: str, incident_id: str, 
                   details: Optional[Dict] = None, success: bool = True):
        """Log an action"""
        log_entry = {
            "timestamp": datetime.now().isoformat(),
            "action": action,
            "user": user,
            "incident_id": incident_id,
            "success": success,
            "details": details or {}
        }
        
        with open(self.log_file, 'a') as f:
            f.write(json.dumps(log_entry) + '\n')
    
    def log_llm_call(self, incident_id: str, prompt: str, response: str, 
                     tokens: Optional[int] = None):
        """Log LLM API call"""
        self.log_action(
            action="llm_call",
            user="system",
            incident_id=incident_id,
            details={
                "prompt_length": len(prompt),
                "response_length": len(response),
                "tokens": tokens
            }
        )
    
    def log_error(self, error: str, incident_id: str, context: Optional[Dict] = None):
        """Log an error"""
        self.log_action(
            action="error",
            user="system",
            incident_id=incident_id,
            details={"error": error, "context": context},
            success=False
        )
    
    def get_logs(self, limit: int = 100) -> List[Dict]:
        """Get recent logs"""
        logs = []
        try:
            with open(self.log_file, 'r') as f:
                for line in f:
                    logs.append(json.loads(line))
        except FileNotFoundError:
            return []
        
        return logs[-limit:]


class FeedbackManager:
    """Manage user feedback for chatbot responses"""
    
    def __init__(self, feedback_file: str = "logs/feedback.json"):
        self.feedback_file = feedback_file
        import os
        os.makedirs(os.path.dirname(feedback_file), exist_ok=True)
        self.feedback = self._load_feedback()
    
    def add_feedback(self, incident_id: str, message_id: str, 
                     rating: int, comment: Optional[str] = None):
        """Add user feedback"""
        feedback_entry = {
            "timestamp": datetime.now().isoformat(),
            "incident_id": incident_id,
            "message_id": message_id,
            "rating": rating,  # 1-5 stars
            "comment": comment
        }
        
        if incident_id not in self.feedback:
            self.feedback[incident_id] = []
        
        self.feedback[incident_id].append(feedback_entry)
        self._save_feedback()
    
    def get_feedback(self, incident_id: Optional[str] = None) -> List[Dict]:
        """Get feedback"""
        if incident_id:
            return self.feedback.get(incident_id, [])
        return self.feedback
    
    def get_average_rating(self, incident_id: Optional[str] = None) -> float:
        """Get average rating"""
        if incident_id:
            feedback_list = self.feedback.get(incident_id, [])
        else:
            feedback_list = [f for feedbacks in self.feedback.values() for f in feedbacks]
        
        if not feedback_list:
            return 0.0
        
        total = sum(f['rating'] for f in feedback_list)
        return total / len(feedback_list)
    
    def _load_feedback(self) -> Dict:
        """Load feedback from file"""
        try:
            with open(self.feedback_file, 'r') as f:
                return json.load(f)
        except FileNotFoundError:
            return {}
    
    def _save_feedback(self):
        """Save feedback to file"""
        with open(self.feedback_file, 'w') as f:
            json.dump(self.feedback, f, indent=2)
