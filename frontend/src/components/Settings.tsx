import React, { useState, useEffect } from 'react';
import { settingsApi, ApiError, checkBackendHealth } from '../services/api';
import type { ProviderStatus, ProviderHealthResponse } from '../services/api';
import ProviderHealthPanel from './ProviderHealthPanel';

/**
 * Settings configuration interface
 */
interface SettingsConfig {
  llm_provider: 'openai' | 'anthropic' | 'lmstudio' | 'ollama';
  model_name: string;
  openai_api_key: string;
  anthropic_api_key: string;
  enable_research: boolean;
  // Local LLM Configuration
  lmstudio_base_url: string;
  ollama_base_url: string;
  lmstudio_model: string;
  ollama_model: string;
  max_tokens: number;
  temperature: number;
}

/**
 * Settings modal props
 */
interface SettingsProps {
  isOpen: boolean;
  onClose: () => void;
}

/**
 * Settings modal component for LLM provider configuration and API key management
 * Provides secure localStorage persistence and configuration validation
 */
const Settings: React.FC<SettingsProps> = ({ isOpen, onClose }) => {
  // Settings state with defaults
  const [settings, setSettings] = useState<SettingsConfig>({
    llm_provider: 'openai',
    model_name: 'gpt-4.1',
    openai_api_key: '',
    anthropic_api_key: '',
    enable_research: false,
    // Local LLM Configuration
    lmstudio_base_url: 'http://localhost:1234',
    ollama_base_url: 'http://localhost:11434',
    lmstudio_model: 'local-model',
    ollama_model: 'llama2',
    max_tokens: 4000,
    temperature: 0.7,
  });

  // UI state
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [success, setSuccess] = useState<string | null>(null);
  const [showApiKeys, setShowApiKeys] = useState(false);
  const [activeTab, setActiveTab] = useState<'providers' | 'configuration' | 'health'>('providers');
  
  // Provider status state
  const [providerStatus, setProviderStatus] = useState<Record<string, ProviderStatus>>({});
  const [healthStatus, setHealthStatus] = useState<ProviderHealthResponse | null>(null);
  const [availableModels, setAvailableModels] = useState<Record<string, string[]>>({});
  const [isCheckingStatus, setIsCheckingStatus] = useState(false);

  /**
   * Load settings from localStorage on component mount
   */
  useEffect(() => {
    const savedSettings = localStorage.getItem('spec-bot-settings');
    if (savedSettings) {
      try {
        const parsed = JSON.parse(savedSettings);
        setSettings(prevSettings => ({ ...prevSettings, ...parsed }));
      } catch (error) {
        console.warn('Failed to parse saved settings:', error);
      }
    }

    // Load local LLM settings from backend with retry logic
    const loadLocalLLMSettings = async (retryCount = 0) => {
      try {
        // Check if backend is healthy first
        const isHealthy = await checkBackendHealth();
        if (!isHealthy) {
          console.warn('Backend is not healthy, skipping local LLM settings load');
          return;
        }

        const localSettings = await settingsApi.getLocalLLMSettings();
        setSettings(prevSettings => ({
          ...prevSettings,
          lmstudio_base_url: localSettings.lmstudio.base_url,
          ollama_base_url: localSettings.ollama.base_url,
          lmstudio_model: localSettings.default_model,
          ollama_model: localSettings.default_model,
          max_tokens: localSettings.max_tokens,
          temperature: localSettings.temperature,
        }));
      } catch (error) {
        console.warn('Failed to load local LLM settings:', error);
        
        // Retry up to 3 times with exponential backoff
        if (retryCount < 3) {
          const delay = Math.pow(2, retryCount) * 1000; // 1s, 2s, 4s
          setTimeout(() => {
            loadLocalLLMSettings(retryCount + 1);
          }, delay);
        }
      }
    };

    // Add a small delay before loading settings to ensure backend is ready
    const timer = setTimeout(() => {
      loadLocalLLMSettings();
    }, 1000);

    return () => clearTimeout(timer);
  }, []);

  /**
   * Check provider status when settings change
   */
  useEffect(() => {
    if (isOpen) {
      checkProviderStatus();
    }
  }, [isOpen, settings.lmstudio_base_url, settings.ollama_base_url]);

  /**
   * Check provider status and health
   */
  const checkProviderStatus = async () => {
    setIsCheckingStatus(true);
    try {
      // Check if backend is healthy first
      const isHealthy = await checkBackendHealth();
      if (!isHealthy) {
        console.warn('Backend is not healthy, setting default provider status');
        setProviderStatus({
          openai: { provider: 'openai', available: false, models: [], error: 'Backend unavailable' },
          anthropic: { provider: 'anthropic', available: false, models: [], error: 'Backend unavailable' },
          lmstudio: { provider: 'lmstudio', available: false, models: [], error: 'Backend unavailable' },
          ollama: { provider: 'ollama', available: false, models: [], error: 'Backend unavailable' }
        });
        return;
      }

      // Get provider status
      const statusResponse = await settingsApi.getProviderStatus();
      setProviderStatus(statusResponse.providers);

      // Get health status
      const healthResponse = await settingsApi.getProviderHealth();
      setHealthStatus(healthResponse);

      // Get available models for local providers
      const models: Record<string, string[]> = {};
      if (statusResponse.providers.lmstudio?.available) {
        try {
          const lmstudioModels = await settingsApi.getProviderModels('lmstudio');
          models.lmstudio = lmstudioModels.models;
        } catch (error) {
          console.warn('Failed to get LM Studio models:', error);
        }
      }
      if (statusResponse.providers.ollama?.available) {
        try {
          const ollamaModels = await settingsApi.getProviderModels('ollama');
          models.ollama = ollamaModels.models;
        } catch (error) {
          console.warn('Failed to get Ollama models:', error);
        }
      }
      setAvailableModels(models);

    } catch (error) {
      console.warn('Failed to check provider status:', error);
      // Set default status for providers if we can't get the real status
      setProviderStatus({
        openai: { provider: 'openai', available: false, models: [], error: 'Connection failed' },
        anthropic: { provider: 'anthropic', available: false, models: [], error: 'Connection failed' },
        lmstudio: { provider: 'lmstudio', available: false, models: [], error: 'Connection failed' },
        ollama: { provider: 'ollama', available: false, models: [], error: 'Connection failed' }
      });
    } finally {
      setIsCheckingStatus(false);
    }
  };

  /**
   * Get status indicator for a provider
   */
  const getProviderStatusIndicator = (provider: string) => {
    const status = providerStatus[provider];
    if (!status) return { color: 'gray', text: 'Unknown', icon: '❓' };
    
    if (status.available) {
      return { color: 'green', text: 'Available', icon: '✅' };
    } else {
      return { color: 'red', text: 'Unavailable', icon: '❌' };
    }
  };

  /**
   * Save settings to localStorage
   */
  const saveToLocalStorage = (newSettings: SettingsConfig) => {
    localStorage.setItem('spec-bot-settings', JSON.stringify(newSettings));
  };

  /**
   * Handle settings form submission
   */
  const handleSave = async () => {
    setIsLoading(true);
    setError(null);
    setSuccess(null);

    try {
      // Handle local LLM providers
      if (settings.llm_provider === 'lmstudio' || settings.llm_provider === 'ollama') {
        // Save local LLM settings
        await settingsApi.updateLocalLLMSettings({
          provider: settings.llm_provider,
          base_url: settings.llm_provider === 'lmstudio' ? settings.lmstudio_base_url : settings.ollama_base_url,
          model_name: settings.llm_provider === 'lmstudio' ? settings.lmstudio_model : settings.ollama_model,
          max_tokens: settings.max_tokens,
          temperature: settings.temperature,
        });

        // Save general settings
        await settingsApi.updateSettings({
          provider: settings.llm_provider,
          model_name: settings.llm_provider === 'lmstudio' ? settings.lmstudio_model : settings.ollama_model,
        });
      } else {
        // Handle cloud providers (OpenAI, Anthropic)
        // Validate required API key based on selected provider
        const requiredKey = settings.llm_provider === 'openai' ? settings.openai_api_key : settings.anthropic_api_key;
        if (!requiredKey.trim()) {
          setError(`${settings.llm_provider === 'openai' ? 'OpenAI' : 'Anthropic'} API key is required`);
          setIsLoading(false);
          return;
        }

        // Get the appropriate API key based on selected provider
        const apiKey = settings.llm_provider === 'openai' 
          ? settings.openai_api_key 
          : settings.anthropic_api_key;

        // Save to backend
        await settingsApi.updateSettings({
          provider: settings.llm_provider,
          model_name: settings.model_name,
          api_key: apiKey || undefined,
        });
      }

      // Save to localStorage
      saveToLocalStorage(settings);
      
      setSuccess('Settings saved successfully!');
      
      // Refresh provider status
      await checkProviderStatus();
      
      // Auto-close after success
      setTimeout(() => {
        onClose();
      }, 1500);
    } catch (error) {
      if (error instanceof ApiError) {
        setError(`Failed to save settings: ${error.message}`);
      } else {
        setError('Failed to save settings. Please try again.');
      }
    } finally {
      setIsLoading(false);
    }
  };

  /**
   * Handle input changes
   */
  const handleInputChange = (field: keyof SettingsConfig, value: string | boolean | number) => {
    setSettings(prev => ({ ...prev, [field]: value }));
    setError(null);
    setSuccess(null);
  };

  /**
   * Clear API key for security
   */
  const clearApiKey = (provider: 'openai' | 'anthropic') => {
    const field = `${provider}_api_key` as keyof SettingsConfig;
    handleInputChange(field, '');
  };

  /**
   * Test API connection
   */
  const testConnection = async () => {
    setIsLoading(true);
    setError(null);
    
    try {
      if (settings.llm_provider === 'lmstudio' || settings.llm_provider === 'ollama') {
        // Test local LLM connection
        const modelName = settings.llm_provider === 'lmstudio' ? settings.lmstudio_model : settings.ollama_model;
        const result = await settingsApi.testProvider(settings.llm_provider, modelName);
        
        if (result.success) {
          setSuccess(`${settings.llm_provider === 'lmstudio' ? 'LM Studio' : 'Ollama'} connection test successful! Response: ${result.response}`);
        } else {
          setError(`${settings.llm_provider === 'lmstudio' ? 'LM Studio' : 'Ollama'} connection test failed`);
        }
      } else {
        // Test cloud provider connection
        const apiKey = settings.llm_provider === 'openai' 
          ? settings.openai_api_key 
          : settings.anthropic_api_key;

        if (!apiKey) {
          setError(`${settings.llm_provider === 'openai' ? 'OpenAI' : 'Anthropic'} API key is required for testing`);
          setIsLoading(false);
          return;
        }

        const result = await settingsApi.testProvider(settings.llm_provider, settings.model_name, apiKey);
        
        if (result.success) {
          setSuccess('Connection test successful! Response: ' + result.response);
        } else {
          setError('Connection test failed');
        }
      }
    } catch (error) {
      if (error instanceof ApiError) {
        setError(`Connection test failed: ${error.message}`);
      } else {
        setError('Connection test failed. Please check your configuration.');
      }
    } finally {
      setIsLoading(false);
    }
  };

  // Don't render if modal is closed
  if (!isOpen) return null;

  return (
    <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
      <div className="bg-white rounded-lg shadow-xl max-w-2xl w-full mx-4 max-h-[90vh] overflow-y-auto">
        {/* Header */}
        <div className="px-6 py-4 border-b border-gray-200">
          <div className="flex items-center justify-between">
            <h2 className="text-lg font-semibold text-gray-900">Settings</h2>
            <div className="flex items-center space-x-2">
              <button
                onClick={checkProviderStatus}
                disabled={isCheckingStatus}
                className="px-3 py-1 text-sm text-blue-600 hover:text-blue-500 disabled:opacity-50"
              >
                {isCheckingStatus ? 'Checking...' : 'Refresh Status'}
              </button>
              <button
                onClick={onClose}
                className="text-gray-400 hover:text-gray-600 transition-colors"
              >
                <svg className="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
                </svg>
              </button>
            </div>
          </div>
        </div>

        {/* Content */}
        <div className="px-6 py-4">
          {/* Tab Navigation */}
          <div className="border-b border-gray-200 mb-6">
            <nav className="-mb-px flex space-x-8">
              <button
                onClick={() => setActiveTab('providers')}
                className={`py-2 px-1 border-b-2 font-medium text-sm ${
                  activeTab === 'providers'
                    ? 'border-blue-500 text-blue-600'
                    : 'border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300'
                }`}
              >
                Providers
              </button>
              <button
                onClick={() => setActiveTab('configuration')}
                className={`py-2 px-1 border-b-2 font-medium text-sm ${
                  activeTab === 'configuration'
                    ? 'border-blue-500 text-blue-600'
                    : 'border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300'
                }`}
              >
                Configuration
              </button>
              <button
                onClick={() => setActiveTab('health')}
                className={`py-2 px-1 border-b-2 font-medium text-sm ${
                  activeTab === 'health'
                    ? 'border-blue-500 text-blue-600'
                    : 'border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300'
                }`}
              >
                Health & Status
              </button>
            </nav>
          </div>

          {/* Tab Content */}
          {activeTab === 'providers' && (
            <div className="space-y-6">
              {/* Provider Status Overview */}
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-3">
                  Provider Status
                </label>
                <div className="grid grid-cols-2 gap-3">
                  {['openai', 'anthropic', 'lmstudio', 'ollama'].map(provider => {
                    const status = getProviderStatusIndicator(provider);
                    return (
                      <div
                        key={provider}
                        className={`p-3 border rounded-lg text-center transition-colors ${
                          settings.llm_provider === provider
                            ? 'border-blue-500 bg-blue-50 text-blue-700'
                            : 'border-gray-300 text-gray-700'
                        }`}
                      >
                        <div className="flex items-center justify-center space-x-2">
                          <span className="text-lg">{status.icon}</span>
                          <div>
                            <div className="font-medium capitalize">{provider}</div>
                            <div className={`text-xs ${status.color === 'green' ? 'text-green-600' : status.color === 'red' ? 'text-red-600' : 'text-gray-500'}`}>
                              {status.text}
                            </div>
                          </div>
                        </div>
                        {providerStatus[provider]?.error && (
                          <div className="text-xs text-red-500 mt-1 truncate" title={providerStatus[provider].error}>
                            {providerStatus[provider].error}
                          </div>
                        )}
                      </div>
                    );
                  })}
                </div>
              </div>

              {/* LLM Provider Selection */}
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-3">
                  LLM Provider
                </label>
                <div className="grid grid-cols-2 gap-3">
                  <button
                    onClick={() => {
                      handleInputChange('llm_provider', 'openai');
                      handleInputChange('model_name', 'gpt-4.1');
                    }}
                    className={`p-3 border rounded-lg text-center transition-colors ${
                      settings.llm_provider === 'openai'
                        ? 'border-blue-500 bg-blue-50 text-blue-700'
                        : 'border-gray-300 text-gray-700 hover:border-gray-400'
                    }`}
                  >
                    <div className="font-medium">OpenAI</div>
                    <div className="text-xs text-gray-500">GPT-4.1</div>
                  </button>
                  <button
                    onClick={() => {
                      handleInputChange('llm_provider', 'anthropic');
                      handleInputChange('model_name', 'claude-3.5-sonnet');
                    }}
                    className={`p-3 border rounded-lg text-center transition-colors ${
                      settings.llm_provider === 'anthropic'
                        ? 'border-blue-500 bg-blue-50 text-blue-700'
                        : 'border-gray-300 text-gray-700 hover:border-gray-400'
                    }`}
                  >
                    <div className="font-medium">Anthropic</div>
                    <div className="text-xs text-gray-500">Claude 3.5</div>
                  </button>
                  <button
                    onClick={() => {
                      handleInputChange('llm_provider', 'lmstudio');
                      handleInputChange('model_name', settings.lmstudio_model);
                    }}
                    className={`p-3 border rounded-lg text-center transition-colors ${
                      settings.llm_provider === 'lmstudio'
                        ? 'border-green-500 bg-green-50 text-green-700'
                        : 'border-gray-300 text-gray-700 hover:border-gray-400'
                    }`}
                  >
                    <div className="font-medium">LM Studio</div>
                    <div className="text-xs text-gray-500">Local</div>
                  </button>
                  <button
                    onClick={() => {
                      handleInputChange('llm_provider', 'ollama');
                      handleInputChange('model_name', settings.ollama_model);
                    }}
                    className={`p-3 border rounded-lg text-center transition-colors ${
                      settings.llm_provider === 'ollama'
                        ? 'border-green-500 bg-green-50 text-green-700'
                        : 'border-gray-300 text-gray-700 hover:border-gray-400'
                    }`}
                  >
                    <div className="font-medium">Ollama</div>
                    <div className="text-xs text-gray-500">Local</div>
                  </button>
                </div>
              </div>
            </div>
          )}

          {activeTab === 'configuration' && (
            <div className="space-y-6">
              {/* Model Selection */}
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  Model
                </label>
                {settings.llm_provider === 'openai' ? (
                  <select
                    value={settings.model_name}
                    onChange={(e) => handleInputChange('model_name', e.target.value)}
                    className="w-full px-3 py-2 border border-gray-300 rounded-md text-sm focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                  >
                    <option value="gpt-4.1">GPT-4.1 (Latest)</option>
                    <option value="gpt-4o">GPT-4o</option>
                    <option value="gpt-4">GPT-4</option>
                  </select>
                ) : settings.llm_provider === 'anthropic' ? (
                  <select
                    value={settings.model_name}
                    onChange={(e) => handleInputChange('model_name', e.target.value)}
                    className="w-full px-3 py-2 border border-gray-300 rounded-md text-sm focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                  >
                    <option value="claude-3.5-sonnet">Claude 3.5 Sonnet</option>
                    <option value="claude-3-opus">Claude 3 Opus</option>
                    <option value="claude-3-haiku">Claude 3 Haiku</option>
                  </select>
                ) : settings.llm_provider === 'lmstudio' ? (
                  <div className="space-y-2">
                    <input
                      type="text"
                      value={settings.lmstudio_model}
                      onChange={(e) => {
                        handleInputChange('lmstudio_model', e.target.value);
                        handleInputChange('model_name', e.target.value);
                      }}
                      placeholder="Enter model name (e.g., local-model)"
                      className="w-full px-3 py-2 border border-gray-300 rounded-md text-sm focus:outline-none focus:ring-2 focus:ring-green-500 focus:border-transparent"
                    />
                    {availableModels.lmstudio && availableModels.lmstudio.length > 0 && (
                      <div className="text-xs text-gray-600">
                        Available models: {availableModels.lmstudio.join(', ')}
                      </div>
                    )}
                  </div>
                ) : settings.llm_provider === 'ollama' ? (
                  <div className="space-y-2">
                    <input
                      type="text"
                      value={settings.ollama_model}
                      onChange={(e) => {
                        handleInputChange('ollama_model', e.target.value);
                        handleInputChange('model_name', e.target.value);
                      }}
                      placeholder="Enter model name (e.g., llama2)"
                      className="w-full px-3 py-2 border border-gray-300 rounded-md text-sm focus:outline-none focus:ring-2 focus:ring-green-500 focus:border-transparent"
                    />
                    {availableModels.ollama && availableModels.ollama.length > 0 && (
                      <div className="text-xs text-gray-600">
                        Available models: {availableModels.ollama.join(', ')}
                      </div>
                    )}
                  </div>
                ) : null}
              </div>

              {/* API Keys Section */}
              <div>
                <div className="flex items-center justify-between mb-2">
                  <label className="block text-sm font-medium text-gray-700">
                    API Keys
                  </label>
                  <button
                    onClick={() => setShowApiKeys(!showApiKeys)}
                    className="text-sm text-blue-600 hover:text-blue-500"
                  >
                    {showApiKeys ? 'Hide' : 'Show'} Keys
                  </button>
                </div>
                
                {/* API Key Explanation */}
                <div className="mb-4 p-3 bg-blue-50 border border-blue-200 rounded-md">
                  <p className="text-xs text-blue-700">
                    <strong>How API keys work:</strong> If you have keys in your .env file, they're used as defaults. 
                    Adding keys here will override the .env keys for your personal use.
                  </p>
                </div>

                {/* OpenAI API Key */}
                <div className="mb-4">
                  <label className="block text-xs font-medium text-gray-600 mb-1">
                    OpenAI API Key
                  </label>
                  <div className="relative">
                    <input
                      type={showApiKeys ? 'text' : 'password'}
                      value={settings.openai_api_key}
                      onChange={(e) => handleInputChange('openai_api_key', e.target.value)}
                      placeholder="sk-..."
                      className="w-full px-3 py-2 border border-gray-300 rounded-md text-sm focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                    />
                    {settings.openai_api_key && (
                      <button
                        onClick={() => clearApiKey('openai')}
                        className="absolute right-2 top-2 text-gray-400 hover:text-gray-600"
                      >
                        <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
                        </svg>
                      </button>
                    )}
                  </div>
                </div>

                {/* Anthropic API Key */}
                <div className="mb-4">
                  <label className="block text-xs font-medium text-gray-600 mb-1">
                    Anthropic API Key
                  </label>
                  <div className="relative">
                    <input
                      type={showApiKeys ? 'text' : 'password'}
                      value={settings.anthropic_api_key}
                      onChange={(e) => handleInputChange('anthropic_api_key', e.target.value)}
                      placeholder="sk-ant-..."
                      className="w-full px-3 py-2 border border-gray-300 rounded-md text-sm focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                    />
                    {settings.anthropic_api_key && (
                      <button
                        onClick={() => clearApiKey('anthropic')}
                        className="absolute right-2 top-2 text-gray-400 hover:text-gray-600"
                      >
                        <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
                        </svg>
                      </button>
                    )}
                  </div>
                </div>
              </div>

              {/* Local LLM Configuration */}
              {(settings.llm_provider === 'lmstudio' || settings.llm_provider === 'ollama') && (
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-3">
                    Local LLM Configuration
                  </label>
                  
                  {/* Base URL Configuration */}
                  <div className="mb-4">
                    <label className="block text-xs font-medium text-gray-600 mb-1">
                      {settings.llm_provider === 'lmstudio' ? 'LM Studio' : 'Ollama'} Base URL
                    </label>
                    <input
                      type="url"
                      value={settings.llm_provider === 'lmstudio' ? settings.lmstudio_base_url : settings.ollama_base_url}
                      onChange={(e) => {
                        if (settings.llm_provider === 'lmstudio') {
                          handleInputChange('lmstudio_base_url', e.target.value);
                        } else {
                          handleInputChange('ollama_base_url', e.target.value);
                        }
                      }}
                      placeholder={settings.llm_provider === 'lmstudio' ? 'http://localhost:1234' : 'http://localhost:11434'}
                      className="w-full px-3 py-2 border border-gray-300 rounded-md text-sm focus:outline-none focus:ring-2 focus:ring-green-500 focus:border-transparent"
                    />
                  </div>

                  {/* Model Parameters */}
                  <div className="grid grid-cols-2 gap-4">
                    <div>
                      <label className="block text-xs font-medium text-gray-600 mb-1">
                        Max Tokens
                      </label>
                      <input
                        type="number"
                        value={settings.max_tokens}
                        onChange={(e) => handleInputChange('max_tokens', parseInt(e.target.value) || 4000)}
                        min="1"
                        max="8000"
                        className="w-full px-3 py-2 border border-gray-300 rounded-md text-sm focus:outline-none focus:ring-2 focus:ring-green-500 focus:border-transparent"
                      />
                    </div>
                    <div>
                      <label className="block text-xs font-medium text-gray-600 mb-1">
                        Temperature
                      </label>
                      <input
                        type="number"
                        value={settings.temperature}
                        onChange={(e) => handleInputChange('temperature', parseFloat(e.target.value) || 0.7)}
                        min="0"
                        max="2"
                        step="0.1"
                        className="w-full px-3 py-2 border border-gray-300 rounded-md text-sm focus:outline-none focus:ring-2 focus:ring-green-500 focus:border-transparent"
                      />
                    </div>
                  </div>

                  {/* Local LLM Info */}
                  <div className="mt-4 p-3 bg-green-50 border border-green-200 rounded-md">
                    <p className="text-xs text-green-700">
                      <strong>Local LLM Setup:</strong> Make sure {settings.llm_provider === 'lmstudio' ? 'LM Studio' : 'Ollama'} is running on the specified URL. 
                      {settings.llm_provider === 'lmstudio' ? ' LM Studio typically runs on http://localhost:1234' : ' Ollama typically runs on http://localhost:11434'}.
                    </p>
                  </div>
                </div>
              )}

              {/* Additional Options */}
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-3">
                  Additional Options
                </label>
                <div className="flex items-center">
                  <input
                    type="checkbox"
                    id="enable-research"
                    checked={settings.enable_research}
                    onChange={(e) => handleInputChange('enable_research', e.target.checked)}
                    className="h-4 w-4 text-blue-600 focus:ring-blue-500 border-gray-300 rounded"
                  />
                  <label htmlFor="enable-research" className="ml-2 block text-sm text-gray-700">
                    Enable web research (coming soon)
                  </label>
                </div>
              </div>
            </div>
          )}

          {activeTab === 'health' && (
            <div className="space-y-6">
              <ProviderHealthPanel
                providerStatus={providerStatus}
                healthStatus={healthStatus}
                onRefresh={checkProviderStatus}
                isRefreshing={isCheckingStatus}
              />
            </div>
          )}

          {/* Status Messages */}
          {error && (
            <div className="p-3 bg-red-50 border border-red-200 rounded-md">
              <p className="text-sm text-red-600">{error}</p>
            </div>
          )}
          
          {success && (
            <div className="p-3 bg-green-50 border border-green-200 rounded-md">
              <p className="text-sm text-green-600">{success}</p>
            </div>
          )}
        </div>

        {/* Footer */}
        <div className="px-6 py-4 border-t border-gray-200 flex justify-between">
          <button
            onClick={testConnection}
            disabled={isLoading}
            className="px-4 py-2 text-sm text-blue-600 hover:text-blue-500 disabled:opacity-50"
          >
            Test Connection
          </button>
          
          <div className="space-x-3">
            <button
              onClick={onClose}
              className="px-4 py-2 text-sm text-gray-600 hover:text-gray-800"
            >
              Cancel
            </button>
            <button
              onClick={handleSave}
              disabled={isLoading}
              className="px-4 py-2 bg-blue-600 text-white text-sm rounded-md hover:bg-blue-700 disabled:opacity-50 disabled:cursor-not-allowed"
            >
              {isLoading ? 'Saving...' : 'Save Settings'}
            </button>
          </div>
        </div>
      </div>
    </div>
  );
};

export default Settings; 