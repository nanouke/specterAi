"""
Provider-agnostic LLM client system for Spec-Bot.
Supports OpenAI and Anthropic APIs with unified interface and error handling.
"""

from abc import ABC, abstractmethod
from typing import Optional, Dict, Any, List, Union
import logging
import asyncio
from dataclasses import dataclass
from enum import Enum

import openai
import anthropic
import httpx
from config import settings

logger = logging.getLogger(__name__)


class LLMError(Exception):
    """Base exception for LLM-related errors"""
    pass


class RateLimitError(LLMError):
    """Raised when API rate limits are exceeded"""
    pass


class AuthenticationError(LLMError):
    """Raised when API authentication fails"""
    pass


class ModelNotFoundError(LLMError):
    """Raised when the specified model is not available"""
    pass


@dataclass
class LLMMessage:
    """Standardized message format for LLM communication"""
    role: str  # "user", "assistant", "system"
    content: str
    metadata: Optional[Dict[str, Any]] = None


@dataclass
class LLMResponse:
    """Standardized response format from LLM providers"""
    content: str
    model: str
    usage: Optional[Dict[str, int]] = None
    metadata: Optional[Dict[str, Any]] = None
    raw_response: Optional[Any] = None


class LLMClient(ABC):
    """Abstract base class for LLM providers"""
    
    def __init__(self, api_key: str, model_name: str = "default"):
        """Initialize the LLM client with API key and model"""
        self.api_key = api_key
        self.model_name = model_name
        self.client = None
        self._initialize_client()
    
    @abstractmethod
    def _initialize_client(self) -> None:
        """Initialize the provider-specific client"""
        pass
    
    @abstractmethod
    async def generate(
        self, 
        messages: List[LLMMessage],
        max_tokens: Optional[int] = None,
        temperature: Optional[float] = None,
        **kwargs
    ) -> LLMResponse:
        """Generate a response from the LLM"""
        pass
    
    @abstractmethod
    def get_available_models(self) -> List[str]:
        """Get list of available models for this provider"""
        pass
    
    def validate_api_key(self) -> bool:
        """Test if the API key is valid"""
        try:
            # Simple validation - try to get available models
            models = self.get_available_models()
            return len(models) > 0
        except Exception as e:
            logger.error(f"API key validation failed: {e}")
            return False


class OpenAIClient(LLMClient):
    """OpenAI API client implementation"""
    
    def _initialize_client(self) -> None:
        """Initialize OpenAI client"""
        if not self.api_key:
            raise AuthenticationError("OpenAI API key is required")
        
        self.client = openai.AsyncOpenAI(api_key=self.api_key)
        
        # Set default model if not specified
        if self.model_name == "default":
            self.model_name = "gpt-4.1"
    
    async def generate(
        self,
        messages: List[LLMMessage],
        max_tokens: Optional[int] = None,
        temperature: Optional[float] = None,
        **kwargs
    ) -> LLMResponse:
        """Generate response using OpenAI API"""
        try:
            # Convert our message format to OpenAI format
            openai_messages = [
                {"role": msg.role, "content": msg.content} 
                for msg in messages
            ]
            
            # Get provider-specific configuration
            provider_config = settings.get_provider_config("openai")
            
            # Set defaults from provider config if not provided
            if max_tokens is None:
                max_tokens = provider_config["max_tokens"]
            if temperature is None:
                temperature = provider_config["temperature"]
            
            # Add advanced parameters from config
            generation_params = {
                "model": self.model_name,
                "messages": openai_messages,
                "max_tokens": max_tokens,
                "temperature": temperature,
                "top_p": provider_config.get("top_p", 1.0),
                "frequency_penalty": provider_config.get("frequency_penalty", 0.0),
                "presence_penalty": provider_config.get("presence_penalty", 0.0),
            }
            
            # Add stop sequences if configured
            if "stop" in provider_config:
                generation_params["stop"] = provider_config["stop"]
            
            # Add any additional kwargs
            generation_params.update(kwargs)
            
            logger.info(f"Generating response with OpenAI model: {self.model_name}")
            
            # Make the API call with timeout
            response = await asyncio.wait_for(
                self.client.chat.completions.create(**generation_params),
                timeout=provider_config.get("timeout_seconds", 60)
            )
            
            # Extract the generated content
            content = response.choices[0].message.content
            if not content:
                raise LLMError("Empty response from OpenAI API")
            
            # Extract usage information
            usage = None
            if response.usage:
                usage = {
                    "prompt_tokens": response.usage.prompt_tokens,
                    "completion_tokens": response.usage.completion_tokens,
                    "total_tokens": response.usage.total_tokens
                }
            
            return LLMResponse(
                content=content,
                model=self.model_name,
                usage=usage,
                metadata={
                    "finish_reason": response.choices[0].finish_reason,
                    "provider": "openai"
                },
                raw_response=response
            )
        
        except openai.RateLimitError as e:
            logger.error(f"OpenAI rate limit exceeded: {e}")
            raise RateLimitError(f"OpenAI rate limit exceeded: {e}")
        
        except openai.AuthenticationError as e:
            logger.error(f"OpenAI authentication failed: {e}")
            raise AuthenticationError(f"OpenAI authentication failed: {e}")
        
        except openai.NotFoundError as e:
            logger.error(f"OpenAI model not found: {e}")
            raise ModelNotFoundError(f"OpenAI model '{self.model_name}' not found: {e}")
        
        except Exception as e:
            logger.error(f"OpenAI API error: {e}")
            raise LLMError(f"OpenAI API error: {e}")
    
    async def generate_with_retry(
        self,
        messages: List[LLMMessage],
        max_tokens: Optional[int] = None,
        temperature: Optional[float] = None,
        **kwargs
    ) -> LLMResponse:
        """Generate response with automatic retry logic"""
        provider_config = settings.get_provider_config("openai")
        max_retries = provider_config.get("retry_attempts", 3)
        retry_delay = provider_config.get("retry_delay", 1.0)
        
        last_exception = None
        
        for attempt in range(max_retries + 1):
            try:
                return await self.generate(messages, max_tokens, temperature, **kwargs)
            except (RateLimitError, AuthenticationError, ModelNotFoundError) as e:
                # Don't retry these types of errors
                raise e
            except Exception as e:
                last_exception = e
                if attempt < max_retries:
                    logger.warning(f"Attempt {attempt + 1} failed, retrying in {retry_delay}s: {e}")
                    await asyncio.sleep(retry_delay)
                    # Exponential backoff
                    retry_delay *= 2
                else:
                    logger.error(f"All {max_retries + 1} attempts failed")
                    raise LLMError(f"OpenAI API failed after {max_retries + 1} attempts: {e}")
        
        # This should never be reached, but just in case
        raise last_exception or LLMError("Unknown error in retry logic")
    
    def get_available_models(self) -> List[str]:
        """Get available OpenAI models (based on official OpenAI documentation)"""
        return [
            "gpt-4.1",  # Latest GPT-4.1 flagship model (April 2025) - most advanced
            "gpt-4.1-mini",  # Smaller, faster version of GPT-4.1
            "gpt-4.1-nano",  # Smallest, most efficient version of GPT-4.1
            "gpt-4o",  # GPT-4 Omni - previous flagship model
            "gpt-4o-mini",  # Smaller, faster version of GPT-4 Omni
            "gpt-4o-2024-08-06",  # Specific version optimized for structured outputs
            "gpt-4-turbo",  # Latest GPT-4 Turbo
            "gpt-4-turbo-preview",  # Preview version of GPT-4 Turbo
            "gpt-4",  # Standard GPT-4
            "gpt-3.5-turbo",  # Most recent GPT-3.5 Turbo
            "gpt-3.5-turbo-0125"  # Specific GPT-3.5 version
        ]


class AnthropicClient(LLMClient):
    """Anthropic Claude API client implementation"""
    
    def _initialize_client(self) -> None:
        """Initialize Anthropic client"""
        if not self.api_key:
            raise AuthenticationError("Anthropic API key is required")
        
        self.client = anthropic.AsyncAnthropic(api_key=self.api_key)
        
        # Set default model if not specified
        if self.model_name == "default":
            self.model_name = "claude-3-sonnet-20240229"
    
    async def generate(
        self,
        messages: List[LLMMessage],
        max_tokens: Optional[int] = None,
        temperature: Optional[float] = None,
        **kwargs
    ) -> LLMResponse:
        """Generate response using Anthropic Claude API"""
        try:
            # Separate system message from conversation messages
            system_message = None
            conversation_messages = []
            
            for msg in messages:
                if msg.role == "system":
                    system_message = msg.content
                else:
                    conversation_messages.append({
                        "role": msg.role,
                        "content": msg.content
                    })
            
            # Set defaults from config if not provided
            if max_tokens is None:
                max_tokens = settings.max_tokens
            if temperature is None:
                temperature = settings.temperature
            
            logger.info(f"Generating response with Anthropic model: {self.model_name}")
            
            # Prepare API call parameters
            api_params = {
                "model": self.model_name,
                "messages": conversation_messages,
                "max_tokens": max_tokens,
                "temperature": temperature,
                **kwargs
            }
            
            # Add system message if present
            if system_message:
                api_params["system"] = system_message
            
            # Make the API call
            response = await self.client.messages.create(**api_params)
            
            # Extract the generated content
            content = ""
            for content_block in response.content:
                if content_block.type == "text":
                    content += content_block.text
            
            if not content:
                raise LLMError("Empty response from Anthropic API")
            
            # Extract usage information
            usage = None
            if response.usage:
                usage = {
                    "prompt_tokens": response.usage.input_tokens,
                    "completion_tokens": response.usage.output_tokens,
                    "total_tokens": response.usage.input_tokens + response.usage.output_tokens
                }
            
            return LLMResponse(
                content=content,
                model=self.model_name,
                usage=usage,
                metadata={
                    "stop_reason": response.stop_reason,
                    "provider": "anthropic"
                },
                raw_response=response
            )
        
        except anthropic.RateLimitError as e:
            logger.error(f"Anthropic rate limit exceeded: {e}")
            raise RateLimitError(f"Anthropic rate limit exceeded: {e}")
        
        except anthropic.AuthenticationError as e:
            logger.error(f"Anthropic authentication failed: {e}")
            raise AuthenticationError(f"Anthropic authentication failed: {e}")
        
        except anthropic.NotFoundError as e:
            logger.error(f"Anthropic model not found: {e}")
            raise ModelNotFoundError(f"Anthropic model '{self.model_name}' not found: {e}")
        
        except Exception as e:
            logger.error(f"Anthropic API error: {e}")
            raise LLMError(f"Anthropic API error: {e}")
    
    def get_available_models(self) -> List[str]:
        """Get available Anthropic models"""
        return [
            "claude-3-opus-20240229",
            "claude-3-sonnet-20240229",
            "claude-3-haiku-20240307",
            "claude-2.1",
            "claude-2.0",
            "claude-instant-1.2"
        ]


class LMStudioClient(LLMClient):
    """LM Studio local API client implementation"""
    
    def _initialize_client(self) -> None:
        """Initialize LM Studio client"""
        self.base_url = settings.lmstudio_base_url
        self.client = httpx.AsyncClient(base_url=self.base_url, timeout=60.0)
        
        # Set default model if not specified
        if self.model_name == "default":
            self.model_name = "local-model"
    
    async def generate(
        self,
        messages: List[LLMMessage],
        max_tokens: Optional[int] = None,
        temperature: Optional[float] = None,
        **kwargs
    ) -> LLMResponse:
        """Generate response using LM Studio API"""
        try:
            # Convert messages to LM Studio format
            lmstudio_messages = [
                {"role": msg.role, "content": msg.content} 
                for msg in messages
            ]
            
            # Set defaults from config if not provided
            if max_tokens is None:
                max_tokens = settings.max_tokens
            if temperature is None:
                temperature = settings.temperature
            
            # Apply LM Studio specific settings if available
            if hasattr(settings, 'lmstudio_max_tokens') and settings.lmstudio_max_tokens:
                max_tokens = settings.lmstudio_max_tokens
            if hasattr(settings, 'lmstudio_temperature') and settings.lmstudio_temperature:
                temperature = settings.lmstudio_temperature
            
            logger.info(f"Generating response with LM Studio model: {self.model_name}")
            logger.info(f"Parameters: max_tokens={max_tokens}, temperature={temperature}")
            
            # Prepare request payload with conservative defaults for LM Studio
            payload = {
                "model": self.model_name,
                "messages": lmstudio_messages,
                "max_tokens": min(max_tokens, 1000),  # Conservative max tokens
                "temperature": min(temperature, 0.7),  # Conservative temperature
                "stream": False,
                **kwargs
            }
            
            # Make the API call
            response = await self.client.post("/v1/chat/completions", json=payload)
            
            # Check for prediction errors specifically
            if response.status_code == 200:
                try:
                    data = response.json()
                except Exception as json_error:
                    logger.error(f"Failed to parse LM Studio response JSON: {json_error}")
                    raise LLMError(f"Invalid JSON response from LM Studio: {json_error}")
                
                # Check for prediction error in response
                if "error" in data and "prediction-error" in str(data["error"]).lower():
                    logger.error(f"LM Studio prediction error: {data['error']}")
                    raise LLMError(f"LM Studio prediction error: {data['error']}")
                
                # Extract the generated content
                if "choices" not in data or not data["choices"]:
                    raise LLMError("No choices in LM Studio response")
                
                content = data["choices"][0]["message"]["content"]
                if not content:
                    raise LLMError("Empty response from LM Studio API")
                
                # Extract usage information
                usage = None
                if "usage" in data:
                    usage = {
                        "prompt_tokens": data["usage"].get("prompt_tokens", 0),
                        "completion_tokens": data["usage"].get("completion_tokens", 0),
                        "total_tokens": data["usage"].get("total_tokens", 0)
                    }
                
                return LLMResponse(
                    content=content,
                    model=self.model_name,
                    usage=usage,
                    metadata={"provider": "lmstudio"},
                    raw_response=data
                )
            else:
                # Handle HTTP errors
                response.raise_for_status()
            
        except httpx.HTTPStatusError as e:
            if e.response.status_code == 429:
                raise RateLimitError(f"LM Studio rate limit exceeded: {e}")
            elif e.response.status_code == 401:
                raise AuthenticationError(f"LM Studio authentication failed: {e}")
            elif e.response.status_code == 500:
                # Check if it's a prediction error
                try:
                    error_data = e.response.json()
                    if "error" in error_data and "prediction-error" in str(error_data["error"]).lower():
                        logger.error(f"LM Studio prediction error (HTTP 500): {error_data['error']}")
                        raise LLMError(f"LM Studio prediction error: {error_data['error']}")
                except:
                    pass
                raise LLMError(f"LM Studio server error (500): {e}")
            else:
                raise LLMError(f"LM Studio API error: {e}")
        except Exception as e:
            logger.error(f"Unexpected error with LM Studio: {e}")
            raise LLMError(f"Unexpected error with LM Studio: {e}")
    
    def get_available_models(self) -> List[str]:
        """Get list of available models from LM Studio"""
        try:
            # LM Studio typically uses the model name provided in the request
            return [self.model_name]
        except Exception as e:
            logger.error(f"Failed to get LM Studio models: {e}")
            return []


class OllamaClient(LLMClient):
    """Ollama local API client implementation"""
    
    def _initialize_client(self) -> None:
        """Initialize Ollama client"""
        self.base_url = settings.ollama_base_url
        self.client = httpx.AsyncClient(base_url=self.base_url, timeout=60.0)
        
        # Set default model if not specified
        if self.model_name == "default":
            self.model_name = "llama2"
    
    async def generate(
        self,
        messages: List[LLMMessage],
        max_tokens: Optional[int] = None,
        temperature: Optional[float] = None,
        **kwargs
    ) -> LLMResponse:
        """Generate response using Ollama API"""
        try:
            # Convert messages to Ollama format
            ollama_messages = [
                {"role": msg.role, "content": msg.content} 
                for msg in messages
            ]
            
            # Set defaults from config if not provided
            if max_tokens is None:
                max_tokens = settings.max_tokens
            if temperature is None:
                temperature = settings.temperature
            
            logger.info(f"Generating response with Ollama model: {self.model_name}")
            
            # Prepare request payload for Ollama
            payload = {
                "model": self.model_name,
                "messages": ollama_messages,
                "stream": False,
                "options": {
                    "num_predict": max_tokens,
                    "temperature": temperature,
                    **kwargs
                }
            }
            
            # Make the API call
            response = await self.client.post("/api/chat", json=payload)
            response.raise_for_status()
            
            data = response.json()
            
            # Extract the generated content
            content = data["message"]["content"]
            if not content:
                raise LLMError("Empty response from Ollama API")
            
            # Ollama doesn't provide detailed usage stats, so we estimate
            # This is a rough estimation based on content length
            estimated_tokens = len(content.split()) * 1.3  # Rough token estimation
            usage = {
                "prompt_tokens": 0,  # Ollama doesn't provide this
                "completion_tokens": int(estimated_tokens),
                "total_tokens": int(estimated_tokens)
            }
            
            return LLMResponse(
                content=content,
                model=self.model_name,
                usage=usage,
                metadata={"provider": "ollama"},
                raw_response=data
            )
            
        except httpx.HTTPStatusError as e:
            if e.response.status_code == 404:
                raise ModelNotFoundError(f"Ollama model '{self.model_name}' not found: {e}")
            elif e.response.status_code == 500:
                raise LLMError(f"Ollama server error: {e}")
            else:
                raise LLMError(f"Ollama API error: {e}")
        except Exception as e:
            raise LLMError(f"Unexpected error with Ollama: {e}")
    
    def get_available_models(self) -> List[str]:
        """Get list of available models from Ollama"""
        try:
            # This would require a sync call, but we'll return the current model
            # In a real implementation, you might want to cache this or make it async
            return [self.model_name]
        except Exception as e:
            logger.error(f"Failed to get Ollama models: {e}")
            return []
    
    async def get_available_models_async(self) -> List[str]:
        """Get list of available models from Ollama (async version)"""
        try:
            response = await self.client.get("/api/tags")
            response.raise_for_status()
            data = response.json()
            return [model["name"] for model in data.get("models", [])]
        except Exception as e:
            logger.error(f"Failed to get Ollama models: {e}")
            return []


class LLMClientFactory:
    """Factory class for creating LLM clients"""
    
    @staticmethod
    def create_client(
        provider: str,
        api_key: str = None,  # Make optional for local providers
        model_name: str = "default"
    ) -> LLMClient:
        """Create an LLM client for the specified provider"""
        
        provider_lower = provider.lower()
        
        if provider_lower == "openai":
            return OpenAIClient(api_key=api_key, model_name=model_name)
        elif provider_lower == "anthropic":
            return AnthropicClient(api_key=api_key, model_name=model_name)
        elif provider_lower == "lmstudio":
            return LMStudioClient(api_key="", model_name=model_name)  # No API key needed
        elif provider_lower == "ollama":
            return OllamaClient(api_key="", model_name=model_name) # No API key needed
        else:
            raise ValueError(f"Unsupported LLM provider: {provider}")
    
    @staticmethod
    def create_from_config() -> LLMClient:
        """Create an LLM client using configuration settings"""
        
        provider = settings.default_llm_provider
        model = settings.default_model
        
        if provider == "openai":
            if not settings.openai_api_key:
                raise ValueError("OpenAI API key not configured")
            return OpenAIClient(api_key=settings.openai_api_key, model_name=model)
        
        elif provider == "anthropic":
            if not settings.anthropic_api_key:
                raise ValueError("Anthropic API key not configured")
            return AnthropicClient(api_key=settings.anthropic_api_key, model_name=model)
        
        elif provider == "lmstudio":
            return LMStudioClient(api_key="", model_name=model)
            
        elif provider == "ollama":
            return OllamaClient(api_key="", model_name=model)
            
        else:
            raise ValueError(f"Unsupported LLM provider in config: {provider}")
    
    @staticmethod
    async def create_with_fallback() -> LLMClient:
        """Create an LLM client with fallback to available providers"""
        
        # Try the configured provider first
        try:
            return LLMClientFactory.create_from_config()
        except Exception as e:
            logger.warning(f"Failed to create client with configured provider: {e}")
        
        # Fallback order: OpenAI -> Anthropic -> LM Studio -> Ollama
        fallback_providers = [
            ("openai", settings.openai_api_key),
            ("anthropic", settings.anthropic_api_key),
            ("lmstudio", ""),
            ("ollama", "")
        ]
        
        for provider, api_key in fallback_providers:
            try:
                if provider in ["openai", "anthropic"] and not api_key:
                    continue
                
                client = LLMClientFactory.create_client(provider, api_key)
                
                # Test the client
                if await LLMClientFactory._test_client(client):
                    logger.info(f"Successfully created client with fallback provider: {provider}")
                    return client
                    
            except Exception as e:
                logger.warning(f"Failed to create client with provider {provider}: {e}")
                continue
        
        raise LLMError("No available LLM providers found")
    
    @staticmethod
    async def _test_client(client: LLMClient) -> bool:
        """Test if a client is working by making a simple request"""
        try:
            # Create a simple test message
            test_messages = [LLMMessage(role="user", content="Hello")]
            
            # Try to generate a response (with minimal tokens to avoid costs)
            response = await client.generate(
                messages=test_messages,
                max_tokens=10,
                temperature=0.1
            )
            
            return bool(response.content)
            
        except Exception as e:
            logger.debug(f"Client test failed: {e}")
            return False
    
    @staticmethod
    def get_available_providers() -> List[str]:
        """Get list of available providers based on configuration"""
        providers = []
        
        if settings.openai_api_key:
            providers.append("openai")
        
        if settings.anthropic_api_key:
            providers.append("anthropic")
        
        # Local providers are always available (will be tested at runtime)
        providers.extend(["lmstudio", "ollama"])
        
        return providers


# Convenience function for getting a client
def get_llm_client(
    provider: Optional[str] = None,
    model_name: Optional[str] = None,
    api_key: Optional[str] = None
) -> LLMClient:
    """
    Get an LLM client with optional overrides.
    Falls back to configuration settings if parameters not provided.
    """
    
    # Use provided parameters or fall back to config
    provider = provider or settings.default_llm_provider
    model_name = model_name or settings.default_model
    
    # For local providers, don't require API key
    if provider in ["lmstudio", "ollama"]:
        return LLMClientFactory.create_client(provider, "", model_name)
    
    # For cloud providers, get API key based on provider
    if api_key:
        return LLMClientFactory.create_client(provider, api_key, model_name)
    else:
        return LLMClientFactory.create_from_config()


# Async convenience function with fallback
async def get_llm_client_with_fallback(
    provider: Optional[str] = None,
    model_name: Optional[str] = None,
    api_key: Optional[str] = None
) -> LLMClient:
    """
    Get an LLM client with fallback to available providers.
    This is the recommended function for production use.
    """
    
    # If specific provider is requested, try it first
    if provider:
        try:
            return get_llm_client(provider, model_name, api_key)
        except Exception as e:
            logger.warning(f"Requested provider {provider} failed: {e}")
    
    # Otherwise, use fallback mechanism
    return await LLMClientFactory.create_with_fallback() 