"""
Enhanced AI Service with Multiple Provider Support
Supports Ollama (local), OpenAI, Anthropic, Azure OpenAI, and Google AI
"""

import os
import json
import logging
import requests
from typing import Dict, List, Optional, Any
from abc import ABC, abstractmethod
import time

# Import configuration
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import config

logger = logging.getLogger(__name__)

class AIProvider(ABC):
    """Abstract base class for AI providers"""
    
    @abstractmethod
    def chat(self, messages: List[Dict[str, str]], **kwargs) -> str:
        """Send chat messages and get response"""
        pass
    
    @abstractmethod
    def is_available(self) -> bool:
        """Check if the provider is available and configured"""
        pass

class OllamaProvider(AIProvider):
    """Ollama local AI provider"""
    
    def __init__(self):
        self.base_url = config.OLLAMA_BASE_URL
        self.model = config.OLLAMA_MODEL
        self.timeout = config.OLLAMA_TIMEOUT
    
    def chat(self, messages: List[Dict[str, str]], **kwargs) -> str:
        """Send chat to Ollama"""
        try:
            # Convert messages to Ollama format
            prompt = self._format_messages(messages)
            
            payload = {
                "model": self.model,
                "prompt": prompt,
                "stream": False,
                "options": {
                    "temperature": kwargs.get("temperature", config.AI_TEMPERATURE),
                    "num_predict": kwargs.get("max_tokens", config.AI_MAX_TOKENS)
                }
            }
            
            response = requests.post(
                f"{self.base_url}/api/generate",
                json=payload,
                timeout=self.timeout
            )
            response.raise_for_status()
            
            result = response.json()
            return result.get("response", "")
            
        except Exception as e:
            logger.error(f"Ollama error: {e}")
            raise
    
    def _format_messages(self, messages: List[Dict[str, str]]) -> str:
        """Convert chat messages to a single prompt"""
        formatted = []
        for msg in messages:
            role = msg.get("role", "user")
            content = msg.get("content", "")
            if role == "system":
                formatted.append(f"System: {content}")
            elif role == "user":
                formatted.append(f"Human: {content}")
            elif role == "assistant":
                formatted.append(f"Assistant: {content}")
        return "\n\n".join(formatted) + "\n\nAssistant:"
    
    def is_available(self) -> bool:
        """Check if Ollama is running"""
        try:
            response = requests.get(f"{self.base_url}/api/tags", timeout=5)
            return response.status_code == 200
        except:
            return False

class OpenAIProvider(AIProvider):
    """OpenAI API provider"""
    
    def __init__(self):
        self.api_key = config.OPENAI_API_KEY
        self.model = config.OPENAI_MODEL
        self.base_url = config.OPENAI_BASE_URL
        self.organization = config.OPENAI_ORGANIZATION
    
    def chat(self, messages: List[Dict[str, str]], **kwargs) -> str:
        """Send chat to OpenAI"""
        try:
            headers = {
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json"
            }
            
            if self.organization:
                headers["OpenAI-Organization"] = self.organization
            
            payload = {
                "model": self.model,
                "messages": messages,
                "temperature": kwargs.get("temperature", config.AI_TEMPERATURE),
                "max_tokens": kwargs.get("max_tokens", config.AI_MAX_TOKENS)
            }
            
            response = requests.post(
                f"{self.base_url}/chat/completions",
                headers=headers,
                json=payload,
                timeout=config.AI_TIMEOUT
            )
            response.raise_for_status()
            
            result = response.json()
            return result["choices"][0]["message"]["content"]
            
        except Exception as e:
            logger.error(f"OpenAI error: {e}")
            raise
    
    def is_available(self) -> bool:
        """Check if OpenAI API key is configured"""
        return bool(self.api_key and self.api_key.strip())

class AnthropicProvider(AIProvider):
    """Anthropic Claude API provider"""
    
    def __init__(self):
        self.api_key = config.ANTHROPIC_API_KEY
        self.model = config.ANTHROPIC_MODEL
        self.base_url = config.ANTHROPIC_BASE_URL
    
    def chat(self, messages: List[Dict[str, str]], **kwargs) -> str:
        """Send chat to Anthropic"""
        try:
            headers = {
                "x-api-key": self.api_key,
                "Content-Type": "application/json",
                "anthropic-version": "2023-06-01"
            }
            
            # Convert messages format for Anthropic
            system_message = ""
            formatted_messages = []
            
            for msg in messages:
                if msg["role"] == "system":
                    system_message = msg["content"]
                else:
                    formatted_messages.append(msg)
            
            payload = {
                "model": self.model,
                "messages": formatted_messages,
                "max_tokens": kwargs.get("max_tokens", config.AI_MAX_TOKENS),
                "temperature": kwargs.get("temperature", config.AI_TEMPERATURE)
            }
            
            if system_message:
                payload["system"] = system_message
            
            response = requests.post(
                f"{self.base_url}/v1/messages",
                headers=headers,
                json=payload,
                timeout=config.AI_TIMEOUT
            )
            response.raise_for_status()
            
            result = response.json()
            return result["content"][0]["text"]
            
        except Exception as e:
            logger.error(f"Anthropic error: {e}")
            raise
    
    def is_available(self) -> bool:
        """Check if Anthropic API key is configured"""
        return bool(self.api_key and self.api_key.strip())

class AzureOpenAIProvider(AIProvider):
    """Azure OpenAI API provider"""
    
    def __init__(self):
        self.api_key = config.AZURE_OPENAI_API_KEY
        self.endpoint = config.AZURE_OPENAI_ENDPOINT
        self.api_version = config.AZURE_OPENAI_API_VERSION
        self.deployment_name = config.AZURE_OPENAI_DEPLOYMENT_NAME
    
    def chat(self, messages: List[Dict[str, str]], **kwargs) -> str:
        """Send chat to Azure OpenAI"""
        try:
            headers = {
                "api-key": self.api_key,
                "Content-Type": "application/json"
            }
            
            payload = {
                "messages": messages,
                "temperature": kwargs.get("temperature", config.AI_TEMPERATURE),
                "max_tokens": kwargs.get("max_tokens", config.AI_MAX_TOKENS)
            }
            
            url = f"{self.endpoint}/openai/deployments/{self.deployment_name}/chat/completions?api-version={self.api_version}"
            
            response = requests.post(
                url,
                headers=headers,
                json=payload,
                timeout=config.AI_TIMEOUT
            )
            response.raise_for_status()
            
            result = response.json()
            return result["choices"][0]["message"]["content"]
            
        except Exception as e:
            logger.error(f"Azure OpenAI error: {e}")
            raise
    
    def is_available(self) -> bool:
        """Check if Azure OpenAI is configured"""
        return bool(self.api_key and self.endpoint and self.deployment_name)

class GoogleAIProvider(AIProvider):
    """Google AI (Gemini) API provider"""
    
    def __init__(self):
        self.api_key = config.GOOGLE_API_KEY
        self.model = config.GOOGLE_MODEL
        self.base_url = config.GOOGLE_BASE_URL
    
    def chat(self, messages: List[Dict[str, str]], **kwargs) -> str:
        """Send chat to Google AI"""
        try:
            # Convert messages to Google AI format
            contents = []
            for msg in messages:
                role = "user" if msg["role"] in ["user", "system"] else "model"
                contents.append({
                    "role": role,
                    "parts": [{"text": msg["content"]}]
                })
            
            payload = {
                "contents": contents,
                "generationConfig": {
                    "temperature": kwargs.get("temperature", config.AI_TEMPERATURE),
                    "maxOutputTokens": kwargs.get("max_tokens", config.AI_MAX_TOKENS)
                }
            }
            
            url = f"{self.base_url}/v1beta/models/{self.model}:generateContent?key={self.api_key}"
            
            response = requests.post(
                url,
                json=payload,
                timeout=config.AI_TIMEOUT
            )
            response.raise_for_status()
            
            result = response.json()
            return result["candidates"][0]["content"]["parts"][0]["text"]
            
        except Exception as e:
            logger.error(f"Google AI error: {e}")
            raise
    
    def is_available(self) -> bool:
        """Check if Google AI API key is configured"""
        return bool(self.api_key and self.api_key.strip())

class EnhancedAIService:
    """Enhanced AI service with multiple provider support"""
    
    def __init__(self):
        self.providers = {
            "ollama": OllamaProvider(),
            "openai": OpenAIProvider(),
            "anthropic": AnthropicProvider(),
            "azure": AzureOpenAIProvider(),
            "google": GoogleAIProvider()
        }
        self.current_provider = config.AI_PROVIDER
        self.conversation_history = {}
    
    def get_provider(self, provider_name: Optional[str] = None) -> AIProvider:
        """Get AI provider instance"""
        provider_name = provider_name or self.current_provider
        
        if provider_name not in self.providers:
            raise ValueError(f"Unknown provider: {provider_name}")
        
        provider = self.providers[provider_name]
        
        if not provider.is_available():
            # Try fallback providers
            for fallback_name, fallback_provider in self.providers.items():
                if fallback_name != provider_name and fallback_provider.is_available():
                    logger.warning(f"Provider {provider_name} unavailable, using {fallback_name}")
                    return fallback_provider
            
            raise RuntimeError(f"No available AI providers. Current: {provider_name}")
        
        return provider
    
    def chat(self, message: str, conversation_id: str = "default", 
             system_prompt: Optional[str] = None, **kwargs) -> str:
        """Send chat message and get response"""
        try:
            # Initialize conversation if needed
            if conversation_id not in self.conversation_history:
                self.conversation_history[conversation_id] = []
            
            # Add system prompt if provided
            messages = []
            if system_prompt:
                messages.append({"role": "system", "content": system_prompt})
            
            # Add conversation history
            messages.extend(self.conversation_history[conversation_id])
            
            # Add current message
            messages.append({"role": "user", "content": message})
            
            # Get response from provider
            provider = self.get_provider()
            response = provider.chat(messages, **kwargs)
            
            # Update conversation history
            self.conversation_history[conversation_id].append(
                {"role": "user", "content": message}
            )
            self.conversation_history[conversation_id].append(
                {"role": "assistant", "content": response}
            )
            
            # Limit conversation history length
            max_history = 20  # Keep last 20 messages
            if len(self.conversation_history[conversation_id]) > max_history:
                self.conversation_history[conversation_id] = \
                    self.conversation_history[conversation_id][-max_history:]
            
            return response
            
        except Exception as e:
            logger.error(f"AI chat error: {e}")
            return f"I apologize, but I'm experiencing technical difficulties. Error: {str(e)}"
    
    def clear_conversation(self, conversation_id: str = "default"):
        """Clear conversation history"""
        if conversation_id in self.conversation_history:
            del self.conversation_history[conversation_id]
    
    def get_available_providers(self) -> List[str]:
        """Get list of available providers"""
        available = []
        for name, provider in self.providers.items():
            if provider.is_available():
                available.append(name)
        return available
    
    def switch_provider(self, provider_name: str):
        """Switch to a different provider"""
        if provider_name not in self.providers:
            raise ValueError(f"Unknown provider: {provider_name}")
        
        provider = self.providers[provider_name]
        if not provider.is_available():
            raise RuntimeError(f"Provider {provider_name} is not available")
        
        self.current_provider = provider_name
        logger.info(f"Switched to AI provider: {provider_name}")
    
    def get_provider_info(self) -> Dict[str, Any]:
        """Get information about current provider"""
        provider_name = self.current_provider
        provider = self.providers[provider_name]
        
        info = {
            "current_provider": provider_name,
            "is_available": provider.is_available(),
            "available_providers": self.get_available_providers()
        }
        
        # Add provider-specific info
        if provider_name == "ollama":
            info["model"] = config.OLLAMA_MODEL
            info["base_url"] = config.OLLAMA_BASE_URL
        elif provider_name == "openai":
            info["model"] = config.OPENAI_MODEL
            info["has_api_key"] = bool(config.OPENAI_API_KEY)
        elif provider_name == "anthropic":
            info["model"] = config.ANTHROPIC_MODEL
            info["has_api_key"] = bool(config.ANTHROPIC_API_KEY)
        elif provider_name == "azure":
            info["deployment"] = config.AZURE_OPENAI_DEPLOYMENT_NAME
            info["has_api_key"] = bool(config.AZURE_OPENAI_API_KEY)
        elif provider_name == "google":
            info["model"] = config.GOOGLE_MODEL
            info["has_api_key"] = bool(config.GOOGLE_API_KEY)
        
        return info

# Global AI service instance
ai_service = EnhancedAIService()

# Convenience functions for backward compatibility
def chat_with_ai(message: str, conversation_id: str = "default", 
                system_prompt: Optional[str] = None) -> str:
    """Send chat message to AI"""
    return ai_service.chat(message, conversation_id, system_prompt)

def get_ai_provider_info() -> Dict[str, Any]:
    """Get AI provider information"""
    return ai_service.get_provider_info()

def switch_ai_provider(provider_name: str):
    """Switch AI provider"""
    ai_service.switch_provider(provider_name)
