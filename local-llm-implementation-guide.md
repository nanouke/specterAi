# Local LLM Implementation Guide

## Quick Implementation Steps

This guide shows the exact code changes needed to implement local LLM support (LM Studio and Ollama) in your Spec-Bot system.

## Step 1: Update Configuration

### 1.1 Add to `backend/config.py`

Add these fields to the `Settings` class:

```python
# Local LLM Configuration
lmstudio_base_url: str = Field("http://localhost:1234", env="LMSTUDIO_BASE_URL")
ollama_base_url: str = Field("http://localhost:11434", env="OLLAMA_BASE_URL")
local_llm_provider: str = Field("lmstudio", env="LOCAL_LLM_PROVIDER")
```

### 1.2 Add to `backend/env.example`

Add these lines:

```bash
# Local LLM Configuration
LMSTUDIO_BASE_URL=http://localhost:1234
OLLAMA_BASE_URL=http://localhost:11434
LOCAL_LLM_PROVIDER=lmstudio
```

## Step 2: Add Dependencies

### 2.1 Update `backend/requirements.txt`

Add this line:

```txt
httpx>=0.25.0
```

## Step 3: Implement Local LLM Clients

### 3.1 Add Imports to `backend/llm_client.py`

Add this import at the top:

```python
import httpx
```

### 3.2 Add LM Studio Client

Add this class after the `AnthropicClient` class:

```python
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
            
            logger.info(f"Generating response with LM Studio model: {self.model_name}")
            
            # Prepare request payload
            payload = {
                "model": self.model_name,
                "messages": lmstudio_messages,
                "max_tokens": max_tokens,
                "temperature": temperature,
                "stream": False,
                **kwargs
            }
            
            # Make the API call
            response = await self.client.post("/v1/chat/completions", json=payload)
            response.raise_for_status()
            
            data = response.json()
            
            # Extract the generated content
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
            
        except httpx.HTTPStatusError as e:
            if e.response.status_code == 429:
                raise RateLimitError(f"LM Studio rate limit exceeded: {e}")
            elif e.response.status_code == 401:
                raise AuthenticationError(f"LM Studio authentication failed: {e}")
            else:
                raise LLMError(f"LM Studio API error: {e}")
        except Exception as e:
            raise LLMError(f"Unexpected error with LM Studio: {e}")
    
    def get_available_models(self) -> List[str]:
        """Get list of available models from LM Studio"""
        try:
            # LM Studio typically uses the model name provided in the request
            return [self.model_name]
        except Exception as e:
            logger.error(f"Failed to get LM Studio models: {e}")
            return []
```

### 3.3 Add Ollama Client

Add this class after the `LMStudioClient` class:

```python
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
            
            # Prepare request payload
            payload = {
                "model": self.model_name,
                "messages": ollama_messages,
                "options": {
                    "num_predict": max_tokens,
                    "temperature": temperature,
                    **kwargs
                },
                "stream": False
            }
            
            # Make the API call
            response = await self.client.post("/api/chat", json=payload)
            response.raise_for_status()
            
            data = response.json()
            
            # Extract the generated content
            content = data["message"]["content"]
            if not content:
                raise LLMError("Empty response from Ollama API")
            
            # Ollama doesn't provide detailed usage stats
            usage = {
                "prompt_tokens": 0,
                "completion_tokens": len(content.split()),
                "total_tokens": len(content.split())
            }
            
            return LLMResponse(
                content=content,
                model=self.model_name,
                usage=usage,
                metadata={"provider": "ollama"},
                raw_response=data
            )
            
        except httpx.HTTPStatusError as e:
            if e.response.status_code == 429:
                raise RateLimitError(f"Ollama rate limit exceeded: {e}")
            elif e.response.status_code == 401:
                raise AuthenticationError(f"Ollama authentication failed: {e}")
            else:
                raise LLMError(f"Ollama API error: {e}")
        except Exception as e:
            raise LLMError(f"Unexpected error with Ollama: {e}")
    
    async def get_available_models(self) -> List[str]:
        """Get list of available models from Ollama"""
        try:
            response = await self.client.get("/api/tags")
            response.raise_for_status()
            data = response.json()
            return [model["name"] for model in data.get("models", [])]
        except Exception as e:
            logger.error(f"Failed to get Ollama models: {e}")
            return [self.model_name]
```

## Step 4: Update Factory

### 4.1 Update `LLMClientFactory.create_client`

Replace the method with:

```python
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
        return OllamaClient(api_key="", model_name=model_name)  # No API key needed
    else:
        raise ValueError(f"Unsupported LLM provider: {provider}")
```

### 4.2 Update `LLMClientFactory.create_from_config`

Replace the method with:

```python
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
```

## Step 5: Usage Examples

### 5.1 Using Local LLMs

```python
# Using LM Studio
client = LLMClientFactory.create_client("lmstudio", model_name="llama2-7b-chat")

# Using Ollama
client = LLMClientFactory.create_client("ollama", model_name="llama2")

# Or via configuration
# Set DEFAULT_LLM_PROVIDER=lmstudio or DEFAULT_LLM_PROVIDER=ollama in .env
client = get_llm_client()
```

### 5.2 Configuration Examples

In your `.env` file:

```bash
# For LM Studio
DEFAULT_LLM_PROVIDER=lmstudio
DEFAULT_MODEL=llama2-7b-chat
LMSTUDIO_BASE_URL=http://localhost:1234

# For Ollama
DEFAULT_LLM_PROVIDER=ollama
DEFAULT_MODEL=llama2
OLLAMA_BASE_URL=http://localhost:11434
```

## Step 6: Testing

### 6.1 Quick Test

Create a test script `test_local_llm.py`:

```python
import asyncio
from llm_client import get_llm_client
from llm_client import LLMMessage

async def test_local_llm():
    # Test LM Studio
    try:
        client = get_llm_client(provider="lmstudio", model_name="local-model")
        messages = [LLMMessage(role="user", content="Hello, how are you?")]
        response = await client.generate(messages)
        print(f"LM Studio Response: {response.content}")
    except Exception as e:
        print(f"LM Studio Error: {e}")
    
    # Test Ollama
    try:
        client = get_llm_client(provider="ollama", model_name="llama2")
        messages = [LLMMessage(role="user", content="Hello, how are you?")]
        response = await client.generate(messages)
        print(f"Ollama Response: {response.content}")
    except Exception as e:
        print(f"Ollama Error: {e}")

if __name__ == "__main__":
    asyncio.run(test_local_llm())
```

## Notes

- Make sure LM Studio is running on `http://localhost:1234`
- Make sure Ollama is running on `http://localhost:11434`
- Local LLMs don't require API keys
- Both providers support OpenAI-compatible API formats
- The implementation follows the same patterns as existing cloud providers 