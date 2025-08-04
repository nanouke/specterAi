import React from 'react';
import type { ProviderStatus, ProviderHealthResponse } from '../services/api';

interface ProviderHealthPanelProps {
  providerStatus: Record<string, ProviderStatus>;
  healthStatus: ProviderHealthResponse | null;
  onRefresh: () => void;
  isRefreshing: boolean;
}

const ProviderHealthPanel: React.FC<ProviderHealthPanelProps> = ({
  providerStatus,
  healthStatus,
  onRefresh,
  isRefreshing
}) => {
  const getStatusColor = (status: string) => {
    switch (status) {
      case 'healthy':
        return 'text-green-600 bg-green-50 border-green-200';
      case 'unhealthy':
        return 'text-red-600 bg-red-50 border-red-200';
      case 'degraded':
        return 'text-yellow-600 bg-yellow-50 border-yellow-200';
      default:
        return 'text-gray-600 bg-gray-50 border-gray-200';
    }
  };

  const getStatusIcon = (status: string) => {
    switch (status) {
      case 'healthy':
        return '✅';
      case 'unhealthy':
        return '❌';
      case 'degraded':
        return '⚠️';
      default:
        return '❓';
    }
  };

  return (
    <div className="space-y-4">
      {/* Overall Health Status */}
      {healthStatus && (
        <div className="p-4 border rounded-lg">
          <div className="flex items-center justify-between mb-3">
            <h3 className="text-sm font-medium text-gray-700">Overall System Health</h3>
            <button
              onClick={onRefresh}
              disabled={isRefreshing}
              className="px-2 py-1 text-xs text-blue-600 hover:text-blue-500 disabled:opacity-50"
            >
              {isRefreshing ? 'Refreshing...' : 'Refresh'}
            </button>
          </div>
          
          <div className={`inline-flex items-center px-2 py-1 rounded-full text-xs font-medium border ${getStatusColor(healthStatus.overall_status)}`}>
            <span className="mr-1">{getStatusIcon(healthStatus.overall_status)}</span>
            {healthStatus.overall_status.charAt(0).toUpperCase() + healthStatus.overall_status.slice(1)}
          </div>
          
          {healthStatus.recommended_provider && (
            <div className="mt-2 text-xs text-gray-600">
              Recommended provider: <span className="font-medium">{healthStatus.recommended_provider}</span>
            </div>
          )}
          
          {healthStatus.errors.length > 0 && (
            <div className="mt-2">
              <div className="text-xs font-medium text-red-600 mb-1">Issues Found:</div>
              <ul className="text-xs text-red-600 space-y-1">
                {healthStatus.errors.map((error, index) => (
                  <li key={index} className="flex items-start">
                    <span className="mr-1">•</span>
                    <span>{error}</span>
                  </li>
                ))}
              </ul>
            </div>
          )}
        </div>
      )}

      {/* Individual Provider Details */}
      <div className="space-y-3">
        <h3 className="text-sm font-medium text-gray-700">Provider Details</h3>
        
        {Object.entries(providerStatus).map(([provider, status]) => (
          <div key={provider} className="p-3 border rounded-lg">
            <div className="flex items-center justify-between mb-2">
              <div className="flex items-center space-x-2">
                <span className="text-lg">{status.available ? '✅' : '❌'}</span>
                <span className="font-medium capitalize">{provider}</span>
                <span className={`px-2 py-0.5 rounded-full text-xs font-medium ${
                  status.available ? 'bg-green-100 text-green-800' : 'bg-red-100 text-red-800'
                }`}>
                  {status.available ? 'Available' : 'Unavailable'}
                </span>
              </div>
            </div>
            
            {status.base_url && (
              <div className="text-xs text-gray-600 mb-1">
                URL: <span className="font-mono">{status.base_url}</span>
              </div>
            )}
            
            {status.models && status.models.length > 0 && (
              <div className="text-xs text-gray-600 mb-1">
                Models: <span className="font-medium">{status.models.length}</span>
                {status.models.length <= 5 ? (
                  <span className="ml-1">({status.models.join(', ')})</span>
                ) : (
                  <span className="ml-1">({status.models.slice(0, 3).join(', ')}...)</span>
                )}
              </div>
            )}
            
            {status.error && (
              <div className="text-xs text-red-600 bg-red-50 p-2 rounded border border-red-200">
                <div className="font-medium mb-1">Error:</div>
                <div>{status.error}</div>
              </div>
            )}
          </div>
        ))}
      </div>

      {/* Local LLM Setup Instructions */}
      <div className="p-4 bg-blue-50 border border-blue-200 rounded-lg">
        <h3 className="text-sm font-medium text-blue-800 mb-2">Local LLM Setup</h3>
        <div className="text-xs text-blue-700 space-y-2">
          <div>
            <strong>LM Studio:</strong>
            <ul className="ml-4 mt-1 space-y-1">
              <li>• Download and install LM Studio from <a href="https://lmstudio.ai" target="_blank" rel="noopener noreferrer" className="underline">lmstudio.ai</a></li>
              <li>• Load a model and start the local server</li>
              <li>• Default URL: <span className="font-mono">http://localhost:1234</span></li>
            </ul>
          </div>
          <div>
            <strong>Ollama:</strong>
            <ul className="ml-4 mt-1 space-y-1">
              <li>• Install Ollama from <a href="https://ollama.ai" target="_blank" rel="noopener noreferrer" className="underline">ollama.ai</a></li>
              <li>• Pull a model: <span className="font-mono">ollama pull llama2</span></li>
              <li>• Start Ollama service</li>
              <li>• Default URL: <span className="font-mono">http://localhost:11434</span></li>
            </ul>
          </div>
        </div>
      </div>
    </div>
  );
};

export default ProviderHealthPanel; 