"""
Conversation Memory Manager
Maintains user context across chat sessions with incident-specific memory
"""

import json
import os
from datetime import datetime
from typing import List, Dict, Any, Optional
from collections import defaultdict


class ConversationMemory:
    """Manages conversation history and context for each incident"""
    
    def __init__(self, storage_path: str = "conversation_logs"):
        self.storage_path = storage_path
        self.sessions = defaultdict(list)  # incident_id -> messages
        self.context = defaultdict(dict)   # incident_id -> context data
        
        # Create storage directory
        os.makedirs(storage_path, exist_ok=True)
    
    def add_message(self, incident_id: str, role: str, content: str, metadata: Optional[Dict] = None):
        """Add a message to conversation history"""
        message = {
            "role": role,  # 'user' or 'assistant'
            "content": content,
            "timestamp": datetime.now().isoformat(),
            "metadata": metadata or {}
        }
        
        self.sessions[incident_id].append(message)
        self._save_session(incident_id)
    
    def get_history(self, incident_id: str, limit: int = 10) -> List[Dict]:
        """Get conversation history for an incident"""
        messages = self.sessions.get(incident_id, [])
        return messages[-limit:] if limit else messages
    
    def set_context(self, incident_id: str, key: str, value: Any):
        """Set context data for an incident"""
        self.context[incident_id][key] = value
        self._save_context(incident_id)
    
    def get_context(self, incident_id: str, key: str = None) -> Any:
        """Get context data for an incident"""
        if key:
            return self.context.get(incident_id, {}).get(key)
        return self.context.get(incident_id, {})
    
    def clear_session(self, incident_id: str):
        """Clear conversation history for an incident"""
        if incident_id in self.sessions:
            del self.sessions[incident_id]
        if incident_id in self.context:
            del self.context[incident_id]
        
        # Remove files
        session_file = os.path.join(self.storage_path, f"{incident_id}_session.json")
        context_file = os.path.join(self.storage_path, f"{incident_id}_context.json")
        
        for file in [session_file, context_file]:
            if os.path.exists(file):
                os.remove(file)
    
    def get_summary(self, incident_id: str) -> str:
        """Generate a summary of the conversation"""
        messages = self.get_history(incident_id)
        
        if not messages:
            return "No conversation history"
        
        user_messages = [m for m in messages if m['role'] == 'user']
        assistant_messages = [m for m in messages if m['role'] == 'assistant']
        
        summary = f"Conversation Summary for {incident_id}:\n"
        summary += f"- Total messages: {len(messages)}\n"
        summary += f"- User queries: {len(user_messages)}\n"
        summary += f"- Assistant responses: {len(assistant_messages)}\n"
        summary += f"- Started: {messages[0]['timestamp']}\n"
        summary += f"- Last activity: {messages[-1]['timestamp']}\n"
        
        return summary
    
    def load_session(self, incident_id: str) -> bool:
        """Load session from disk"""
        session_file = os.path.join(self.storage_path, f"{incident_id}_session.json")
        context_file = os.path.join(self.storage_path, f"{incident_id}_context.json")
        
        loaded = False
        
        if os.path.exists(session_file):
            with open(session_file, 'r') as f:
                self.sessions[incident_id] = json.load(f)
            loaded = True
        
        if os.path.exists(context_file):
            with open(context_file, 'r') as f:
                self.context[incident_id] = json.load(f)
            loaded = True
        
        return loaded
    
    def _save_session(self, incident_id: str):
        """Save session to disk"""
        session_file = os.path.join(self.storage_path, f"{incident_id}_session.json")
        with open(session_file, 'w') as f:
            json.dump(self.sessions[incident_id], f, indent=2)
    
    def _save_context(self, incident_id: str):
        """Save context to disk"""
        context_file = os.path.join(self.storage_path, f"{incident_id}_context.json")
        with open(context_file, 'w') as f:
            json.dump(self.context[incident_id], f, indent=2)
    
    def get_all_sessions(self) -> List[str]:
        """Get list of all incident IDs with active sessions"""
        return list(self.sessions.keys())
    
    def export_session(self, incident_id: str, format: str = 'json') -> str:
        """Export conversation history"""
        messages = self.get_history(incident_id)
        context = self.get_context(incident_id)
        
        export_data = {
            "incident_id": incident_id,
            "messages": messages,
            "context": context,
            "exported_at": datetime.now().isoformat()
        }
        
        if format == 'json':
            return json.dumps(export_data, indent=2)
        elif format == 'text':
            text = f"Conversation Export - {incident_id}\n"
            text += "=" * 50 + "\n\n"
            for msg in messages:
                text += f"[{msg['timestamp']}] {msg['role'].upper()}:\n"
                text += f"{msg['content']}\n\n"
            return text
        
        return json.dumps(export_data)


class CommandProcessor:
    """Process slash commands in chat"""
    
    COMMANDS = {
        '/analyze': 'Analyze the current incident',
        '/suggest': 'Suggest next steps',
        '/kb': 'Find related KB articles',
        '/trend': 'Show trend analysis',
        '/close': 'Suggest auto-closure',
        '/rca': 'Generate RCA report',
        '/similar': 'Find similar incidents',
        '/help': 'Show available commands',
        '/clear': 'Clear conversation history',
        '/summary': 'Show conversation summary'
    }
    
    def __init__(self):
        pass
    
    def is_command(self, message: str) -> bool:
        """Check if message is a command"""
        return message.strip().startswith('/')
    
    def parse_command(self, message: str) -> tuple:
        """Parse command and arguments"""
        parts = message.strip().split(maxsplit=1)
        command = parts[0].lower()
        args = parts[1] if len(parts) > 1 else ""
        return command, args
    
    def get_help(self) -> str:
        """Get help text for all commands"""
        help_text = "📋 Available Commands:\n\n"
        for cmd, desc in self.COMMANDS.items():
            help_text += f"{cmd} - {desc}\n"
        return help_text
    
    def execute(self, command: str, args: str, context: Dict) -> Dict:
        """Execute a command and return result"""
        command = command.lower()
        
        if command not in self.COMMANDS:
            return {
                "success": False,
                "message": f"Unknown command: {command}. Type /help for available commands."
            }
        
        return {
            "success": True,
            "command": command,
            "args": args,
            "action": command.replace('/', '')
        }
