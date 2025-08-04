# Local LLM Setup Guide

This guide provides detailed instructions for setting up and configuring local LLM providers (LM Studio and Ollama) with Spec-Bot.

## Overview

Local LLM providers allow you to run Spec-Bot without relying on cloud APIs, providing:
- **Cost savings**: No API usage fees
- **Privacy**: All data stays on your local machine
- **Offline operation**: Works without internet connection
- **Customization**: Use any compatible model

## Supported Providers

### 1. LM Studio

LM Studio is a desktop application that provides a local API server for running various LLM models.

#### Installation

1. **Download LM Studio:**
   - Visit [lmstudio.ai](https://lmstudio.ai/)
   - Download the latest version for your OS
   - Install the application

2. **Load a Model:**
   - Open LM Studio
   - Go to the "Search" tab
   - Search for and download a model (recommended: Llama 2, Mistral, or CodeLlama)
   - Wait for the download to complete

3. **Start the Server:**
   - Go to the "Local Server" tab
   - Click "Start Server"
   - The server will start on `http://localhost:1234`
   - Load your downloaded model

#### Configuration

Add to your `.env` file:
```env
LMSTUDIO_BASE_URL=http://localhost:1234
LOCAL_LLM_PROVIDER=lmstudio
DEFAULT_LLM_PROVIDER=lmstudio
DEFAULT_MODEL=local-model
```

### 2. Ollama

Ollama is a command-line tool for running LLMs locally with a simple API.

#### Installation

1. **Download Ollama:**
   - Visit [ollama.ai](https://ollama.ai/)
   - Download and install for your OS
   - Follow the installation instructions

2. **Pull a Model:**
   ```bash
   # Pull Llama 2 (recommended)
   ollama pull llama2
   
   # Or pull Mistral
   ollama pull mistral
   
   # Or pull CodeLlama for coding tasks
   ollama pull codellama
   ```

3. **Start Ollama Service:**
   ```bash
   ollama serve
   ```
   This starts the service on `http://localhost:11434`

#### Configuration

Add to your `.env` file:
```env
OLLAMA_BASE_URL=http://localhost:11434
LOCAL_LLM_PROVIDER=ollama
DEFAULT_LLM_PROVIDER=ollama
DEFAULT_MODEL=llama2
```

## Setup Verification

### 1. Run the Setup Script

```bash
cd backend
python setup_local_llm.py
```

This script will:
- Check your environment configuration
- Test connectivity to local LLM services
- Verify API functionality
- Provide setup instructions if needed

### 2. Run the Test Suite

```bash
python test_local_llm_implementation.py
```

This comprehensive test will verify:
- Configuration loading
- Provider selection logic
- LM Studio client functionality
- Ollama client functionality
- Fallback mechanisms

### 3. Test API Endpoints

Once the backend is running, you can test the LLM endpoints:

```bash
# Check provider status
curl http://localhost:8000/api/llm/providers/status

# Test a specific provider
curl -X POST http://localhost:8000/api/llm/providers/test \
  -H "Content-Type: application/json" \
  -d '{"provider": "lmstudio", "model": "local-model"}'

# Get health status
curl http://localhost:8000/api/llm/health
```

## Model Recommendations

### For General Use
- **LM Studio**: Llama 2 7B, Mistral 7B
- **Ollama**: `llama2`, `mistral`

### For Code Generation
- **LM Studio**: CodeLlama 7B, CodeLlama 13B
- **Ollama**: `codellama`, `codellama:13b`

### For Performance vs Quality Trade-off
- **Fast**: Llama 2 7B, Mistral 7B
- **Better Quality**: Llama 2 13B, CodeLlama 13B

## Troubleshooting

### Common Issues

#### LM Studio Issues

**Problem**: "Cannot connect to LM Studio"
- **Solution**: Make sure LM Studio is running and the server is started
- **Check**: Go to Local Server tab and click "Start Server"

**Problem**: "API test failed"
- **Solution**: Ensure a model is loaded in LM Studio
- **Check**: Load a model in the Models tab

**Problem**: "Model not found"
- **Solution**: Download and load the required model
- **Check**: Search for models in the Search tab

#### Ollama Issues

**Problem**: "Cannot connect to Ollama"
- **Solution**: Start the Ollama service
- **Command**: `ollama serve`

**Problem**: "Model not found"
- **Solution**: Pull the required model
- **Command**: `ollama pull llama2`

**Problem**: "Permission denied"
- **Solution**: Run as administrator or check file permissions
- **Check**: Ensure Ollama has write access to its directory

### Performance Optimization

#### LM Studio
- Use quantized models (4-bit, 8-bit) for better performance
- Adjust context length based on your needs
- Close other applications to free up memory

#### Ollama
- Use smaller models for faster responses
- Adjust the number of layers loaded
- Monitor system resources

### Memory Requirements

#### Minimum Requirements
- **RAM**: 8GB (for 7B models)
- **Storage**: 10GB free space
- **GPU**: Optional but recommended

#### Recommended Requirements
- **RAM**: 16GB+ (for 13B models)
- **Storage**: 20GB+ free space
- **GPU**: 8GB+ VRAM for optimal performance

## Advanced Configuration

### Custom Model Paths

#### LM Studio
You can specify custom model paths in LM Studio settings.

#### Ollama
Create custom model configurations:
```bash
# Create a custom model file
cat > custom-model.modelfile << EOF
FROM llama2
PARAMETER temperature 0.7
PARAMETER top_p 0.9
SYSTEM You are a helpful AI assistant.
EOF

# Create the model
ollama create custom-model -f custom-model.modelfile
```

### Environment Variables

Additional configuration options:

```env
# LLM Configuration
MAX_TOKENS=4000
TEMPERATURE=0.7

# Timeout settings
REQUEST_TIMEOUT=60

# Logging
LOG_LEVEL=info
```

## Integration with Workflow

The local LLM providers integrate seamlessly with the existing Spec-Bot workflow:

1. **Automatic Provider Selection**: The system automatically chooses the best available provider
2. **Fallback Mechanism**: If one provider fails, it falls back to others
3. **Consistent API**: Same interface regardless of the provider used
4. **Error Handling**: Robust error handling for local provider issues

## Monitoring and Logs

### Backend Logs
Check the backend logs for LLM-related information:
```bash
# View logs in real-time
tail -f backend/logs/app.log

# Check for LLM errors
grep "LLM" backend/logs/app.log
```

### Provider Status
Monitor provider status through the API:
```bash
curl http://localhost:8000/api/llm/health
```

## Security Considerations

### Local Operation
- All data stays on your local machine
- No data is sent to external services
- API keys are not required for local providers

### Network Security
- Local providers run on localhost only
- No external network access required
- Firewall rules can be configured for additional security

## Performance Benchmarks

### Response Times (approximate)
- **LM Studio**: 2-5 seconds for 7B models
- **Ollama**: 1-3 seconds for 7B models
- **Cloud APIs**: 1-2 seconds (depends on network)

### Quality Comparison
- **Local 7B models**: Good for most tasks
- **Local 13B models**: Comparable to cloud APIs
- **Cloud APIs**: Best quality but requires internet

## Support and Community

### Resources
- [LM Studio Documentation](https://lmstudio.ai/docs)
- [Ollama Documentation](https://ollama.ai/docs)
- [Spec-Bot Issues](https://github.com/your-repo/issues)

### Getting Help
1. Check the troubleshooting section above
2. Run the test scripts to identify issues
3. Check the logs for error messages
4. Open an issue with detailed information

## Future Enhancements

Planned improvements for local LLM support:
- Support for additional local providers (vLLM, text-generation-webui)
- Model performance optimization
- Advanced caching mechanisms
- GPU acceleration improvements
- Model fine-tuning capabilities 