from flask import Flask, request, jsonify
from flask_cors import CORS
from typing import Optional, List
import ollama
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
from langchain.llms.base import LLM

# Configure logging based on config
logging.basicConfig(
    level=getattr(logging, config.LOG_LEVEL),
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(config.LOG_FILE),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)
from langchain.chains import RetrievalQA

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

# ---- Ollama Wrapper for LLM ----
class OllamaLLM(LLM):
    model: str = config.OLLAMA_MODEL
    
    def _call(self, prompt: str, stop: Optional[List[str]] = None) -> str:
        response = ollama.chat(model=self.model, messages=[{"role": "user", "content": prompt}])
        return response['message']['content']

    @property
    def _identifying_params(self):
        return {"model": self.model}

    @property
    def _llm_type(self):
        return "ollama"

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
    retriever = doc_processor.get_retriever(k=config.RETRIEVAL_K)
    return RetrievalQA.from_chain_type(
        llm=OllamaLLM(model=config.OLLAMA_MODEL),
        chain_type="stuff",
        retriever=retriever
    )

# Initialize QA chain after documents are uploaded
qa = None
try:
    if os.path.exists("chroma_db"):
        qa = get_qa_chain()
except:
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

# ---- API Routes ----

@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({"status": "healthy", "model": config.OLLAMA_MODEL})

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

@app.route('/api/incidents/<incident_id>/related', methods=['GET'])
def get_related_incidents(incident_id):
    """Get related incidents"""
    try:
        incidents = servicenow.get_incidents(limit=200)
        incident = next((inc for inc in incidents if inc.get('number') == incident_id), None)
        
        if not incident:
            return jsonify({"related_incidents": [], "count": 0, "message": "Incident not found"})
        
        related = servicenow.search_related_incidents(
            incident.get('short_description', ''),
            category=incident.get('category'),
            limit=5
        )
        
        # Filter out the current incident and process
        processed_related = []
        for inc in related:
            if inc and isinstance(inc, dict) and inc.get('number') != incident_id:
                processed_inc = {
                    'number': inc.get('number', 'N/A'),
                    'short_description': inc.get('short_description', 'No description'),
                    'state': safe_get_field(inc, 'state', 'Unknown'),
                    'priority': safe_get_field(inc, 'priority', 'N/A'),
                    'resolution_notes': inc.get('resolution_notes', '')
                }
                processed_related.append(processed_inc)
        
        return jsonify({"related_incidents": processed_related, "count": len(processed_related)})
    except Exception as e:
        print(f"Error fetching related incidents: {str(e)}")
        return jsonify({"related_incidents": [], "count": 0, "error": str(e)})

@app.route('/api/incidents/<incident_id>/kb-articles', methods=['GET'])
def get_kb_articles(incident_id):
    """Get KB articles for incident"""
    try:
        print(f"Fetching KB articles for incident: {incident_id}")
        incidents = servicenow.get_incidents(limit=200)
        incident = next((inc for inc in incidents if inc.get('number') == incident_id), None)
        
        if not incident:
            print(f"Incident {incident_id} not found")
            return jsonify({"kb_articles": [], "count": 0})
        
        print(f"Searching KB articles for: {incident.get('short_description', '')}")
        kb_articles = servicenow.search_kb_articles(
            incident.get('short_description', ''),
            limit=5
        )
        
        print(f"Found {len(kb_articles)} raw KB articles")
        processed_kb = []
        for kb in kb_articles:
            if kb and isinstance(kb, dict):
                # Handle ServiceNow display_value format
                def get_value(field):
                    if isinstance(field, dict) and 'display_value' in field:
                        return field['display_value']
                    return str(field) if field else 'N/A'
                
                processed_article = {
                    'number': get_value(kb.get('number')),
                    'short_description': get_value(kb.get('short_description')),
                    'kb_category': get_value(kb.get('kb_category')),
                    'sys_id': get_value(kb.get('sys_id')),
                    'link': f"https://dev268596.service-now.com/nav_to.do?uri=kb_knowledge.do?sys_id={get_value(kb.get('sys_id'))}"
                }
                processed_kb.append(processed_article)
        
        print(f"Processed {len(processed_kb)} KB articles")
        return jsonify({"kb_articles": processed_kb, "count": len(processed_kb)})
    except Exception as e:
        print(f"Error fetching KB articles: {str(e)}")
        import traceback
        traceback.print_exc()
        return jsonify({"kb_articles": [], "count": 0})

@app.route('/api/incidents/<incident_id>/problem-tasks', methods=['GET'])
def get_problem_tasks(incident_id):
    """Get problem tasks related to incident"""
    try:
        incidents = servicenow.get_incidents(limit=200)
        incident = next((inc for inc in incidents if inc.get('number') == incident_id), None)
        
        if not incident:
            return jsonify({"problem_tasks": [], "count": 0, "message": "Incident not found"})
        
        problem_tasks = servicenow.search_problem_tasks(
            incident.get('short_description', ''),
            limit=5
        )
        
        processed_tasks = []
        for task in problem_tasks:
            if task and isinstance(task, dict):
                processed_task = {
                    'number': task.get('number', 'N/A'),
                    'short_description': task.get('short_description', 'No title'),
                    'description': task.get('description', ''),
                    'state': safe_get_field(task, 'state', 'Unknown'),
                    'priority': safe_get_field(task, 'priority', 'N/A'),
                    'assigned_to': safe_get_field(task, 'assigned_to', 'Unassigned'),
                    'sys_id': task.get('sys_id', ''),
                    'link': f"{config.SERVICENOW_INSTANCE}/nav_to.do?uri=problem.do?sys_id={task.get('sys_id', '')}"
                }
                processed_tasks.append(processed_task)
        
        return jsonify({"problem_tasks": processed_tasks, "count": len(processed_tasks)})
    except Exception as e:
        print(f"Error fetching problem tasks: {str(e)}")
        return jsonify({"problem_tasks": [], "count": 0, "error": str(e)})

@app.route('/api/incidents/<incident_id>/resolve', methods=['POST'])
def resolve_incident_endpoint(incident_id):
    """Resolve an incident"""
    try:
        data = request.json
        notes = data.get('notes', '')
        
        # Get incident sys_id
        incidents = servicenow.get_incidents(limit=200)
        incident = next((inc for inc in incidents if inc.get('number') == incident_id), None)
        
        if not incident:
            return jsonify({"success": False, "error": "Incident not found"}), 404
        
        sys_id = incident.get('sys_id')
        result = servicenow.resolve_incident(sys_id, notes)
        
        # Handle simulated action (no permissions)
        if result.get('simulated'):
            return jsonify({
                "success": True, 
                "simulated": True,
                "message": f"✅ Incident {incident_id} would be resolved (simulated - no write permission)",
                "details": result.get('details'),
                "note": "Your ServiceNow user has read-only access. Contact your admin to grant write permissions."
            })
        
        if 'error' in result and not result.get('simulated'):
            return jsonify({"success": False, "error": result['error']}), 500
        
        return jsonify({"success": True, "message": f"Incident {incident_id} resolved successfully"})
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500

@app.route('/api/incidents/<incident_id>/assign', methods=['POST'])
def assign_incident_endpoint(incident_id):
    """Assign incident to a team"""
    try:
        data = request.json
        assignment_group = data.get('assignment_group', '')
        
        # Get incident sys_id
        incidents = servicenow.get_incidents(limit=200)
        incident = next((inc for inc in incidents if inc.get('number') == incident_id), None)
        
        if not incident:
            return jsonify({"success": False, "error": "Incident not found"}), 404
        
        sys_id = incident.get('sys_id')
        result = servicenow.assign_incident(sys_id, assignment_group)
        
        # Handle simulated action (no permissions)
        if result.get('simulated'):
            return jsonify({
                "success": True, 
                "simulated": True,
                "message": f"✅ Incident {incident_id} would be assigned to {assignment_group} (simulated - no write permission)",
                "details": result.get('details'),
                "note": "Your ServiceNow user has read-only access. Contact your admin to grant write permissions."
            })
        
        if 'error' in result and not result.get('simulated'):
            return jsonify({"success": False, "error": result['error']}), 500
        
        return jsonify({"success": True, "message": f"Incident {incident_id} assigned to {assignment_group}"})
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500

@app.route('/api/incidents/<incident_id>/priority', methods=['POST'])
def change_priority_endpoint(incident_id):
    """Change incident priority"""
    try:
        data = request.json
        priority = data.get('priority', '')
        
        # Get incident sys_id
        incidents = servicenow.get_incidents(limit=200)
        incident = next((inc for inc in incidents if inc.get('number') == incident_id), None)
        
        if not incident:
            return jsonify({"success": False, "error": "Incident not found"}), 404
        
        sys_id = incident.get('sys_id')
        result = servicenow.change_priority(sys_id, priority)
        
        # Handle simulated action (no permissions)
        if result.get('simulated'):
            return jsonify({
                "success": True, 
                "simulated": True,
                "message": f"✅ Incident {incident_id} priority would be changed to P{priority} (simulated - no write permission)",
                "details": result.get('details'),
                "note": "Your ServiceNow user has read-only access. Contact your admin to grant write permissions."
            })
        
        if 'error' in result and not result.get('simulated'):
            return jsonify({"success": False, "error": result['error']}), 500
        
        # Check if the change was actually successful
        if result.get('success') and result.get('result'):
            return jsonify({
                "success": True, 
                "message": f"✅ Incident {incident_id} priority changed to P{priority} in ServiceNow",
                "real_update": True
            })
        
        return jsonify({"success": True, "message": f"Incident {incident_id} priority changed to P{priority}"})
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500

@app.route('/api/incidents/<incident_id>/notes', methods=['POST'])
def add_notes_endpoint(incident_id):
    """Add work notes to incident"""
    try:
        data = request.json
        notes = data.get('notes', '')
        
        # Get incident sys_id
        incidents = servicenow.get_incidents(limit=200)
        incident = next((inc for inc in incidents if inc.get('number') == incident_id), None)
        
        if not incident:
            return jsonify({"success": False, "error": "Incident not found"}), 404
        
        sys_id = incident.get('sys_id')
        result = servicenow.add_work_notes(sys_id, notes)
        
        # Handle simulated action (no permissions)
        if result.get('simulated'):
            return jsonify({
                "success": True, 
                "simulated": True,
                "message": f"✅ Notes would be added to incident {incident_id} (simulated - no write permission)",
                "details": result.get('details'),
                "note": "Your ServiceNow user has read-only access. Contact your admin to grant write permissions."
            })
        
        if 'error' in result and not result.get('simulated'):
            return jsonify({"success": False, "error": result['error']}), 500
        
        return jsonify({"success": True, "message": f"Notes added to incident {incident_id}"})
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500

@app.route('/api/assignment-groups', methods=['GET'])
def get_assignment_groups():
    """Get assignment groups from ServiceNow"""
    try:
        groups = servicenow.get_assignment_groups()
        # Return full objects for the frontend
        return jsonify({"assignment_groups": groups, "count": len(groups)})
    except Exception as e:
        print(f"Error fetching assignment groups: {str(e)}")
        # Return default groups with full objects on error
        default_groups = [
            {'name': 'Network Team', 'sys_id': 'network', 'description': 'Network Support'},
            {'name': 'Application Team', 'sys_id': 'app', 'description': 'Application Support'}, 
            {'name': 'Database Team', 'sys_id': 'db', 'description': 'Database Support'},
            {'name': 'Security Team', 'sys_id': 'security', 'description': 'Security Support'},
            {'name': 'Infrastructure Team', 'sys_id': 'infra', 'description': 'Infrastructure Support'}
        ]
        return jsonify({"assignment_groups": default_groups, "count": len(default_groups)})

@app.route('/api/chat', methods=['POST'])
def chat():
    """Chat with AI about an incident"""
    data = request.json
    message = data.get('message', '')
    incident_data = data.get('incident', {})
    llm_model = data.get('model', config.OLLAMA_MODEL)  # Get model from request or use default
    
    if not message:
        return jsonify({"error": "Message is required"}), 400
    
    # Check for casual greetings and friendly questions (but not technical questions)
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
        return jsonify({"response": response})
    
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
        return jsonify({"response": response})
    
    # Prepare context for technical questions
    context = f"""
You are a friendly and helpful ServiceNow expert assistant. Your name is AI Assistant and you help users resolve incidents.

IMPORTANT: Be conversational, warm, and supportive. Use emojis occasionally. Break down complex information into simple steps.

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
        # Use the specified model for this request with fallback
        try:
            response = ollama.chat(
                model=llm_model,
                messages=[
                    {"role": "system", "content": "You are a friendly, helpful ServiceNow assistant. Be conversational and warm."},
                    {"role": "user", "content": context}
                ]
            )
            return jsonify({"response": response['message']['content']})
        except Exception as ollama_error:
            logger.error(f"Ollama chat error: {ollama_error}")
            
            # Provide intelligent fallback based on the question
            if "what" in message.lower() and "issue" in message.lower():
                fallback_response = f"""
I can help you understand this incident! 🔍

**Incident Details:**
📋 **Number**: {incident_data.get('number', 'N/A')}
📝 **Issue**: {incident_data.get('short_description', 'No description available')}
🔴 **Priority**: {incident_data.get('priority', 'N/A')} 
📊 **Current State**: {incident_data.get('state', 'Unknown')}
📂 **Category**: {incident_data.get('category', 'N/A')}
👥 **Assigned to**: {incident_data.get('assignment_group', 'Unassigned')}

**Description**: {incident_data.get('description', 'No detailed description available')}

Would you like me to help you with:
• Finding similar resolved incidents?
• Suggesting troubleshooting steps?
• Explaining the technical details?

*Note: AI response generation is temporarily limited due to system resources, but I can still help you with specific questions!*
"""
            else:
                fallback_response = f"""
I'm here to help with incident **{incident_data.get('number', 'N/A')}**: {incident_data.get('short_description', 'N/A')} 🛠️

While I'm experiencing some technical limitations with detailed AI responses, I can still assist you by:

• **Incident Analysis**: I can break down the current incident details
• **Similar Cases**: Help find related incidents and their solutions  
• **Next Steps**: Suggest troubleshooting approaches
• **Documentation**: Point you to relevant procedures

What specific aspect of this incident would you like help with? Please ask a direct question and I'll do my best to provide useful information!

*AI generation is temporarily limited, but I'm still functional for incident support!*
"""
            
            return jsonify({"response": fallback_response})
            
    except Exception as e:
        logger.error(f"Chat endpoint error: {str(e)}")
        return jsonify({"response": "I apologize, but I encountered an error. Please try asking your question again, or let me know if you need help with something specific about this incident."}), 200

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
    
    # Check file size (Flask handles this automatically with MAX_CONTENT_LENGTH)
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

@app.route('/api/ask-sop', methods=['POST'])
def ask_sop():
    """Ask question about SOPs only"""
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
            
            docs = retriever.invoke(question)  # Use invoke instead of deprecated method
            logger.info(f"Retrieved {len(docs)} documents for question: {question}")
            
            if not docs:
                return jsonify({"answer": "No relevant SOPs found for your question. Try rephrasing or ask about different topics."})
            
            # Combine document content
            context = "\n\n".join([doc.page_content for doc in docs])
            logger.info(f"Context length: {len(context)} characters")
            
            # Generate answer using Ollama
            prompt = f"""Based on the following SOP documents, answer the question: "{question}"

SOP Content:
{context}

Please provide a helpful answer based on the SOP information above."""

            # Try to generate answer using Ollama with error handling
            try:
                response = ollama.generate(
                    model=config.OLLAMA_MODEL,
                    prompt=prompt,
                    options={"temperature": 0.3}
                )
                return jsonify({"answer": response.get('response', 'No answer generated')})
            except Exception as ollama_error:
                logger.error(f"Ollama error: {ollama_error}")
                # If Ollama fails, return the context directly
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

@app.route('/api/ask-ai-combined', methods=['POST'])
def ask_ai_combined():
    """Ask AI about both incidents and SOPs"""
    try:
        data = request.json
        question = data.get('question', '')
        
        if not question:
            return jsonify({"error": "No question provided"}), 400
        
        # Search SOPs first
        sop_answer = ""
        if qa is not None:
            try:
                sop_result = qa.invoke({"query": question})
                sop_answer = sop_result.get('result', '')
            except:
                sop_answer = ""
        
        # Check if question is about a specific incident
        incident_match = None
        incident_context = ""
        
        # Look for incident number in the question (e.g., "INC0000055")
        import re
        incident_pattern = r'INC\d+'
        incident_numbers = re.findall(incident_pattern, question.upper())
        
        try:
            incidents = servicenow.get_incidents(limit=100)
            
            if incident_numbers:
                # User is asking about a specific incident
                incident_number = incident_numbers[0]
                incident_match = next((inc for inc in incidents if inc.get('number') == incident_number), None)
                
                if incident_match:
                    incident_context = f"""
**Incident {incident_match.get('number')}** - {incident_match.get('short_description', 'No description')}

📋 **Details:**
• Priority: {incident_match.get('priority', 'N/A')}
• State: {incident_match.get('state', 'N/A')}
• Category: {incident_match.get('category', 'N/A')}
• Assignment Group: {incident_match.get('assignment_group', 'Unassigned')}
• Created: {incident_match.get('sys_created_on', 'N/A')}

📝 **Description:** {incident_match.get('description', 'No detailed description available')}
"""
                else:
                    incident_context = f"❌ Incident {incident_number} was not found in the current incident list."
            else:
                # General question - provide summary of recent incidents
                recent_incidents = incidents[:5]  # Just top 5
                incident_summaries = []
                for inc in recent_incidents:
                    summary = f"• **{inc.get('number', 'N/A')}**: {inc.get('short_description', 'No description')} (Priority: {inc.get('priority', 'N/A')}, State: {inc.get('state', 'N/A')})"
                    incident_summaries.append(summary)
                incident_context = f"**Recent Incidents:**\n" + "\n".join(incident_summaries)
        except Exception as e:
            logger.error(f"Error fetching incidents: {e}")
            incident_context = "Unable to fetch incident information at this time."
        
        # Combine contexts intelligently
        combined_context = ""
        if sop_answer:
            combined_context += f"**From SOPs:**\n{sop_answer}\n\n"
        if incident_context:
            combined_context += incident_context
        
        if not combined_context:
            return jsonify({"response": "I don't have enough information to answer your question. Please upload some SOPs or check if there are incidents in ServiceNow."})
        
        # Try AI generation with fallback
        try:
            prompt = f"""Based on the following information, answer the user's question: "{question}"

{combined_context}

Please provide a helpful and accurate answer. If asking about a specific incident, focus on that incident's details. Be concise and helpful."""

            response = ollama.generate(
                model=config.OLLAMA_MODEL,
                prompt=prompt,
                options={"temperature": 0.3}
            )
            ai_response = response.get('response', 'No response generated')
        except Exception as e:
            print(f"Ollama error: {str(e)}")
            ai_response = f"Based on the available information:\n\n{combined_context}"
        
        return jsonify({"response": ai_response})
        
    except Exception as e:
        print(f"Error in ask_ai_combined: {str(e)}")
        return jsonify({"response": "Sorry, I encountered an error. Please try again."}), 500

@app.route('/api/sop-files', methods=['GET'])
def get_sop_files():
    """Get list of uploaded SOP files"""
    if not os.path.exists("sops"):
        return jsonify({"files": []})
    
    files = []
    for filename in os.listdir("sops"):
        file_path = os.path.join("sops", filename)
        file_size = os.path.getsize(file_path) / 1024  # KB
        files.append({
            "name": filename,
            "size": round(file_size, 2)
        })
    
    return jsonify({"files": files})

@app.route('/api/incidents/<incident_id>/analyze', methods=['GET'])
def analyze_incident(incident_id):
    """Advanced incident analysis with root cause suggestions"""
    incidents = servicenow.get_incidents(limit=200)
    incident = next((inc for inc in incidents if inc.get('number') == incident_id), None)
    
    if not incident:
        return jsonify({"error": "Incident not found"}), 404
    
    # Perform analysis
    analysis = analytics_engine.analyze_incident(incident)
    root_causes = analytics_engine.suggest_root_causes(incident, incidents)
    next_steps = analytics_engine.suggest_next_steps(incident, root_causes)
    similar = analytics_engine.find_similar_incidents(incident, incidents, limit=5)
    duplicates = analytics_engine.detect_duplicates(incident, incidents)
    auto_close = analytics_engine.suggest_auto_closure(incident, similar)
    
    return jsonify({
        "analysis": analysis,
        "root_causes": root_causes,
        "next_steps": next_steps,
        "similar_incidents": [
            {
                "number": s['incident'].get('number'),
                "description": s['incident'].get('short_description'),
                "similarity": round(s['similarity_score'] * 100, 1),
                "state": s['incident'].get('state')
            }
            for s in similar
        ],
        "duplicates": [
            {
                "number": d['incident'].get('number'),
                "description": d['incident'].get('short_description'),
                "similarity": round(d['similarity_score'] * 100, 1)
            }
            for d in duplicates
        ],
        "auto_closure_suggestion": auto_close
    })

@app.route('/api/incidents/<incident_id>/rca', methods=['GET'])
def generate_rca(incident_id):
    """Generate Root Cause Analysis report"""
    incidents = servicenow.get_incidents(limit=200)
    incident = next((inc for inc in incidents if inc.get('number') == incident_id), None)
    
    if not incident:
        return jsonify({"error": "Incident not found"}), 404
    
    root_causes = analytics_engine.suggest_root_causes(incident, incidents)
    rca_report = analytics_engine.generate_rca_report(incident, root_causes)
    
    return jsonify({
        "incident_number": incident_id,
        "report": rca_report,
        "generated_at": datetime.now().isoformat()
    })

@app.route('/api/analytics/trends', methods=['GET'])
def get_trends():
    """Get trend analysis for incidents"""
    days = request.args.get('days', 7, type=int)
    incidents = servicenow.get_incidents(limit=500)
    
    trend_report = analytics_engine.generate_trend_report(incidents, days=days)
    
    return jsonify(trend_report)

@app.route('/api/analytics/priority-distribution', methods=['GET'])
def get_priority_distribution():
    """Get incidents grouped by priority"""
    incidents = servicenow.get_incidents(limit=200)
    
    priority_groups = {}
    for inc in incidents:
        priority = safe_get_field(inc, 'priority', 'Unknown')
        if priority not in priority_groups:
            priority_groups[priority] = []
        priority_groups[priority].append({
            'number': inc.get('number'),
            'short_description': inc.get('short_description'),
            'state': safe_get_field(inc, 'state'),
            'assignment_group': safe_get_field(inc, 'assignment_group')
        })
    
    return jsonify({"priority_distribution": priority_groups})

@app.route('/api/chat/conversational', methods=['POST'])
def conversational_query():
    """Handle conversational queries about incidents"""
    data = request.json
    query = data.get('query', '').lower()
    llm_model = data.get('model', config.OLLAMA_MODEL)  # Get model from request or use default
    
    incidents = servicenow.get_incidents(limit=200)
    
    # Parse conversational queries
    response = ""
    
    if 'p1' in query or 'priority 1' in query or 'critical' in query:
        p1_incidents = [i for i in incidents if i.get('priority') in ['1', '1 - Critical']]
        response = f"Found {len(p1_incidents)} P1/Critical incidents:\n\n"
        for inc in p1_incidents[:10]:
            response += f"• {inc.get('number')} - {inc.get('short_description')}\n"
    
    elif 'this week' in query or 'last 7 days' in query:
        trend_report = analytics_engine.generate_trend_report(incidents, days=7)
        response = f"📊 Incident Summary (Last 7 days):\n\n"
        response += f"Total Incidents: {trend_report['total_incidents']}\n\n"
        response += "Top Categories:\n"
        for cat, count in trend_report['top_categories'].items():
            response += f"• {cat}: {count}\n"
    
    elif 'open' in query or 'active' in query:
        open_incidents = [i for i in incidents if i.get('state') not in ['Resolved', 'Closed', '6', '7']]
        response = f"Found {len(open_incidents)} open incidents:\n\n"
        for inc in open_incidents[:10]:
            response += f"• {inc.get('number')} - {inc.get('short_description')} (Priority: {inc.get('priority')})\n"
    
    elif 'high priority' in query:
        high_priority = [i for i in incidents if i.get('priority') in ['1', '2', '1 - Critical', '2 - High']]
        response = f"Found {len(high_priority)} high priority incidents:\n\n"
        for inc in high_priority[:10]:
            response += f"• {inc.get('number')} - {inc.get('short_description')}\n"
    
    elif 'summary' in query or 'overview' in query:
        trend_report = analytics_engine.generate_trend_report(incidents, days=7)
        response = f"📊 Incident Overview:\n\n"
        response += f"Total Incidents: {len(incidents)}\n"
        response += f"Open: {len([i for i in incidents if i.get('state') not in ['Resolved', 'Closed', '6', '7']])}\n"
        response += f"High Priority: {len([i for i in incidents if i.get('priority') in ['1', '2']])}\n\n"
        response += "Recent Trends:\n"
        for insight in trend_report.get('insights', []):
            response += f"• {insight}\n"
    
    else:
        # Use AI for complex queries
        context = f"User query: {query}\n\nAvailable incidents: {len(incidents)}\n\nProvide a helpful response."
        try:
            ai_response = ollama.chat(
                model=llm_model,
                messages=[{"role": "user", "content": context}]
            )
            response = ai_response['message']['content']
        except:
            response = "I can help you with queries like:\n• Show me all P1 incidents\n• What happened this week?\n• Show open incidents\n• Give me a summary"
    
    return jsonify({"query": query, "response": response})

@app.route('/api/chat/command', methods=['POST'])
def handle_command():
    """Handle slash commands"""
    data = request.json
    message = data.get('message', '')
    incident_id = data.get('incident_id', 'general')
    
    if not command_processor.is_command(message):
        return jsonify({"error": "Not a command"}), 400
    
    command, args = command_processor.parse_command(message)
    
    # Log command
    audit_logger.log_action("command", "user", incident_id, {"command": command, "args": args})
    
    if command == '/help':
        return jsonify({"response": command_processor.get_help()})
    
    elif command == '/analyze':
        incidents = servicenow.get_incidents(limit=200)
        incident = next((inc for inc in incidents if inc.get('number') == incident_id), None)
        if incident:
            analysis = analytics_engine.analyze_incident(incident)
            return jsonify({"response": analysis})
    
    elif command == '/suggest':
        incidents = servicenow.get_incidents(limit=200)
        incident = next((inc for inc in incidents if inc.get('number') == incident_id), None)
        if incident:
            root_causes = analytics_engine.suggest_root_causes(incident, incidents)
            next_steps = analytics_engine.suggest_next_steps(incident, root_causes)
            return jsonify({"root_causes": root_causes, "next_steps": next_steps})
    
    elif command == '/kb':
        kb_articles = servicenow.search_kb_articles(incident_id, limit=5)
        return jsonify({"kb_articles": kb_articles})
    
    elif command == '/trend':
        incidents = servicenow.get_incidents(limit=500)
        trend_report = analytics_engine.generate_trend_report(incidents, days=7)
        return jsonify({"trend_report": trend_report})
    
    elif command == '/close':
        incidents = servicenow.get_incidents(limit=200)
        incident = next((inc for inc in incidents if inc.get('number') == incident_id), None)
        if incident:
            similar = analytics_engine.find_similar_incidents(incident, incidents)
            auto_close = analytics_engine.suggest_auto_closure(incident, similar)
            return jsonify({"auto_closure": auto_close})
    
    elif command == '/rca':
        incidents = servicenow.get_incidents(limit=200)
        incident = next((inc for inc in incidents if inc.get('number') == incident_id), None)
        if incident:
            root_causes = analytics_engine.suggest_root_causes(incident, incidents)
            rca_report = analytics_engine.generate_rca_report(incident, root_causes)
            return jsonify({"rca_report": rca_report})
    
    elif command == '/similar':
        incidents = servicenow.get_incidents(limit=200)
        incident = next((inc for inc in incidents if inc.get('number') == incident_id), None)
        if incident:
            similar = analytics_engine.find_similar_incidents(incident, incidents, limit=10)
            return jsonify({"similar_incidents": similar})
    
    elif command == '/clear':
        conversation_memory.clear_session(incident_id)
        return jsonify({"response": "Conversation history cleared"})
    
    elif command == '/summary':
        summary = conversation_memory.get_summary(incident_id)
        return jsonify({"response": summary})
    
    return jsonify({"response": "Command executed", "command": command})

@app.route('/api/conversation/<incident_id>/history', methods=['GET'])
def get_conversation_history(incident_id):
    """Get conversation history for an incident"""
    limit = request.args.get('limit', 10, type=int)
    history = conversation_memory.get_history(incident_id, limit=limit)
    return jsonify({"history": history, "count": len(history)})

@app.route('/api/conversation/<incident_id>/context', methods=['GET', 'POST'])
def manage_context(incident_id):
    """Get or set conversation context"""
    if request.method == 'GET':
        context = conversation_memory.get_context(incident_id)
        return jsonify({"context": context})
    else:
        data = request.json
        for key, value in data.items():
            conversation_memory.set_context(incident_id, key, value)
        return jsonify({"success": True})

@app.route('/api/feedback', methods=['POST'])
def submit_feedback():
    """Submit user feedback"""
    data = request.json
    incident_id = data.get('incident_id')
    message_id = data.get('message_id')
    rating = data.get('rating')
    comment = data.get('comment', '')
    
    feedback_manager.add_feedback(incident_id, message_id, rating, comment)
    audit_logger.log_action("feedback", "user", incident_id, {"rating": rating})
    
    return jsonify({"success": True, "message": "Feedback submitted"})

@app.route('/api/feedback/stats', methods=['GET'])
def get_feedback_stats():
    """Get feedback statistics"""
    incident_id = request.args.get('incident_id')
    avg_rating = feedback_manager.get_average_rating(incident_id)
    feedback = feedback_manager.get_feedback(incident_id)
    
    return jsonify({
        "average_rating": avg_rating,
        "total_feedback": len(feedback) if isinstance(feedback, list) else sum(len(f) for f in feedback.values()),
        "feedback": feedback
    })

@app.route('/api/cache/stats', methods=['GET'])
def get_cache_stats():
    """Get cache statistics"""
    stats = cache.get_stats()
    return jsonify(stats)

@app.route('/api/cache/clear', methods=['POST'])
def clear_cache():
    """Clear cache"""
    cache.clear()
    return jsonify({"success": True, "message": "Cache cleared"})

@app.route('/api/audit/logs', methods=['GET'])
def get_audit_logs():
    """Get audit logs"""
    limit = request.args.get('limit', 100, type=int)
    logs = audit_logger.get_logs(limit=limit)
    return jsonify({"logs": logs, "count": len(logs)})

@app.route('/api/dashboard/usage', methods=['GET'])
def get_usage_dashboard():
    """Get usage dashboard data"""
    logs = audit_logger.get_logs(limit=1000)
    
    # Calculate statistics
    total_actions = len(logs)
    actions_by_type = {}
    incidents_analyzed = set()
    
    for log in logs:
        action = log.get('action', 'unknown')
        actions_by_type[action] = actions_by_type.get(action, 0) + 1
        if log.get('incident_id'):
            incidents_analyzed.add(log.get('incident_id'))
    
    avg_rating = feedback_manager.get_average_rating()
    
    return jsonify({
        "total_actions": total_actions,
        "actions_by_type": actions_by_type,
        "unique_incidents": len(incidents_analyzed),
        "average_rating": avg_rating,
        "cache_stats": cache.get_stats()
    })

if __name__ == '__main__':
    # Print configuration summary if enabled
    if hasattr(config, 'print_config_summary'):
        config.print_config_summary()
    
    logger.info(f"Starting ServiceNow AI Assistant server...")
    logger.info(f"Server: {config.FLASK_HOST}:{config.FLASK_PORT}")
    logger.info(f"Debug Mode: {config.DEBUG}")
    logger.info(f"AI Model: {config.OLLAMA_MODEL}")
    
    app.run(
        host=config.FLASK_HOST,
        port=config.FLASK_PORT,
        debug=config.DEBUG
    )
