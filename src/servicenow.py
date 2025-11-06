import requests
from requests.auth import HTTPBasicAuth
import json
import logging
import time
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry
import config

# Configure logging
logger = logging.getLogger(__name__)

# Create session with retry strategy
def create_session():
    session = requests.Session()
    
    # Configure retry strategy
    retry_strategy = Retry(
        total=config.SERVICENOW_MAX_RETRIES,
        backoff_factor=1,
        status_forcelist=[429, 500, 502, 503, 504],
    )
    
    adapter = HTTPAdapter(
        max_retries=retry_strategy,
        pool_connections=config.SERVICENOW_POOL_SIZE,
        pool_maxsize=config.SERVICENOW_POOL_SIZE
    )
    
    session.mount("http://", adapter)
    session.mount("https://", adapter)
    
    return session

# Global session
session = create_session()

def test_connection():
    """Test the ServiceNow connection and print detailed information"""
    try:
        url = f"{config.SERVICENOW_INSTANCE}/api/now/table/incident?sysparm_limit=1"
        headers = {"Accept": "application/json"}
        logger.info(f"Testing connection to: {config.SERVICENOW_INSTANCE}")
        
        resp = session.get(
            url, 
            auth=HTTPBasicAuth(config.SERVICENOW_USER, config.SERVICENOW_PASSWORD), 
            headers=headers,
            timeout=config.SERVICENOW_TIMEOUT,
            verify=config.SERVICENOW_VERIFY_SSL
        )
        
        print(f"Response Status Code: {resp.status_code}")
        print(f"Response Headers: {json.dumps(dict(resp.headers), indent=2)}")
        
        if resp.status_code == 200:
            data = resp.json()
            print(f"Successfully connected to ServiceNow")
            print(f"Number of incidents found: {len(data.get('result', []))}")
            return True
        else:
            print(f"Failed to connect. Response: {resp.text}")
            return False
    except Exception as e:
        print(f"Error connecting to ServiceNow: {str(e)}")
        return False

def update_incident(incident_sys_id, updates):
    """Update incident in ServiceNow"""
    url = f"{config.SERVICENOW_INSTANCE}/api/now/table/incident/{incident_sys_id}"
    headers = {"Content-Type": "application/json", "Accept": "application/json"}
    try:
        resp = session.patch(
            url, 
            auth=HTTPBasicAuth(config.SERVICENOW_USER, config.SERVICENOW_PASSWORD), 
            headers=headers, 
            json=updates,
            timeout=config.SERVICENOW_TIMEOUT,
            verify=config.SERVICENOW_VERIFY_SSL
        )
        
        # Check for permission errors
        if resp.status_code == 403:
            return {
                "error": "Permission denied",
                "message": "Your ServiceNow user doesn't have permission to update incidents. Please contact your ServiceNow administrator to grant 'incident.write' or 'itil' role.",
                "simulated": True,
                "updates": updates
            }
        
        resp.raise_for_status()
        return resp.json()
    except requests.exceptions.HTTPError as e:
        if e.response.status_code == 403:
            return {
                "error": "Permission denied",
                "message": "Your ServiceNow user doesn't have permission to update incidents. Please contact your ServiceNow administrator to grant 'incident.write' or 'itil' role.",
                "simulated": True,
                "updates": updates
            }
        print(f"HTTP Error updating incident: {str(e)}")
        return {"error": str(e)}
    except requests.exceptions.RequestException as e:
        print(f"Error updating incident: {str(e)}")
        return {"error": str(e)}

def get_incidents(limit=None, query=None):
    # Use config default if limit not specified
    limit = limit or config.DEFAULT_INCIDENT_LIMIT
    
    # Build query parameters
    params = {
        'sysparm_limit': limit,
        'sysparm_query': 'ORDERBYDESCsys_created_on',  # Get newest incidents first
        'sysparm_display_value': 'true',  # Get readable values
        'sysparm_fields': 'number,short_description,description,priority,state,sys_created_on,assigned_to,assignment_group,category,sys_id'  # Specific fields we want
    }
    
    # Add additional query if provided
    if query:
        params['sysparm_query'] = f"{params['sysparm_query']}^{query}"

    url = f"{config.SERVICENOW_INSTANCE}/api/now/table/incident"
    headers = {"Accept": "application/json"}
    
    try:
        logger.info(f"Fetching {limit} incidents from ServiceNow")
        resp = session.get(
            url, 
            auth=HTTPBasicAuth(config.SERVICENOW_USER, config.SERVICENOW_PASSWORD),
            headers=headers,
            params=params,
            timeout=config.SERVICENOW_TIMEOUT,
            verify=config.SERVICENOW_VERIFY_SSL
        )
        resp.raise_for_status()  # Raise an error for bad status codes
        
        data = resp.json()
        incidents = data.get("result", [])
        
        print(f"\nRetrieved {len(incidents)} incidents")
        print("\nIncident details:")
        for inc in incidents:
            print(f"\nNumber: {inc.get('number')}")
            print(f"Description: {inc.get('short_description')}")
            print(f"Priority: {inc.get('priority')}")
            print(f"State: {inc.get('state')}")
            print(f"Created: {inc.get('sys_created_on')}")
            print(f"Category: {inc.get('category', 'Not categorized')}")
            print("-" * 50)
            
        return incidents
    except requests.exceptions.RequestException as e:
        print(f"Error getting incidents: {str(e)}")
        return []

def search_related_incidents(incident_description, category=None, limit=5):
    """Search for related incidents based on description and category"""
    try:
        # Build search query
        search_terms = incident_description.split()[:5]  # Use first 5 words for search
        query_parts = []
        
        for term in search_terms:
            if len(term) > 3:  # Only search terms longer than 3 characters
                query_parts.append(f"short_descriptionLIKE{term}^ORdescriptionLIKE{term}")
        
        if category:
            query_parts.append(f"category={category}")
        
        query = "^OR".join(query_parts) if query_parts else ""
        
        params = {
            'sysparm_limit': limit,
            'sysparm_query': f"{query}^ORDERBYDESCsys_created_on",
            'sysparm_display_value': 'true',
            'sysparm_fields': 'number,short_description,description,priority,state,sys_created_on,category,resolution_notes'
        }
        
        url = f"{config.SERVICENOW_INSTANCE}/api/now/table/incident"
        headers = {"Accept": "application/json"}
        
        resp = session.get(
            url,
            auth=HTTPBasicAuth(config.SERVICENOW_USER, config.SERVICENOW_PASSWORD),
            headers=headers,
            params=params,
            timeout=config.SERVICENOW_TIMEOUT,
            verify=config.SERVICENOW_VERIFY_SSL
        )
        resp.raise_for_status()
        
        data = resp.json()
        return data.get("result", [])
    except requests.exceptions.RequestException as e:
        print(f"Error searching related incidents: {str(e)}")
        return []

def search_kb_articles(search_text, limit=5):
    """Search for knowledge base articles"""
    try:
        if not search_text or len(search_text.strip()) == 0:
            print("No search text provided for KB articles")
            return []
            
        print(f"Searching KB articles for: {search_text}")
        
        # Try to search, but if no results, get recent articles
        search_term = search_text.strip()
        
        # First try specific search
        search_query = f"short_descriptionLIKE{search_term}"
        params = {
            'sysparm_limit': limit,
            'sysparm_query': f"{search_query}^ORDERBYDESCsys_created_on",
            'sysparm_display_value': 'true',
            'sysparm_fields': 'number,short_description,text,kb_category,sys_created_on,sys_id'
        }
        
        url = f"{config.SERVICENOW_INSTANCE}/api/now/table/kb_knowledge"
        headers = {"Accept": "application/json"}
        
        print(f"KB API URL: {url}")
        print(f"KB Query: {params['sysparm_query']}")
        
        resp = session.get(
            url,
            auth=HTTPBasicAuth(config.SERVICENOW_USER, config.SERVICENOW_PASSWORD),
            headers=headers,
            params=params,
            timeout=15
        )
        
        print(f"KB API Response Status: {resp.status_code}")
        
        if resp.status_code == 200:
            data = resp.json()
            articles = data.get("result", [])
            print(f"Found {len(articles)} KB articles with specific search")
            
            # If no results with specific search, try getting recent articles
            if len(articles) == 0:
                print("No specific results, trying recent articles...")
                params['sysparm_query'] = "ORDERBYDESCsys_created_on"
                resp2 = requests.get(url, auth=HTTPBasicAuth(SERVICENOW_USER, SERVICENOW_PASSWORD), 
                                   headers=headers, params=params, timeout=15)
                if resp2.status_code == 200:
                    data2 = resp2.json()
                    articles = data2.get("result", [])
                    print(f"Found {len(articles)} recent KB articles")
            
            return articles
        else:
            print(f"KB API Error: {resp.status_code} - {resp.text}")
            return []
            
    except requests.exceptions.Timeout:
        print("KB search timed out")
        return []
    except requests.exceptions.RequestException as e:
        print(f"KB API Request Error: {str(e)}")
        return []
    except Exception as e:
        print(f"Unexpected KB search error: {str(e)}")
        return []

def search_problem_tasks(incident_description, limit=5):
    """Search for problem tasks related to incident"""
    try:
        if not incident_description or len(incident_description.strip()) == 0:
            return []
            
        # Build search query for problem tasks
        search_terms = incident_description.split()[:5]
        query_parts = []
        
        for term in search_terms:
            if len(term) > 3:
                query_parts.append(f"short_descriptionLIKE{term}^ORdescriptionLIKE{term}")
        
        if not query_parts:
            return []
            
        query = "^OR".join(query_parts)
        
        params = {
            'sysparm_limit': limit,
            'sysparm_query': f"{query}^ORDERBYDESCsys_created_on",
            'sysparm_display_value': 'true',
            'sysparm_fields': 'number,short_description,description,state,priority,sys_created_on,assigned_to,sys_id'
        }
        
        url = f"{config.SERVICENOW_INSTANCE}/api/now/table/problem"
        headers = {"Accept": "application/json"}
        
        resp = session.get(
            url,
            auth=HTTPBasicAuth(config.SERVICENOW_USER, config.SERVICENOW_PASSWORD),
            headers=headers,
            params=params,
            timeout=10
        )
        resp.raise_for_status()
        
        data = resp.json()
        return data.get("result", [])
    except requests.exceptions.RequestException as e:
        print(f"Error searching problem tasks: {str(e)}")
        return []
    except Exception as e:
        print(f"Unexpected error in search_problem_tasks: {str(e)}")
        return []

def resolve_incident(incident_sys_id, resolution_notes, resolution_code="Solved (Permanently)"):
    """Resolve an incident in ServiceNow"""
    try:
        updates = {
            "state": "6",  # Resolved state
            "close_code": resolution_code,
            "close_notes": resolution_notes
        }
        result = update_incident(incident_sys_id, updates)
        
        # If simulated due to permissions, return success with note
        if result.get('simulated'):
            return {
                "success": True,
                "simulated": True,
                "message": "Action simulated (no write permission)",
                "details": result.get('message'),
                "updates": updates
            }
        
        # If no error, return success
        if 'error' not in result:
            return {"success": True, "result": result}
        
        return result
    except Exception as e:
        print(f"Error resolving incident: {str(e)}")
        return {"error": str(e)}

def assign_incident(incident_sys_id, assignment_group):
    """Assign incident to a team"""
    try:
        updates = {
            "assignment_group": assignment_group
        }
        result = update_incident(incident_sys_id, updates)
        
        # If simulated due to permissions, return success with note
        if result.get('simulated'):
            return {
                "success": True,
                "simulated": True,
                "message": "Action simulated (no write permission)",
                "details": result.get('message'),
                "updates": updates
            }
        
        return result
    except Exception as e:
        print(f"Error assigning incident: {str(e)}")
        return {"error": str(e)}

def change_priority(incident_sys_id, priority):
    """Change incident priority"""
    try:
        updates = {
            "priority": priority
        }
        result = update_incident(incident_sys_id, updates)
        
        # If simulated due to permissions, return success with note
        if result.get('simulated'):
            return {
                "success": True,
                "simulated": True,
                "message": "Action simulated (no write permission)",
                "details": result.get('message'),
                "updates": updates
            }
        
        # If no error, return success
        if 'error' not in result:
            return {"success": True, "result": result}
        
        return result
    except Exception as e:
        print(f"Error changing priority: {str(e)}")
        return {"error": str(e)}

def add_work_notes(incident_sys_id, notes):
    """Add work notes to incident"""
    try:
        updates = {
            "work_notes": notes
        }
        result = update_incident(incident_sys_id, updates)
        
        # If simulated due to permissions, return success with note
        if result.get('simulated'):
            return {
                "success": True,
                "simulated": True,
                "message": "Action simulated (no write permission)",
                "details": result.get('message'),
                "updates": updates
            }
        
        return result
    except Exception as e:
        print(f"Error adding notes: {str(e)}")
        return {"error": str(e)}

def get_assignment_groups(limit=50):
    """Get assignment groups from ServiceNow"""
    try:
        params = {
            'sysparm_limit': limit,
            'sysparm_query': 'active=true^ORDERBYname',
            'sysparm_display_value': 'true',
            'sysparm_fields': 'name,sys_id,description'
        }
        
        url = f"{config.SERVICENOW_INSTANCE}/api/now/table/sys_user_group"
        headers = {"Accept": "application/json"}
        
        resp = session.get(
            url,
            auth=HTTPBasicAuth(config.SERVICENOW_USER, config.SERVICENOW_PASSWORD),
            headers=headers,
            params=params,
            timeout=config.SERVICENOW_TIMEOUT,
            verify=config.SERVICENOW_VERIFY_SSL
        )
        resp.raise_for_status()
        
        data = resp.json()
        groups = data.get("result", [])
        
        # Format the groups
        formatted_groups = []
        for group in groups:
            if group and isinstance(group, dict):
                formatted_groups.append({
                    'name': group.get('name', 'Unknown'),
                    'sys_id': group.get('sys_id', ''),
                    'description': group.get('description', '')
                })
        
        return formatted_groups
    except requests.exceptions.RequestException as e:
        print(f"Error fetching assignment groups: {str(e)}")
        # Return default groups if API fails
        return [
            {'name': 'Network Team', 'sys_id': 'network', 'description': 'Network Support'},
            {'name': 'Application Team', 'sys_id': 'app', 'description': 'Application Support'},
            {'name': 'Database Team', 'sys_id': 'db', 'description': 'Database Support'},
            {'name': 'Security Team', 'sys_id': 'security', 'description': 'Security Support'},
            {'name': 'Infrastructure Team', 'sys_id': 'infra', 'description': 'Infrastructure Support'}
        ]
    except Exception as e:
        print(f"Unexpected error fetching assignment groups: {str(e)}")
        return []
