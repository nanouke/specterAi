#!/usr/bin/env python3
"""
Setup script for local LLM configuration and testing
"""

import asyncio
import sys
import os
import httpx
from pathlib import Path

# Add the backend directory to the Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from config import settings

async def check_lmstudio_health():
    """Check if LM Studio is running and accessible"""
    print("Checking LM Studio health...")
    
    try:
        async with httpx.AsyncClient(timeout=5.0) as client:
            # Try to connect to LM Studio
            response = await client.get(f"{settings.lmstudio_base_url}/v1/models")
            
            if response.status_code == 200:
                print("✅ LM Studio is running and accessible")
                return True
            else:
                print(f"❌ LM Studio responded with status code: {response.status_code}")
                return False
                
    except httpx.ConnectError:
        print("❌ Cannot connect to LM Studio")
        print(f"   Expected URL: {settings.lmstudio_base_url}")
        print("   Make sure LM Studio is running and the URL is correct")
        return False
    except Exception as e:
        print(f"❌ Error checking LM Studio: {e}")
        return False


async def check_ollama_health():
    """Check if Ollama is running and accessible"""
    print("Checking Ollama health...")
    
    try:
        async with httpx.AsyncClient(timeout=5.0) as client:
            # Try to connect to Ollama
            response = await client.get(f"{settings.ollama_base_url}/api/tags")
            
            if response.status_code == 200:
                print("✅ Ollama is running and accessible")
                return True
            else:
                print(f"❌ Ollama responded with status code: {response.status_code}")
                return False
                
    except httpx.ConnectError:
        print("❌ Cannot connect to Ollama")
        print(f"   Expected URL: {settings.ollama_base_url}")
        print("   Make sure Ollama is running and the URL is correct")
        return False
    except Exception as e:
        print(f"❌ Error checking Ollama: {e}")
        return False

async def test_lmstudio_api():
    """Test LM Studio API with a simple request"""
    print("\nTesting LM Studio API...")
    
    try:
        async with httpx.AsyncClient(timeout=30.0) as client:
            # Test with a simple chat completion request
            payload = {
                "model": "local-model",
                "messages": [
                    {"role": "user", "content": "Hello, this is a test message."}
                ],
                "max_tokens": 50,
                "temperature": 0.7,
                "stream": False
            }
            
            response = await client.post(
                f"{settings.lmstudio_base_url}/v1/chat/completions",
                json=payload
            )
            
            if response.status_code == 200:
                data = response.json()
                content = data["choices"][0]["message"]["content"]
                print("✅ LM Studio API test successful")
                print(f"   Response: {content[:100]}...")
                return True
            else:
                print(f"❌ LM Studio API test failed with status: {response.status_code}")
                print(f"   Response: {response.text}")
                return False
                
    except Exception as e:
        print(f"❌ LM Studio API test error: {e}")
        return False


async def test_ollama_api():
    """Test Ollama API with a simple request"""
    print("\nTesting Ollama API...")
    
    try:
        async with httpx.AsyncClient(timeout=30.0) as client:
            # Test with a simple chat completion request
            payload = {
                "model": "llama2",
                "messages": [
                    {"role": "user", "content": "Hello, this is a test message."}
                ],
                "stream": False,
                "options": {
                    "num_predict": 50,
                    "temperature": 0.7
                }
            }
            
            response = await client.post(
                f"{settings.ollama_base_url}/api/chat",
                json=payload
            )
            
            if response.status_code == 200:
                data = response.json()
                content = data["message"]["content"]
                print("✅ Ollama API test successful")
                print(f"   Response: {content[:100]}...")
                return True
            else:
                print(f"❌ Ollama API test failed with status: {response.status_code}")
                print(f"   Response: {response.text}")
                return False
                
    except Exception as e:
        print(f"❌ Ollama API test error: {e}")
        return False

def check_environment():
    """Check environment configuration"""
    print("Checking environment configuration...")
    
    env_file = Path(".env")
    if not env_file.exists():
        print("⚠️  No .env file found")
        print("   Copy env.example to .env and configure your settings")
        return False
    
    print("✅ .env file found")
    
    # Check for local LLM configuration
    with open(env_file, 'r') as f:
        content = f.read()
        
    if "LMSTUDIO_BASE_URL" in content:
        print("✅ LM Studio configuration found in .env")
    else:
        print("⚠️  LM Studio configuration not found in .env")
        print("   Add: LMSTUDIO_BASE_URL=http://localhost:1234")
    
    if "OLLAMA_BASE_URL" in content:
        print("✅ Ollama configuration found in .env")
    else:
        print("⚠️  Ollama configuration not found in .env")
        print("   Add: OLLAMA_BASE_URL=http://localhost:11434")
    
    if "LOCAL_LLM_PROVIDER" in content:
        print("✅ Local LLM provider configuration found")
    else:
        print("⚠️  Local LLM provider configuration not found")
        print("   Add: LOCAL_LLM_PROVIDER=lmstudio")
    
    return True

def print_setup_instructions():
    """Print setup instructions for local LLM providers"""
    print("\n" + "=" * 60)
    print("Local LLM Setup Instructions")
    print("=" * 60)
    
    print("\n=== LM Studio Setup ===")
    print("\n1. Download and Install LM Studio:")
    print("   - Visit: https://lmstudio.ai/")
    print("   - Download and install LM Studio")
    
    print("\n2. Load a Model:")
    print("   - Open LM Studio")
    print("   - Go to 'Local Server' tab")
    print("   - Click 'Start Server'")
    print("   - Load a model (e.g., Llama 2, Mistral, etc.)")
    
    print("\n=== Ollama Setup ===")
    print("\n1. Install Ollama:")
    print("   - Visit: https://ollama.ai/")
    print("   - Download and install Ollama")
    
    print("\n2. Pull a Model:")
    print("   - Open terminal/command prompt")
    print("   - Run: ollama pull llama2")
    print("   - Or run: ollama pull mistral")
    print("   - Start Ollama service: ollama serve")
    
    print("\n=== Environment Configuration ===")
    print("\n3. Configure Environment:")
    print("   - Copy env.example to .env")
    print("   - Add these lines to .env:")
    print("     LMSTUDIO_BASE_URL=http://localhost:1234")
    print("     OLLAMA_BASE_URL=http://localhost:11434")
    print("     LOCAL_LLM_PROVIDER=lmstudio  # or ollama")
    print("     DEFAULT_LLM_PROVIDER=lmstudio  # or ollama")
    print("     DEFAULT_MODEL=local-model  # or llama2 for Ollama")
    
    print("\n4. Test the Setup:")
    print("   - Run: python test_local_llm.py")
    print("   - Or run: python setup_local_llm.py")
    
    print("\n5. Start the Backend:")
    print("   - Run: python main.py")
    print("   - The backend will now use your local LLM for requests")

async def main():
    """Main setup function"""
    print("Local LLM Setup and Configuration")
    print("=" * 40)
    
    # Check environment
    check_environment()
    
    # Check both local providers
    lmstudio_healthy = await check_lmstudio_health()
    ollama_healthy = await check_ollama_health()
    
    if lmstudio_healthy:
        # Test LM Studio API
        lmstudio_api_working = await test_lmstudio_api()
        
        if lmstudio_api_working:
            print("\n🎉 LM Studio is fully configured and working!")
            print("\nYou can now:")
            print("1. Set DEFAULT_LLM_PROVIDER=lmstudio in your .env file")
            print("2. Restart the backend server")
            print("3. Use LM Studio for all LLM requests")
        else:
            print("\n⚠️  LM Studio is running but API test failed")
            print("   Check that a model is loaded in LM Studio")
    else:
        print("\n💡 LM Studio is not running or not accessible")
    
    if ollama_healthy:
        # Test Ollama API
        ollama_api_working = await test_ollama_api()
        
        if ollama_api_working:
            print("\n🎉 Ollama is fully configured and working!")
            print("\nYou can now:")
            print("1. Set DEFAULT_LLM_PROVIDER=ollama in your .env file")
            print("2. Restart the backend server")
            print("3. Use Ollama for all LLM requests")
        else:
            print("\n⚠️  Ollama is running but API test failed")
            print("   Check that a model is pulled (e.g., ollama pull llama2)")
    else:
        print("\n💡 Ollama is not running or not accessible")
    
    if not lmstudio_healthy and not ollama_healthy:
        print("\n💡 No local LLM providers are running")
        print_setup_instructions()

if __name__ == "__main__":
    asyncio.run(main()) 