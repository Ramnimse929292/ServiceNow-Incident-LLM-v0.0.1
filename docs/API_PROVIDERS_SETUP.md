# API-Based AI Providers Setup Guide

This guide explains how to configure and use API-based AI providers (OpenAI, Anthropic, Azure OpenAI, Google AI) instead of or alongside local Ollama.

## 🔄 Switching from Ollama to API Providers

### 1. Update Configuration

Edit your `config.py` file to switch providers:

```python
# Change this line to use API-based provider
AI_PROVIDER = "openai"  # Options: "ollama", "openai", "anthropic", "azure", "google"
```

### 2. Configure API Keys

Add your API keys to `config.py`:

```python
# OpenAI Configuration
OPENAI_API_KEY = "sk-your-openai-api-key-here"
OPENAI_MODEL = "gpt-4o-mini"  # or "gpt-4o", "gpt-3.5-turbo"

# Anthropic Configuration  
ANTHROPIC_API_KEY = "sk-ant-your-anthropic-key-here"
ANTHROPIC_MODEL = "claude-3-haiku-20240307"  # or "claude-3-sonnet", "claude-3-opus"

# Azure OpenAI Configuration
AZURE_OPENAI_API_KEY = "your-azure-key"
AZURE_OPENAI_ENDPOINT = "https://your-resource.openai.azure.com"
AZURE_OPENAI_DEPLOYMENT_NAME = "your-deployment-name"

# Google AI Configuration
GOOGLE_API_KEY = "your-google-ai-key"
GOOGLE_MODEL = "gemini-1.5-flash"  # or "gemini-1.5-pro"
```

## 🔑 Getting API Keys

### OpenAI
1. Go to [OpenAI API Keys](https://platform.openai.com/api-keys)
2. Sign in or create an account
3. Click "Create new secret key"
4. Copy the key and add to `config.py`
5. **Cost**: Pay-per-use, ~$0.0005-0.03 per 1K tokens

### Anthropic (Claude)
1. Go to [Anthropic Console](https://console.anthropic.com/)
2. Sign up for an account
3. Navigate to "API Keys" section
4. Generate a new API key
5. **Cost**: Pay-per-use, ~$0.0008-0.015 per 1K tokens

### Azure OpenAI
1. Go to [Azure Portal](https://portal.azure.com/)
2. Create an "Azure OpenAI" resource
3. Deploy a model (e.g., GPT-4)
4. Get endpoint URL and API key from "Keys and Endpoint"
5. **Cost**: Pay-per-use, similar to OpenAI pricing

### Google AI (Gemini)
1. Go to [Google AI Studio](https://makersuite.google.com/app/apikey)
2. Sign in with Google account
3. Click "Create API Key"
4. Copy the key
5. **Cost**: Free tier available, then pay-per-use

## 💰 Cost Comparison

| Provider | Model | Cost per 1K tokens | Best for |
|----------|-------|-------------------|----------|
| **Ollama** | llama3.2:1b | **FREE** (local) | Development, privacy |
| **OpenAI** | gpt-4o-mini | $0.00015 | Balanced cost/quality |
| **OpenAI** | gpt-4o | $0.005 | Highest quality |
| **Anthropic** | claude-3-haiku | $0.00025 | Fast responses |
| **Anthropic** | claude-3-sonnet | $0.003 | Balanced |
| **Google** | gemini-1.5-flash | $0.000075 | Most cost-effective |
| **Azure** | gpt-4 | $0.005 | Enterprise integration |

## 🚀 Usage Examples

### Basic Configuration

```python
# config.py
AI_PROVIDER = "openai"
OPENAI_API_KEY = "sk-your-key-here"
OPENAI_MODEL = "gpt-4o-mini"
```

### Switching Providers Programmatically

```python
from src.ai_service_enhanced import ai_service

# Check available providers
available = ai_service.get_available_providers()
print(f"Available providers: {available}")

# Switch to OpenAI
ai_service.switch_provider("openai")

# Switch to Anthropic
ai_service.switch_provider("anthropic")

# Get provider info
info = ai_service.get_provider_info()
print(f"Current provider: {info['current_provider']}")
```

### API Endpoint Usage

```bash
# Chat with current provider
curl -X POST http://localhost:5000/api/ai/chat \
  -H "Content-Type: application/json" \
  -d '{
    "message": "Help me resolve this ServiceNow incident",
    "conversation_id": "incident_123"
  }'

# Switch provider via API
curl -X POST http://localhost:5000/api/ai/provider \
  -H "Content-Type: application/json" \
  -d '{"provider": "openai"}'

# Get provider information
curl http://localhost:5000/api/ai/providers
```

## 🔧 Advanced Configuration

### Model Selection

Each provider offers different models with varying capabilities:

```python
# OpenAI Models
OPENAI_MODEL = "gpt-4o"          # Most capable, expensive
OPENAI_MODEL = "gpt-4o-mini"     # Balanced, recommended
OPENAI_MODEL = "gpt-3.5-turbo"   # Fast, cost-effective

# Anthropic Models  
ANTHROPIC_MODEL = "claude-3-opus-20240229"    # Most capable
ANTHROPIC_MODEL = "claude-3-sonnet-20240229"  # Balanced
ANTHROPIC_MODEL = "claude-3-haiku-20240307"   # Fast, cheap

# Google Models
GOOGLE_MODEL = "gemini-1.5-pro"   # Most capable
GOOGLE_MODEL = "gemini-1.5-flash" # Fast, cost-effective
```

### Custom Parameters

```python
# Universal AI settings (applies to all providers)
AI_TEMPERATURE = 0.7      # Creativity (0.0-1.0)
AI_MAX_TOKENS = 2000      # Response length
AI_TIMEOUT = 60           # Request timeout
AI_RETRY_ATTEMPTS = 3     # Retry failed requests
```

### Environment Variables (Alternative)

Instead of hardcoding keys in `config.py`, use environment variables:

```python
# config.py
import os
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY", "")
```

```bash
# Set environment variables
export OPENAI_API_KEY="sk-your-key-here"
export ANTHROPIC_API_KEY="sk-ant-your-key-here"
```

## 🛡️ Security Best Practices

### 1. Protect API Keys
- Never commit API keys to version control
- Use environment variables in production
- Rotate keys regularly
- Monitor usage and set billing alerts

### 2. Rate Limiting
```python
# config.py
RATE_LIMIT_AI = 20  # Requests per minute
```

### 3. Cost Control
- Set up billing alerts in provider dashboards
- Monitor token usage
- Use cheaper models for development
- Implement request caching

## 🔍 Troubleshooting

### Common Issues

#### "No available AI providers"
- Check if API keys are configured
- Verify internet connectivity
- Ensure provider service is not down

#### "API key invalid"
- Double-check the API key format
- Ensure key has proper permissions
- Check if key has expired

#### "Rate limit exceeded"
- Wait before retrying
- Upgrade to higher tier plan
- Implement request queuing

#### High costs
- Switch to cheaper models
- Reduce `AI_MAX_TOKENS`
- Implement response caching
- Monitor usage dashboards

### Debug Mode

Enable debug logging to troubleshoot issues:

```python
# config.py
LOG_LEVEL = "DEBUG"
```

## 🔄 Migration from Ollama

### Step-by-Step Migration

1. **Install API packages**:
   ```bash
   pip install openai anthropic google-generativeai
   ```

2. **Get API key** from your chosen provider

3. **Update config.py**:
   ```python
   AI_PROVIDER = "openai"  # Change from "ollama"
   OPENAI_API_KEY = "your-key-here"
   ```

4. **Test the connection**:
   ```python
   from src.ai_service_enhanced import ai_service
   info = ai_service.get_provider_info()
   print(info)
   ```

5. **Update your application code** (if needed) - most code should work unchanged

### Fallback Strategy

Keep Ollama as a fallback:

```python
# The system will automatically fall back to available providers
# if the primary provider fails
```

## 📊 Monitoring and Analytics

### Usage Tracking

Monitor your API usage through provider dashboards:

- **OpenAI**: [Usage Dashboard](https://platform.openai.com/usage)
- **Anthropic**: [Console Usage](https://console.anthropic.com/)
- **Google**: [Cloud Console](https://console.cloud.google.com/)

### Cost Optimization

1. **Use appropriate models** for different tasks
2. **Implement caching** for repeated queries
3. **Set token limits** to control costs
4. **Monitor and alert** on usage spikes

---

## 🎯 Recommendations

### For Development
- Start with **Ollama** (free, local)
- Use **OpenAI gpt-4o-mini** for testing API integration

### For Production
- **OpenAI gpt-4o-mini**: Best balance of cost/quality
- **Google Gemini Flash**: Most cost-effective
- **Anthropic Claude Haiku**: Fast responses

### For Enterprise
- **Azure OpenAI**: Better compliance and security
- **Anthropic Claude Sonnet**: High quality, good for complex tasks

Choose based on your specific needs: cost, quality, speed, and compliance requirements.
