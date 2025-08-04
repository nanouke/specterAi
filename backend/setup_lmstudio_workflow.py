#!/usr/bin/env python3
"""
Setup script to configure LM Studio for workflow generation
"""

import asyncio
import sys
import os
import json
import httpx
from pathlib import Path

# Add the backend directory to the Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from config import settings
from llm_client import LMStudioClient, LLMMessage

async def test_workflow_with_lmstudio():
    """Test the complete workflow with LM Studio"""
    print("🧪 Testing Complete Workflow with LM Studio")
    print("="*50)
    
    try:
        # Create LM Studio client
        client = LMStudioClient(api_key="", model_name="local-model")
        
        # Test the workflow prompt that's used in task generation
        system_prompt = """You are an experienced project manager and software development lead. Your task is to create detailed implementation plans based on requirements and design specifications.

Given requirements and design documents, you should:
1. Break down the work into logical phases and tasks
2. Define clear task descriptions with acceptance criteria
3. Estimate effort and identify dependencies
4. Plan resource requirements and timeline
5. Identify risks and mitigation strategies
6. Define success metrics and quality assurance processes
7. **IMPORTANT**: Ensure all tasks align with the specified technology stack and development approach outlined in the requirements and design

**CRITICAL: Use this EXACT format for your response:**

### Phase 1: [Phase Name]

Brief description of this phase.

| Task ID | Task Description | Acceptance Criteria | Estimate | Dependencies |
|---------|------------------|-------------------|-----------|--------------|
| 1.1 Task Name | Detailed description of what needs to be done | Clear criteria for completion | Time estimate | Previous tasks or external deps |
| 1.2 Another Task | Another detailed description | More acceptance criteria | Time estimate | Dependencies if any |

### Phase 2: [Phase Name]

Brief description of this phase.

| Task ID | Task Description | Acceptance Criteria | Estimate | Dependencies |
|---------|------------------|-------------------|-----------|--------------|
| 2.1 Task Name | Detailed description | Clear criteria | Time estimate | Dependencies |

Continue this pattern for all phases. Each phase must use "### Phase" headers and tasks must be in the table format shown above."""

        user_prompt = """Please generate a comprehensive implementation plan based on the following information:

**Feature Name:** User Authentication System

**Description:** Implement a secure user authentication system with login, registration, password reset, and session management features.

Create a detailed implementation plan that breaks down the work into phases and specific tasks. Include estimates, dependencies, resource requirements, quality assurance processes, and success metrics. The plan should be actionable and guide a development team through the implementation."""

        messages = [
            LLMMessage(role="system", content=system_prompt),
            LLMMessage(role="user", content=user_prompt)
        ]
        
        print("   Testing workflow task generation...")
        print("   Using optimized settings: max_tokens=200, temperature=0.1")
        
        response = await client.generate(
            messages, 
            max_tokens=200, 
            temperature=0.1
        )
        
        print("✅ SUCCESS: Workflow task generation works!")
        print(f"   Response length: {len(response.content)} characters")
        print(f"   First 500 chars:")
        print("   " + "="*50)
        print(response.content[:500])
        print("   " + "="*50)
        
        return True
        
    except Exception as e:
        print(f"❌ ERROR: {e}")
        return False

def create_env_file():
    """Create the .env file with LM Studio configuration"""
    print("\n📝 Creating .env file with LM Studio configuration...")
    
    env_content = """# LM Studio Configuration for Spec-Bot
# Copy this to backend/.env

# Local LLM Settings
LMSTUDIO_BASE_URL=http://localhost:1234
LOCAL_LLM_PROVIDER=lmstudio

# Optimized LLM Parameters (tested and working)
MAX_TOKENS=200
TEMPERATURE=0.1
TOP_P=0.9
FREQUENCY_PENALTY=0.0
PRESENCE_PENALTY=0.0

# LM Studio Specific Settings
LMSTUDIO_MAX_TOKENS=200
LMSTUDIO_TEMPERATURE=0.1

# Default Provider Settings
DEFAULT_LLM_PROVIDER=lmstudio
DEFAULT_MODEL=local-model

# Timeout and Retry Settings
TIMEOUT_SECONDS=60
RETRY_ATTEMPTS=3
RETRY_DELAY=1.0

# Other Settings
ENVIRONMENT=development
LOG_LEVEL=info
"""
    
    # Write to a file that can be copied
    with open("lmstudio_env_template.txt", "w") as f:
        f.write(env_content)
    
    print("   ✅ Created lmstudio_env_template.txt")
    print("   📍 Copy this content to backend/.env")
    print("   🔧 This configuration is optimized for LM Studio")

def print_setup_instructions():
    """Print setup instructions"""
    print("\n" + "="*60)
    print("🚀 LM STUDIO WORKFLOW SETUP INSTRUCTIONS")
    print("="*60)
    
    print("\n1. **Create .env file:**")
    print("   - Copy the content from lmstudio_env_template.txt")
    print("   - Create a file named .env in the backend directory")
    print("   - Paste the configuration content")
    
    print("\n2. **Restart Backend:**")
    print("   - Stop your current backend server")
    print("   - Start it again to load the new configuration")
    
    print("\n3. **Test Frontend:**")
    print("   - Open your frontend application")
    print("   - Start a new workflow")
    print("   - Select 'lmstudio' as the LLM provider")
    print("   - Use 'local-model' as the model name")
    
    print("\n4. **Verify Configuration:**")
    print("   - The workflow should now use LM Studio")
    print("   - No API key errors should occur")
    print("   - Task generation should work with optimized settings")
    
    print("\n5. **Troubleshooting:**")
    print("   - Make sure LM Studio is running on http://localhost:1234")
    print("   - Ensure a model is loaded in LM Studio")
    print("   - Check that the model responds to simple prompts")
    print("   - If issues persist, run: python debug_lmstudio.py")

async def main():
    """Run the complete setup"""
    print("🚀 LM Studio Workflow Setup")
    print("="*40)
    
    # Test the workflow
    success = await test_workflow_with_lmstudio()
    
    if success:
        print("\n✅ LM Studio workflow test successful!")
        create_env_file()
        print_setup_instructions()
    else:
        print("\n❌ LM Studio workflow test failed!")
        print("   Please check your LM Studio setup first:")
        print("   1. Make sure LM Studio is running")
        print("   2. Ensure a model is loaded")
        print("   3. Run: python debug_lmstudio.py")

if __name__ == "__main__":
    asyncio.run(main()) 