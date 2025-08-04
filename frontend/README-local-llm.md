# Frontend Local LLM Implementation

This document describes the frontend implementation for local LLM support in Spec-Bot, including LM Studio and Ollama integration.

## Features

### 1. Provider Status Monitoring
- Real-time status indicators for all LLM providers (OpenAI, Anthropic, LM Studio, Ollama)
- Visual indicators showing availability and connection status
- Error reporting for failed connections
- Automatic status refresh capabilities

### 2. Enhanced Settings Interface
- Tabbed interface for better organization:
  - **Providers**: Provider selection and status overview
  - **Configuration**: Model selection, API keys, and local LLM settings
  - **Health & Status**: Detailed health monitoring and setup instructions

### 3. Local LLM Configuration
- **LM Studio Support**:
  - Base URL configuration (default: `http://localhost:1234`)
  - Model name input with available models display
  - Parameter tuning (max tokens, temperature)
  
- **Ollama Support**:
  - Base URL configuration (default: `http://localhost:11434`)
  - Model name input with available models display
  - Parameter tuning (max tokens, temperature)

### 4. Model Discovery
- Automatic detection of available models for local providers
- Display of available models to help users select the correct model name
- Real-time model availability checking

### 5. Connection Testing
- Test connection functionality for all providers
- Real-time feedback on connection success/failure
- Detailed error messages for troubleshooting

## Components

### Settings.tsx
Main settings component with tabbed interface for provider management.

**Key Features:**
- Provider selection with visual status indicators
- Model configuration for each provider
- API key management for cloud providers
- Local LLM configuration for LM Studio and Ollama
- Connection testing functionality

### ProviderHealthPanel.tsx
Dedicated component for displaying detailed provider health information.

**Key Features:**
- Overall system health status
- Individual provider status with detailed information
- Error reporting and troubleshooting
- Setup instructions for local LLM providers
- Refresh functionality for real-time status updates

### API Service (api.ts)
Enhanced API service with local LLM management endpoints.

**New Methods:**
- `getProviderStatus()`: Get status of all providers
- `getProviderModels(provider)`: Get available models for a provider
- `testProvider(provider, model, apiKey?)`: Test provider connection
- `getProviderHealth()`: Get comprehensive health status
- `switchProvider(provider, model, apiKey?)`: Switch between providers

## Usage

### Setting Up Local LLM Providers

1. **LM Studio Setup**:
   - Download and install LM Studio from [lmstudio.ai](https://lmstudio.ai)
   - Load a model and start the local server
   - Verify it's running on `http://localhost:1234`

2. **Ollama Setup**:
   - Install Ollama from [ollama.ai](https://ollama.ai)
   - Pull a model: `ollama pull llama2`
   - Start Ollama service
   - Verify it's running on `http://localhost:11434`

### Using the Settings Interface

1. **Open Settings**: Click the settings icon in the application
2. **Select Provider**: Choose between OpenAI, Anthropic, LM Studio, or Ollama
3. **Configure Settings**:
   - For cloud providers: Enter API keys and select models
   - For local providers: Configure base URLs and model names
4. **Test Connection**: Use the "Test Connection" button to verify setup
5. **Monitor Health**: Check the "Health & Status" tab for detailed information

### Provider Status Indicators

- **✅ Available**: Provider is connected and ready to use
- **❌ Unavailable**: Provider is not accessible (check setup)
- **❓ Unknown**: Status not yet determined

## API Integration

The frontend communicates with the backend through the following endpoints:

- `GET /api/llm/providers/status`: Get provider status
- `GET /api/llm/models/{provider}`: Get available models
- `POST /api/llm/providers/test`: Test provider connection
- `GET /api/llm/health`: Get health status
- `POST /api/spec/settings/local`: Update local LLM settings
- `GET /api/spec/settings/local`: Get local LLM settings

## Error Handling

The implementation includes comprehensive error handling:

- **Network Errors**: Displayed with clear messaging
- **Provider Errors**: Specific error messages for each provider
- **Configuration Errors**: Validation feedback for settings
- **Connection Timeouts**: Graceful handling of slow responses

## Development

### Adding New Providers

To add support for new local LLM providers:

1. Update the `LLMProvider` enum in `api.ts`
2. Add provider-specific configuration in `Settings.tsx`
3. Update the provider status checking logic
4. Add provider-specific setup instructions in `ProviderHealthPanel.tsx`

### Styling

The components use Tailwind CSS for styling with:
- Consistent color schemes for status indicators
- Responsive design for different screen sizes
- Accessible color contrasts
- Hover states and transitions

## Troubleshooting

### Common Issues

1. **Local Provider Not Available**:
   - Check if the service is running
   - Verify the base URL is correct
   - Check firewall settings

2. **Model Not Found**:
   - Verify the model name is correct
   - Check if the model is loaded in the local provider
   - Use the model discovery feature to see available models

3. **Connection Timeouts**:
   - Check network connectivity
   - Verify the local service is responding
   - Try refreshing the provider status

### Debug Information

The browser console provides detailed debug information for:
- API request/response logs
- Provider status updates
- Error details and stack traces

## Future Enhancements

- **Model Performance Metrics**: Display response times and performance data
- **Advanced Configuration**: More granular parameter control
- **Provider Comparison**: Side-by-side performance comparison
- **Automatic Fallback**: Automatic switching between providers
- **Model Recommendations**: AI-powered model suggestions based on use case 