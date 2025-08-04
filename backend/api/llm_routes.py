"""
LLM Provider Management API Routes
Handles provider health checks, configuration, and model management.
"""

from fastapi import APIRouter, HTTPException, BackgroundTasks
from fastapi.responses import JSONResponse
from typing import Dict, List, Optional, Any
import logging
import asyncio
from pydantic import BaseModel

from llm_client import (
    LLMClientFactory, 
    get_llm_client_with_fallback,
    LLMError,
    AuthenticationError,
    RateLimitError,
    ModelNotFoundError
)
from config import settings

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/llm", tags=["LLM Management"])


class ProviderStatus(BaseModel):
    """Provider status information"""
    provider: str
    available: bool
    models: List[str]
    error: Optional[str] = None
    base_url: Optional[str] = None


class ProviderConfig(BaseModel):
    """Provider configuration"""
    provider: str
    model: str
    api_key: Optional[str] = None


@router.get("/providers")
async def get_available_providers() -> Dict[str, Any]:
    """Get list of available LLM providers"""
    try:
        providers = LLMClientFactory.get_available_providers()
        return {
            "providers": providers,
            "default_provider": settings.default_llm_provider,
            "default_model": settings.default_model
        }
    except Exception as e:
        logger.error(f"Error getting available providers: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/providers/status")
async def get_provider_status() -> Dict[str, Any]:
    """Get status of all configured providers"""
    providers_status = {}
    
    # Check cloud providers
    if settings.openai_api_key:
        try:
            client = LLMClientFactory.create_client("openai", settings.openai_api_key)
            models = client.get_available_models()
            providers_status["openai"] = ProviderStatus(
                provider="openai",
                available=True,
                models=models[:5],  # Limit to first 5 models
                base_url="https://api.openai.com"
            )
        except Exception as e:
            providers_status["openai"] = ProviderStatus(
                provider="openai",
                available=False,
                models=[],
                error=str(e),
                base_url="https://api.openai.com"
            )
    
    if settings.anthropic_api_key:
        try:
            client = LLMClientFactory.create_client("anthropic", settings.anthropic_api_key)
            models = client.get_available_models()
            providers_status["anthropic"] = ProviderStatus(
                provider="anthropic",
                available=True,
                models=models[:5],  # Limit to first 5 models
                base_url="https://api.anthropic.com"
            )
        except Exception as e:
            providers_status["anthropic"] = ProviderStatus(
                provider="anthropic",
                available=False,
                models=[],
                error=str(e),
                base_url="https://api.anthropic.com"
            )
    
    # Check local providers
    try:
        client = LLMClientFactory.create_client("lmstudio")
        models = client.get_available_models()
        providers_status["lmstudio"] = ProviderStatus(
            provider="lmstudio",
            available=True,
            models=models,
            base_url=settings.lmstudio_base_url
        )
    except Exception as e:
        providers_status["lmstudio"] = ProviderStatus(
            provider="lmstudio",
            available=False,
            models=[],
            error=str(e),
            base_url=settings.lmstudio_base_url
        )
    
    try:
        client = LLMClientFactory.create_client("ollama")
        # For Ollama, we need to use the async method to get models
        if hasattr(client, 'get_available_models_async'):
            models = await client.get_available_models_async()
        else:
            models = client.get_available_models()
        
        providers_status["ollama"] = ProviderStatus(
            provider="ollama",
            available=True,
            models=models,
            base_url=settings.ollama_base_url
        )
    except Exception as e:
        providers_status["ollama"] = ProviderStatus(
            provider="ollama",
            available=False,
            models=[],
            error=str(e),
            base_url=settings.ollama_base_url
        )
    
    return {
        "providers": providers_status,
        "default_provider": settings.default_llm_provider,
        "local_provider": settings.local_llm_provider
    }


@router.post("/providers/test")
async def test_provider(config: ProviderConfig) -> Dict[str, Any]:
    """Test a specific provider with a simple request"""
    try:
        # Create client for the specified provider
        client = LLMClientFactory.create_client(
            config.provider, 
            config.api_key, 
            config.model
        )
        
        # Import LLMMessage here to avoid circular imports
        from llm_client import LLMMessage
        
        # Test with a simple message
        test_messages = [LLMMessage(role="user", content="Hello, this is a test.")]
        
        response = await client.generate(
            messages=test_messages,
            max_tokens=20,
            temperature=0.1
        )
        
        return {
            "success": True,
            "provider": config.provider,
            "model": config.model,
            "response": response.content[:100] + "..." if len(response.content) > 100 else response.content,
            "usage": response.usage
        }
        
    except AuthenticationError as e:
        raise HTTPException(status_code=401, detail=f"Authentication failed: {str(e)}")
    except RateLimitError as e:
        raise HTTPException(status_code=429, detail=f"Rate limit exceeded: {str(e)}")
    except ModelNotFoundError as e:
        raise HTTPException(status_code=404, detail=f"Model not found: {str(e)}")
    except LLMError as e:
        raise HTTPException(status_code=500, detail=f"LLM error: {str(e)}")
    except Exception as e:
        logger.error(f"Unexpected error testing provider: {e}")
        raise HTTPException(status_code=500, detail=f"Unexpected error: {str(e)}")


@router.get("/health")
async def llm_health_check() -> Dict[str, Any]:
    """Comprehensive LLM health check"""
    health_status = {
        "overall_status": "healthy",
        "providers": {},
        "recommended_provider": None,
        "errors": []
    }
    
    # Test each available provider
    providers = LLMClientFactory.get_available_providers()
    
    for provider in providers:
        try:
            # Create a simple test
            client = LLMClientFactory.create_client(provider)
            
            # Import LLMMessage here to avoid circular imports
            from llm_client import LLMMessage
            
            test_messages = [LLMMessage(role="user", content="Test")]
            response = await client.generate(
                messages=test_messages,
                max_tokens=5,
                temperature=0.1
            )
            
            health_status["providers"][provider] = {
                "status": "healthy",
                "response_time": "fast",  # Could be measured in a real implementation
                "model": client.model_name
            }
            
            # Set as recommended if it's the first working one
            if not health_status["recommended_provider"]:
                health_status["recommended_provider"] = provider
                
        except Exception as e:
            health_status["providers"][provider] = {
                "status": "unhealthy",
                "error": str(e)
            }
            health_status["errors"].append(f"{provider}: {str(e)}")
    
    # Set overall status
    working_providers = [
        p for p, status in health_status["providers"].items() 
        if status["status"] == "healthy"
    ]
    
    if not working_providers:
        health_status["overall_status"] = "unhealthy"
    elif len(working_providers) < len(providers):
        health_status["overall_status"] = "degraded"
    
    return health_status


@router.get("/models/{provider}")
async def get_provider_models(provider: str) -> Dict[str, Any]:
    """Get available models for a specific provider"""
    try:
        client = LLMClientFactory.create_client(provider)
        
        if provider == "ollama" and hasattr(client, 'get_available_models_async'):
            models = await client.get_available_models_async()
        else:
            models = client.get_available_models()
        
        return {
            "provider": provider,
            "models": models,
            "current_model": client.model_name
        }
        
    except Exception as e:
        logger.error(f"Error getting models for provider {provider}: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/switch-provider")
async def switch_provider(config: ProviderConfig) -> Dict[str, Any]:
    """Switch to a different provider (for testing purposes)"""
    try:
        # Test the new provider
        client = LLMClientFactory.create_client(
            config.provider, 
            config.api_key, 
            config.model
        )
        
        # Import LLMMessage here to avoid circular imports
        from llm_client import LLMMessage
        
        test_messages = [LLMMessage(role="user", content="Provider switch test")]
        response = await client.generate(
            messages=test_messages,
            max_tokens=10,
            temperature=0.1
        )
        
        return {
            "success": True,
            "message": f"Successfully switched to {config.provider}",
            "provider": config.provider,
            "model": config.model,
            "test_response": response.content[:50] + "..."
        }
        
    except Exception as e:
        logger.error(f"Error switching provider: {e}")
        raise HTTPException(status_code=500, detail=str(e)) 