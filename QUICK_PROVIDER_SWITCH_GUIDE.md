# Quick Provider Switch Guide

## 🔄 How to Switch Between Local Ollama and API Providers

Your ServiceNow AI Assistant now supports **both local Ollama and API-based providers** with **zero code changes** needed!

## 🎯 **Current Status: No Changes Needed**

✅ **Your existing setup works exactly as before**  
✅ **All your current files are untouched**  
✅ **Ollama continues to work normally**  

## 🚀 **To Use API Providers (OpenAI, Anthropic, etc.)**

### **Option 1: Quick Switch (Recommended)**

1. **Install API packages**:
   ```bash
   pip install openai anthropic google-generativeai
   ```

2. **Edit `config.py`** - Change just 2 lines:
   ```python
   # Change this line:
   AI_PROVIDER = "openai"  # was "ollama"
   
   # Add your API key:
   OPENAI_API_KEY = "sk-your-api-key-here"
   ```

3. **Restart your app** - That's it! 🎉

### **Option 2: Use Enhanced API (More Features)**

1. **Run migration script**:
   ```bash
   python migrate_to_enhanced_ai.py
   ```

2. **Follow the prompts** to upgrade your API file

3. **Configure and restart**

## 🔧 **Configuration Examples**

### **Use OpenAI (Recommended for API)**
```python
# config.py
AI_PROVIDER = "openai"
OPENAI_API_KEY = "sk-your-openai-key"
OPENAI_MODEL = "gpt-4o-mini"  # Cost-effective
```

### **Use Anthropic (Claude)**
```python
# config.py  
AI_PROVIDER = "anthropic"
ANTHROPIC_API_KEY = "sk-ant-your-key"
ANTHROPIC_MODEL = "claude-3-haiku-20240307"  # Fast & cheap
```

### **Use Google AI (Cheapest)**
```python
# config.py
AI_PROVIDER = "google" 
GOOGLE_API_KEY = "your-google-key"
GOOGLE_MODEL = "gemini-1.5-flash"  # Most cost-effective
```

### **Switch Back to Local Ollama**
```python
# config.py
AI_PROVIDER = "ollama"  # That's it!
```

## 💰 **Cost Comparison**

| Provider | Cost per 1K tokens | Best for |
|----------|-------------------|----------|
| **Ollama** | **FREE** | Development, privacy |
| **Google Gemini** | $0.00008 | Production (cheapest) |
| **OpenAI GPT-4o-mini** | $0.00015 | Balanced quality/cost |
| **Anthropic Claude** | $0.00025 | High quality responses |

## 🎯 **What Changes When You Switch**

### **Switching TO API Provider:**
✅ **Better AI responses** - Professional-grade models  
✅ **No local setup** - No need to run Ollama  
✅ **Faster responses** - Cloud-based processing  
✅ **Multiple users** - Better scalability  
💰 **Small cost** - Pay per use (very affordable)

### **Switching BACK to Ollama:**
✅ **Completely free** - No API costs  
✅ **Privacy** - Everything runs locally  
✅ **No internet needed** - Works offline  
⚠️ **Local resources** - Uses your computer's power

## 🔄 **Dynamic Switching (Advanced)**

You can even switch providers via API calls:

```bash
# Switch to OpenAI
curl -X POST http://localhost:5000/api/ai/switch-provider \
  -H "Content-Type: application/json" \
  -d '{"provider": "openai"}'

# Switch back to Ollama  
curl -X POST http://localhost:5000/api/ai/switch-provider \
  -H "Content-Type: application/json" \
  -d '{"provider": "ollama"}'
```

## 🛡️ **Security Best Practices**

### **For API Keys:**
```python
# Option 1: Environment variables (recommended)
import os
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")

# Option 2: Direct in config.py (development only)
OPENAI_API_KEY = "sk-your-key-here"
```

### **Set environment variables:**
```bash
# Windows
set OPENAI_API_KEY=sk-your-key-here

# Linux/Mac
export OPENAI_API_KEY=sk-your-key-here
```

## 🚨 **Important Files**

### **Files You May Need to Update:**
- ✅ `config.py` - Add API keys and switch provider
- ✅ `requirements.txt` - Already updated with API packages

### **Files That Don't Change:**
- ✅ All your frontend code
- ✅ All your ServiceNow integration  
- ✅ All your existing functionality
- ✅ Your database and uploaded SOPs

## 🎯 **Recommended Setup**

### **For Development:**
```python
AI_PROVIDER = "ollama"  # Free, local
```

### **For Production:**
```python
AI_PROVIDER = "google"  # Cheapest API option
GOOGLE_API_KEY = "your-key"
```

### **For Best Quality:**
```python
AI_PROVIDER = "openai"  # Best balance
OPENAI_API_KEY = "your-key"
OPENAI_MODEL = "gpt-4o-mini"
```

## ✨ **The Magic: It Just Works!**

**Your ServiceNow AI Assistant is now future-ready:**

🔄 **Switch anytime** - Change one line in config.py  
🚀 **Zero downtime** - Restart and you're running new provider  
💪 **Best of both worlds** - Local privacy OR cloud power  
🎯 **Same great features** - Everything works exactly the same  

**Ready to try it? Just change `AI_PROVIDER` in your `config.py`!** 🚀
