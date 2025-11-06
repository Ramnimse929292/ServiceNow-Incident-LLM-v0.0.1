"""
Example API endpoints showing how to use the enhanced AI service
with multiple providers (Ollama, OpenAI, Anthropic, etc.)
"""

from flask import Flask, request, jsonify
import sys
import os

# Add src directory to path
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'src'))
from ai_service_enhanced import ai_service, chat_with_ai, get_ai_provider_info, switch_ai_provider

app = Flask(__name__)

@app.route('/api/ai/chat', methods=['POST'])
def ai_chat():
    """Enhanced AI chat endpoint with provider support"""
    try:
        data = request.get_json()
        message = data.get('message', '')
        conversation_id = data.get('conversation_id', 'default')
        system_prompt = data.get('system_prompt')
        provider = data.get('provider')  # Optional: specify provider
        
        if not message:
            return jsonify({'error': 'Message is required'}), 400
        
        # Switch provider if specified
        if provider:
            try:
                switch_ai_provider(provider)
            except Exception as e:
                return jsonify({'error': f'Failed to switch provider: {str(e)}'}), 400
        
        # Get AI response
        response = chat_with_ai(message, conversation_id, system_prompt)
        
        # Get current provider info
        provider_info = get_ai_provider_info()
        
        return jsonify({
            'response': response,
            'conversation_id': conversation_id,
            'provider_info': provider_info
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/ai/providers', methods=['GET'])
def get_providers():
    """Get available AI providers"""
    try:
        provider_info = get_ai_provider_info()
        return jsonify(provider_info)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/ai/provider', methods=['POST'])
def switch_provider():
    """Switch AI provider"""
    try:
        data = request.get_json()
        provider_name = data.get('provider')
        
        if not provider_name:
            return jsonify({'error': 'Provider name is required'}), 400
        
        switch_ai_provider(provider_name)
        provider_info = get_ai_provider_info()
        
        return jsonify({
            'message': f'Switched to {provider_name}',
            'provider_info': provider_info
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/ai/conversation/<conversation_id>', methods=['DELETE'])
def clear_conversation(conversation_id):
    """Clear conversation history"""
    try:
        ai_service.clear_conversation(conversation_id)
        return jsonify({'message': f'Conversation {conversation_id} cleared'})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/ai/servicenow-query', methods=['POST'])
def servicenow_ai_query():
    """ServiceNow-specific AI query with context"""
    try:
        data = request.get_json()
        query = data.get('query', '')
        incident_data = data.get('incident_data', {})
        
        if not query:
            return jsonify({'error': 'Query is required'}), 400
        
        # Create ServiceNow-specific system prompt
        system_prompt = """You are a ServiceNow AI assistant. You help with incident management, 
        troubleshooting, and ServiceNow best practices. Provide clear, actionable responses 
        based on ServiceNow knowledge and the incident context provided."""
        
        # Add incident context to the query if provided
        if incident_data:
            context = f"""
            Current Incident Context:
            - Number: {incident_data.get('number', 'N/A')}
            - State: {incident_data.get('state', 'N/A')}
            - Priority: {incident_data.get('priority', 'N/A')}
            - Assignment Group: {incident_data.get('assignment_group', 'N/A')}
            - Short Description: {incident_data.get('short_description', 'N/A')}
            
            User Query: {query}
            """
        else:
            context = query
        
        response = chat_with_ai(
            context, 
            conversation_id='servicenow_query',
            system_prompt=system_prompt
        )
        
        return jsonify({
            'response': response,
            'query': query,
            'incident_context': incident_data,
            'provider_info': get_ai_provider_info()
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True, host='127.0.0.1', port=5001)
