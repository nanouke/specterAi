# Spec-Bot Backend

AI-powered specification generation backend with LangGraph workflow orchestration.

## 🚀 Quick Start

### Prerequisites
- Python 3.11+ (tested with Python 3.13.3)
- Windows 10/11 (or compatible OS)

### Installation

1. **Navigate to the backend directory:**
   ```bash
   cd backend
   ```

2. **Create virtual environment:**
   ```bash
   python -m venv venv
   ```

3. **Activate virtual environment:**
   ```bash
   # Windows (PowerShell)
   .\venv\Scripts\Activate.ps1
   
   # Windows (Command Prompt)
   .\venv\Scripts\activate.bat
   ```

4. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

### Running the Backend

#### Option 1: Using the provided batch files (Recommended)

**For Development (with hot reload):**
```bash
start-dev.bat
```

**For Production:**
```bash
start.bat
```

#### Option 2: Manual startup

**With hot reload (development):**
```bash
uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

**Without hot reload (production):**
```bash
python main.py
```

### Testing the Installation

Run the startup test to verify everything is working:
```bash
python test_startup.py
```

You should see:
```
✅ Testing FastAPI app creation...
   App title: Spec-Bot API
   App version: 1.0.0
   Available routes: 19
✅ Backend startup test passed!
```

## 🔧 Configuration

### Environment Variables

Create a `.env` file in the backend directory with your API keys:

```env
# Required API Keys
OPENAI_API_KEY=your-openai-api-key-here
ANTHROPIC_API_KEY=your-anthropic-api-key-here

# Optional API Keys
TAVILY_API_KEY=your-tavily-api-key-here

# Application Settings
ENVIRONMENT=development
LOG_LEVEL=info
DEFAULT_LLM_PROVIDER=openai
DEFAULT_MODEL=gpt-4.1
```

### API Keys Required

## 🤖 Local LLM Support

Spec-Bot now supports local LLM providers (LM Studio and Ollama) in addition to cloud providers. This allows you to run the system without API costs and with full privacy.

### Supported Local Providers

#### LM Studio
- **URL**: `http://localhost:1234`
- **Setup**: Download from [lmstudio.ai](https://lmstudio.ai/)
- **Models**: Supports various models like Llama 2, Mistral, etc.

#### Ollama
- **URL**: `http://localhost:11434`
- **Setup**: Download from [ollama.ai](https://ollama.ai/)
- **Models**: Supports various models like llama2, mistral, etc.

### Local LLM Configuration

Add these environment variables to your `.env` file:

```env
# Local LLM Configuration
LMSTUDIO_BASE_URL=http://localhost:1234
OLLAMA_BASE_URL=http://localhost:11434
LOCAL_LLM_PROVIDER=lmstudio  # or ollama
DEFAULT_LLM_PROVIDER=lmstudio  # or ollama
DEFAULT_MODEL=local-model  # or llama2 for Ollama
```

### Setup and Testing

1. **Install and start your local LLM service**
2. **Run the setup script:**
   ```bash
   python setup_local_llm.py
   ```
3. **Test the implementation:**
   ```bash
   python test_local_llm_implementation.py
   ```

### Provider Fallback

The system includes automatic fallback between providers:
1. Tries the configured default provider
2. Falls back to available cloud providers (OpenAI, Anthropic)
3. Falls back to local providers (LM Studio, Ollama)

### API Endpoints

The following endpoints are available for LLM management:

- `GET /api/llm/providers` - List available providers
- `GET /api/llm/providers/status` - Get status of all providers
- `POST /api/llm/providers/test` - Test a specific provider
- `GET /api/llm/health` - Comprehensive health check
- `GET /api/llm/models/{provider}` - Get models for a provider
- `POST /api/llm/switch-provider` - Switch to a different provider

- **OpenAI API Key**: Required for GPT-4.1 integration
- **Anthropic API Key**: Required for Claude integration
- **Tavily API Key**: Optional for web research features

## 📡 API Endpoints

Once running, the backend will be available at:
- **API Base URL**: `http://localhost:8000`
- **API Documentation**: `http://localhost:8000/docs`
- **Health Check**: `http://localhost:8000/health`

### Core Endpoints

- `POST /api/spec/start` - Start a new specification workflow
- `GET /api/spec/status` - Get current workflow status
- `POST /api/spec/approve` - Approve or request changes
- `POST /api/spec/reset` - Reset workflow
- `GET /api/spec/files` - Get generated files
- `GET /api/spec/preview/{phase}` - Preview specific phase document

## 🏗️ Architecture

### Core Components

- **FastAPI**: Web framework for API endpoints
- **LangGraph**: Workflow orchestration for AI generation
- **LangChain**: LLM integration and prompt management
- **Jinja2**: Template rendering for document generation
- **Pydantic**: Data validation and settings management

### Workflow Phases

1. **Requirements Generation**: AI creates initial requirements document
2. **Design Generation**: AI creates design document based on requirements
3. **Tasks Generation**: AI creates task breakdown based on requirements + design
4. **Human Approval**: Each phase requires human approval before proceeding
5. **File Output**: Generated documents saved to `.specbot/specs/{feature}/`

## 🐛 Troubleshooting

### Common Issues

**1. Import Errors**
- Ensure virtual environment is activated
- Run `pip install -r requirements.txt` again
- Check Python version (3.11+ required)

**2. Port Already in Use**
- Change port in `main.py` or use different port
- Kill existing process using port 8000

**3. API Key Issues**
- Verify API keys in `.env` file
- Check API key permissions and quotas
- Ensure keys are valid and active

**4. Permission Errors**
- Run as administrator if needed
- Check file permissions for output directories

### Debug Mode

Enable debug logging by setting in `.env`:
```env
LOG_LEVEL=debug
```

## 📁 File Structure

```
backend/
├── api/                    # API route handlers
│   ├── workflow_routes.py  # Workflow management endpoints
│   └── file_routes.py      # File management endpoints
├── templates/              # Jinja2 templates
│   ├── requirements.md     # Requirements template
│   ├── design.md          # Design template
│   └── tasks.md           # Tasks template
├── main.py                # FastAPI application entry point
├── config.py              # Configuration management
├── workflow.py            # LangGraph workflow definition
├── workflow_nodes.py      # Workflow node implementations
├── workflow_state.py      # State management
├── llm_client.py          # LLM provider integration
├── template_engine.py     # Template processing
├── file_manager.py        # File I/O operations
├── requirements.txt       # Python dependencies
├── start.bat             # Production startup script
├── start-dev.bat         # Development startup script
└── test_startup.py       # Startup verification test
```

## 🔄 Integration with Frontend

The backend is designed to work with the React frontend:
- CORS configured for `http://localhost:3000` and `http://localhost:5173`
- RESTful API endpoints for all workflow operations
- Real-time status updates via polling
- File preview and management endpoints

## 📊 Performance

- **Complete spec generation**: ~2.5 minutes
- **Generated content**: 40,000+ characters per spec
- **API response time**: <100ms for status checks
- **Memory usage**: ~200MB typical
- **Concurrent workflows**: Supported via state isolation

## 🚀 Production Deployment

For production deployment:
1. Set `ENVIRONMENT=production` in `.env`
2. Use production WSGI server (Gunicorn, etc.)
3. Configure reverse proxy (Nginx, etc.)
4. Set up proper logging and monitoring
5. Secure API keys and environment variables

## 📝 License

This project is part of the Spec-Bot AI specification generation system. 