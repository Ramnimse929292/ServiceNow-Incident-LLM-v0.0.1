"""
Enhanced ServiceNow AI Assistant API with Multi-Provider Support
This version automatically works with both Ollama (local) and API-based providers (OpenAI, Anthropic, etc.)
"""

from flask import Flask, request, jsonify
from flask_cors import CORS
from typing import Optional, List
import sys
import os
import logging
from pathlib import Path
from datetime import datetime

# Add parent directory and src directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

# Local imports
import servicenow
from document_processor import DocumentProcessor
from analytics_engine import IncidentAnalytics
from conversation_memory import ConversationMemory, CommandProcessor
from middleware import SimpleCache, IncidentContextBuilder, DataTransformer, AuditLogger, FeedbackManager
import config

# Import enhanced AI service
try:
    from ai_service_enhanced import ai_service, chat_with_ai, get_ai_provider_info, switch_ai_provider
    AI_SERVICE_AVAILABLE = True
    logger = logging.getLogger(__name__)
    logger.info(f"Enhanced AI service loaded. Current provider: {config.AI_PROVIDER}")
except ImportError as e:
    logger = logging.getLogger(__name__)
    logger.warning(f"Enhanced AI service not available: {e}")
    AI_SERVICE_AVAILABLE = False
    # Fallback to original Ollama import
    import ollama

# Configure logging based on config
logging.basicConfig(
    level=getattr(logging, config.LOG_LEVEL),
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(config.LOG_FILE),
        logging.StreamHandler()
    ]
)

app = Flask(__name__)

# Configure Flask from config
app.config['DEBUG'] = config.DEBUG
app.config['SECRET_KEY'] = config.FLASK_SECRET_KEY
app.config['MAX_CONTENT_LENGTH'] = config.MAX_FILE_SIZE

# Configure CORS from config
CORS(app, 
     origins=config.CORS_ORIGINS,
     methods=config.CORS_METHODS,
     allow_headers=config.CORS_HEADERS)

# ---- Enhanced AI Chat Function ----
def get_ai_response(message: str, conversation_id: str = "default", 
                   system_prompt: Optional[str] = None, **kwargs) -> str:
    """Get AI response using enhanced service or fallback to Ollama"""
    try:
        if AI_SERVICE_AVAILABLE:
            # Use enhanced AI service
            return chat_with_ai(message, conversation_id, system_prompt)
        else:
            # Fallback to original Ollama approach
            context = system_prompt or "You are a helpful ServiceNow assistant."
            full_prompt = f"{context}\n\nUser: {message}\nAssistant:"
            
            response = ollama.generate(
                model=config.OLLAMA_MODEL,
                prompt=full_prompt,
                options={"temperature": config.OLLAMA_TEMPERATURE}
            )
            return response.get('response', 'No response generated')
    except Exception as e:
        logger.error(f"AI response error: {e}")
        return f"I apologize, but I'm experiencing technical difficulties. Error: {str(e)}"

# ---- Backward Compatible LLM Wrapper ----
try:
    from langchain.llms.base import LLM
    from langchain.chains import RetrievalQA
    
    class EnhancedLLM(LLM):
        """LLM wrapper that uses enhanced AI service or falls back to Ollama"""
        model: str = config.OLLAMA_MODEL if hasattr(config, 'OLLAMA_MODEL') else config.AI_PROVIDER
        
        def _call(self, prompt: str, stop: Optional[List[str]] = None) -> str:
            return get_ai_response(prompt)

        @property
        def _identifying_params(self):
            if AI_SERVICE_AVAILABLE:
                return {"provider": config.AI_PROVIDER}
            else:
                return {"model": self.model}

        @property
        def _llm_type(self):
            return config.AI_PROVIDER if AI_SERVICE_AVAILABLE else "ollama"

    LANGCHAIN_AVAILABLE = True
except ImportError:
    logger.warning("LangChain not available, some features may be limited")
    LANGCHAIN_AVAILABLE = False

# Initialize all components with config
logger.info("Initializing ServiceNow AI Assistant components...")

doc_processor = DocumentProcessor(
    persist_directory=config.CHROMA_PERSIST_DIR,
    collection_name=config.CHROMA_COLLECTION_NAME,
    chunk_size=config.CHUNK_SIZE,
    chunk_overlap=config.CHUNK_OVERLAP
)

analytics_engine = IncidentAnalytics()
conversation_memory = ConversationMemory()
command_processor = CommandProcessor()

logger.info("All components initialized successfully")
cache = SimpleCache(max_size=200, default_ttl=config.CACHE_TIMEOUT)

context_builder = IncidentContextBuilder()
data_transformer = DataTransformer()
audit_logger = AuditLogger()
feedback_manager = FeedbackManager()

# Load QA Chain
def get_qa_chain():
    """Get QA chain with enhanced AI support"""
    if not LANGCHAIN_AVAILABLE:
        return None
        
    retriever = doc_processor.get_retriever(k=config.RETRIEVAL_K)
    return RetrievalQA.from_chain_type(
        llm=EnhancedLLM(),
        chain_type="stuff",
        retriever=retriever
    )

# Initialize QA chain after documents are uploaded
qa = None
try:
    if os.path.exists("chroma_db"):
        qa = get_qa_chain()
except Exception as e:
    logger.warning(f"QA chain initialization failed: {e}")
    qa = None

# Helper function
def safe_get_field(record, field_name, default=''):
    """Safely extract field value from ServiceNow record"""
    value = record.get(field_name, default)
    if isinstance(value, dict):
        return value.get('display_value', value.get('value', default))
    elif value is None:
        return default
    return str(value)

# ---- Enhanced API Routes ----

@app.route('/api/health', methods=['GET'])
def health_check():
    """Enhanced health check endpoint"""
    health_info = {
        "status": "healthy",
        "ai_service": "enhanced" if AI_SERVICE_AVAILABLE else "basic"
    }
    
    if AI_SERVICE_AVAILABLE:
        try:
            provider_info = get_ai_provider_info()
            health_info.update(provider_info)
        except Exception as e:
            health_info["ai_error"] = str(e)
    else:
        health_info["model"] = config.OLLAMA_MODEL
    
    return jsonify(health_info)

@app.route('/api/ai/provider-info', methods=['GET'])
def get_provider_info():
    """Get current AI provider information"""
    if AI_SERVICE_AVAILABLE:
        try:
            return jsonify(get_ai_provider_info())
        except Exception as e:
            return jsonify({"error": str(e)}), 500
    else:
        return jsonify({
            "current_provider": "ollama",
            "model": config.OLLAMA_MODEL,
            "enhanced_service": False
        })

@app.route('/api/ai/switch-provider', methods=['POST'])
def switch_provider_endpoint():
    """Switch AI provider (only works with enhanced service)"""
    if not AI_SERVICE_AVAILABLE:
        return jsonify({"error": "Enhanced AI service not available"}), 400
    
    try:
        data = request.get_json()
        provider_name = data.get('provider')
        
        if not provider_name:
            return jsonify({"error": "Provider name is required"}), 400
        
        switch_ai_provider(provider_name)
        provider_info = get_ai_provider_info()
        
        return jsonify({
            "success": True,
            "message": f"Switched to {provider_name}",
            "provider_info": provider_info
        })
        
    except Exception as e:
        return jsonify({"error": str(e)}), 500

# ---- Original API Routes (Enhanced) ----

@app.route('/api/incidents', methods=['GET'])
def get_incidents():
    """Get incidents from ServiceNow"""
    limit = request.args.get('limit', config.DEFAULT_INCIDENT_LIMIT, type=int)
    
    # Apply rate limiting if enabled
    if config.RATE_LIMIT_ENABLED:
        # Simple rate limiting could be implemented here
        pass
    
    logger.info(f"Fetching {limit} incidents from ServiceNow")
    incidents = servicenow.get_incidents(limit=limit)
    
    # Process incidents to ensure all fields are serializable
    processed_incidents = []
    for inc in incidents:
        processed_inc = {
            'sys_id': inc.get('sys_id', ''),
            'number': inc.get('number', 'N/A'),
            'short_description': inc.get('short_description', 'No description'),
            'description': inc.get('description', ''),
            'priority': safe_get_field(inc, 'priority', 'N/A'),
            'state': safe_get_field(inc, 'state', 'Unknown'),
            'sys_created_on': inc.get('sys_created_on', 'N/A'),
            'assigned_to': safe_get_field(inc, 'assigned_to', 'Unassigned'),
            'assignment_group': safe_get_field(inc, 'assignment_group', 'Unassigned'),
            'category': inc.get('category', 'Uncategorized')
        }
        processed_incidents.append(processed_inc)
    
    return jsonify({"incidents": processed_incidents, "count": len(processed_incidents)})

@app.route('/api/chat', methods=['POST'])
def chat():
    """Enhanced chat with AI about an incident"""
    data = request.json
    message = data.get('message', '')
    incident_data = data.get('incident', {})
    conversation_id = data.get('conversation_id', 'default')
    provider = data.get('provider')  # Optional: specify provider
    
    if not message:
        return jsonify({"error": "Message is required"}), 400
    
    # Switch provider if specified and enhanced service is available
    if provider and AI_SERVICE_AVAILABLE:
        try:
            switch_ai_provider(provider)
        except Exception as e:
            logger.warning(f"Failed to switch provider to {provider}: {e}")
    
    # Check for casual greetings and friendly questions
    casual_greetings = ['hi', 'hello', 'hey', 'good morning', 'good afternoon', 'good evening']
    friendly_questions = ['how are you', 'what\'s up', 'how\'s it going', 'how do you do']
    user_lower = message.lower().strip()
    
    # Handle greetings (but exclude technical questions that happen to contain greeting words)
    is_greeting = any(greeting in user_lower for greeting in casual_greetings)
    is_technical = any(word in user_lower for word in ['issue', 'problem', 'error', 'incident', 'fix', 'resolve', 'troubleshoot', 'what is', 'how to'])
    
    if is_greeting and not is_technical:
        response = f"""
Hello! 👋 I'm doing great, thanks for asking! I'm your ServiceNow AI Assistant, and I'm here to help you.

I can see you're working on incident **{incident_data.get('number', 'N/A')}**:
📝 {incident_data.get('short_description', 'N/A')}
🔴 Priority: {incident_data.get('priority', 'N/A')}
📊 State: {incident_data.get('state', 'Unknown')}

I'm here to help you with:
• Finding similar incidents and their solutions
• Suggesting the best resolution steps
• Explaining technical procedures in simple terms
• Providing troubleshooting guidance
• Answering any questions about this incident

Feel free to ask me anything! What would you like to know?
"""
        return jsonify({
            "response": response,
            "provider_info": get_ai_provider_info() if AI_SERVICE_AVAILABLE else {"provider": "ollama"}
        })
    
    # Handle friendly questions
    if any(q in user_lower for q in friendly_questions):
        response = f"""
I'm doing wonderfully, thank you for asking! 😊 I'm always excited to help with ServiceNow incidents.

Right now, I'm focused on helping you with incident **{incident_data.get('number', 'N/A')}**. 

How can I assist you with this incident today? Would you like me to:
• Analyze the issue and suggest solutions?
• Find similar incidents that were resolved?
• Explain the next steps to take?
• Answer any specific questions you have?

Just let me know what you need!
"""
        return jsonify({
            "response": response,
            "provider_info": get_ai_provider_info() if AI_SERVICE_AVAILABLE else {"provider": "ollama"}
        })
    
    # Prepare context for technical questions
    system_prompt = """You are a friendly and helpful ServiceNow expert assistant. Your name is AI Assistant and you help users resolve incidents.

IMPORTANT: Be conversational, warm, and supportive. Use emojis occasionally. Break down complex information into simple steps."""
    
    context = f"""
Current Incident Details:
- Incident Number: {incident_data.get('number', 'N/A')}
- Short Description: {incident_data.get('short_description', 'N/A')}
- Description: {incident_data.get('description', 'No description')}
- Priority: {incident_data.get('priority', 'N/A')}
- State: {incident_data.get('state', 'Unknown')}
- Category: {incident_data.get('category', 'N/A')}
- Assignment Group: {incident_data.get('assignment_group', 'None')}
- Assigned To: {incident_data.get('assigned_to', 'Unassigned')}

User Question: {message}

Provide a helpful, friendly, and conversational answer. Start with a friendly acknowledgment, then provide the information in a clear, easy-to-understand way. Use bullet points for steps. If relevant SOPs or documentation exist, mention them. End with asking if they need more help.
"""
    
    try:
        # Get AI response using enhanced service
        response = get_ai_response(
            context, 
            conversation_id=conversation_id,
            system_prompt=system_prompt
        )
        
        return jsonify({
            "response": response,
            "conversation_id": conversation_id,
            "provider_info": get_ai_provider_info() if AI_SERVICE_AVAILABLE else {"provider": "ollama"}
        })
        
    except Exception as e:
        logger.error(f"Chat endpoint error: {str(e)}")
        fallback_response = f"""
I'm here to help with incident **{incident_data.get('number', 'N/A')}**: {incident_data.get('short_description', 'N/A')} 🛠️

While I'm experiencing some technical limitations, I can still assist you by:

• **Incident Analysis**: I can break down the current incident details
• **Similar Cases**: Help find related incidents and their solutions  
• **Next Steps**: Suggest troubleshooting approaches
• **Documentation**: Point you to relevant procedures

What specific aspect of this incident would you like help with? Please ask a direct question and I'll do my best to provide useful information!

*AI generation is temporarily limited, but I'm still functional for incident support!*
"""
        return jsonify({"response": fallback_response}), 200

@app.route('/api/ask-sop', methods=['POST'])
def ask_sop():
    """Enhanced SOP query with multi-provider support"""
    try:
        data = request.json
        question = data.get('question', '')
        
        if not question:
            return jsonify({"error": "No question provided"}), 400
        
        # Check if vector database exists and has documents
        if not os.path.exists(config.CHROMA_PERSIST_DIR):
            return jsonify({"answer": "No SOPs have been uploaded yet. Please upload some documents first."})
        
        # Try to search in vector database directly
        try:
            # Ensure we have a fresh retriever
            retriever = doc_processor.get_retriever(k=3)
            
            # Check if there are any documents in the database
            if doc_processor.vectordb is None:
                return jsonify({"answer": "Vector database not initialized. Please upload some documents first."})
            
            # Get document count
            try:
                doc_count = doc_processor.vectordb._collection.count()
                logger.info(f"Vector DB has {doc_count} documents")
                if doc_count == 0:
                    return jsonify({"answer": "No documents found in the database. Please upload some SOPs first."})
            except Exception as count_error:
                logger.warning(f"Could not get document count: {count_error}")
            
            docs = retriever.invoke(question)
            logger.info(f"Retrieved {len(docs)} documents for question: {question}")
            
            if not docs:
                return jsonify({"answer": "No relevant SOPs found for your question. Try rephrasing or ask about different topics."})
            
            # Combine document content
            context = "\n\n".join([doc.page_content for doc in docs])
            logger.info(f"Context length: {len(context)} characters")
            
            # Generate answer using enhanced AI service
            prompt = f"""Based on the following SOP documents, answer the question: "{question}"

SOP Content:
{context}

Please provide a helpful answer based on the SOP information above."""

            # Use enhanced AI service or fallback
            try:
                response = get_ai_response(
                    prompt,
                    conversation_id="sop_query",
                    system_prompt="You are a helpful assistant that answers questions based on Standard Operating Procedures (SOPs). Provide clear, accurate answers based only on the provided SOP content."
                )
                return jsonify({
                    "answer": response,
                    "provider_info": get_ai_provider_info() if AI_SERVICE_AVAILABLE else {"provider": "ollama"}
                })
            except Exception as ai_error:
                logger.error(f"AI service error: {ai_error}")
                # If AI fails, return the context directly
                return jsonify({
                    "answer": f"I found relevant information in the SOPs but couldn't generate a response due to AI service issues. Here's the relevant content:\n\n{context[:1000]}..."
                })
            
        except Exception as e:
            logger.error(f"Error searching SOPs: {str(e)}")
            import traceback
            traceback.print_exc()
            return jsonify({"answer": f"Error searching SOPs: {str(e)}"})
        
    except Exception as e:
        print(f"Error in ask_sop: {str(e)}")
        return jsonify({"answer": "Sorry, I encountered an error while searching SOPs. Please try again."}), 500

# ---- Copy all other original routes ----
# (I'll include the key ones, but you can copy the rest from the original api.py)

@app.route('/api/incidents/<incident_id>', methods=['GET'])
def get_incident_details(incident_id):
    """Get specific incident details"""
    incidents = servicenow.get_incidents(limit=200)
    incident = next((inc for inc in incidents if inc.get('number') == incident_id), None)
    
    if not incident:
        return jsonify({"error": "Incident not found"}), 404
    
    processed_inc = {
        'sys_id': incident.get('sys_id', ''),
        'number': incident.get('number', 'N/A'),
        'short_description': incident.get('short_description', 'No description'),
        'description': incident.get('description', ''),
        'priority': safe_get_field(incident, 'priority', 'N/A'),
        'state': safe_get_field(incident, 'state', 'Unknown'),
        'sys_created_on': incident.get('sys_created_on', 'N/A'),
        'assigned_to': safe_get_field(incident, 'assigned_to', 'Unassigned'),
        'assignment_group': safe_get_field(incident, 'assignment_group', 'Unassigned'),
        'category': incident.get('category', 'Uncategorized')
    }
    
    return jsonify({"incident": processed_inc})

@app.route('/api/upload-sop', methods=['POST'])
def upload_sop():
    """Upload and process SOP document"""
    if not config.FEATURES.get("sop_upload", True):
        return jsonify({"error": "SOP upload feature is disabled"}), 403
        
    if 'file' not in request.files:
        return jsonify({"error": "No file provided"}), 400
    
    file = request.files['file']
    category = request.form.get('category', 'General')
    tags = request.form.get('tags', '')
    
    if file.filename == '':
        return jsonify({"error": "No file selected"}), 400
    
    # Validate file extension
    file_ext = file.filename.rsplit('.', 1)[1].lower() if '.' in file.filename else ''
    if file_ext not in config.ALLOWED_EXTENSIONS:
        return jsonify({"error": f"File type not allowed. Supported: {', '.join(config.ALLOWED_EXTENSIONS)}"}), 400
    
    logger.info(f"Uploading SOP file: {file.filename} ({file_ext})")
    
    # Ensure sops directory exists
    os.makedirs(config.SOP_UPLOAD_DIR, exist_ok=True)
    
    # Save file
    file_path = os.path.join(config.SOP_UPLOAD_DIR, file.filename)
    file.save(file_path)
    
    # Prepare metadata
    metadata = {
        "category": category,
        "tags": tags,
        "filename": file.filename
    }
    
    # Process document
    result = doc_processor.process_and_store(file_path, metadata)
    
    if result['success']:
        # Reload QA chain
        global qa
        qa = get_qa_chain()
        
        return jsonify({
            "success": True,
            "file_name": result['file_name'],
            "chunks_created": result['chunks_created']
        })
    else:
        return jsonify({
            "success": False,
            "error": result.get('error', 'Unknown error')
        }), 500

# Add all other routes from original api.py here...
# (For brevity, I'm not copying all routes, but you should copy them from the original file)

if __name__ == '__main__':
    # Show startup information
    if AI_SERVICE_AVAILABLE:
        try:
            provider_info = get_ai_provider_info()
            print(f"🚀 ServiceNow AI Assistant starting with {provider_info['current_provider']} provider")
            print(f"📊 Available providers: {provider_info.get('available_providers', [])}")
        except Exception as e:
            print(f"⚠️  AI service error: {e}")
    else:
        print(f"🚀 ServiceNow AI Assistant starting with basic Ollama support")
    
    app.run(
        debug=config.DEBUG, 
        host=config.FLASK_HOST, 
        port=config.FLASK_PORT
    )
