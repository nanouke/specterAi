/**
 * API client service for communicating with the FastAPI backend
 * Provides type-safe methods for all workflow and file management operations
 */

// Base configuration
const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000';

// Type definitions for API responses - simplified for current backend compatibility
export interface PhaseResult {
  phase: 'requirements' | 'design' | 'tasks';
  content: string;
  generated_at?: string;
  approval_status?: 'pending' | 'approved' | 'rejected' | 'revision_requested';
  feedback?: string;
}

export interface SpecState {
  workflow_id?: string;
  id?: string; // For backward compatibility
  feature_name?: string;
  initial_description?: string;
  user_input?: string; // For backward compatibility
  current_phase?: 'requirements' | 'design' | 'tasks' | 'completed';
  pending_approval?: 'requirements' | 'design' | 'tasks' | null;
  is_active?: boolean;
  created_at?: string;
  updated_at?: string;
  requirements?: PhaseResult;
  design?: PhaseResult;
  tasks?: PhaseResult;
  llm_provider?: 'openai' | 'anthropic' | 'lmstudio' | 'ollama';
  model_name?: string;
  enable_research?: boolean;
  errors?: string[];
  
  // Current status field - handles both simple and complex responses
  status?: 'idle' | 'initializing' | 'generating_requirements' | 'awaiting_requirements_approval' | 
          'generating_design' | 'awaiting_design_approval' | 'generating_tasks' | 
          'awaiting_tasks_approval' | 'generating_final_documents' | 'completed' | 'error';
  message?: string;
}

export interface StartWorkflowRequest {
  feature_name: string;
  description: string;
  llm_provider?: 'openai' | 'anthropic' | 'lmstudio' | 'ollama';
  model_name?: string;
  enable_research?: boolean;
}

export interface ApprovalRequest {
  workflow_id: string;
  action: 'approve' | 'reject' | 'revise';
  feedback?: string;
}

export interface SettingsUpdateRequest {
  provider: 'openai' | 'anthropic' | 'lmstudio' | 'ollama';
  model_name: string;
  api_key?: string;
}

export interface LocalLLMConfig {
  provider: 'lmstudio' | 'ollama';
  base_url: string;
  model_name: string;
  max_tokens?: number;
  temperature?: number;
}

export interface LocalLLMSettings {
  lmstudio: {
    base_url: string;
    provider: 'lmstudio';
  };
  ollama: {
    base_url: string;
    provider: 'ollama';
  };
  default_provider: string;
  default_model: string;
  max_tokens: number;
  temperature: number;
}

export interface ProviderStatus {
  provider: string;
  available: boolean;
  models: string[];
  error?: string;
  base_url?: string;
}

export interface ProviderHealthResponse {
  overall_status: 'healthy' | 'degraded' | 'unhealthy';
  providers: Record<string, {
    status: 'healthy' | 'unhealthy';
    response_time?: string;
    model?: string;
    error?: string;
  }>;
  recommended_provider?: string;
  errors: string[];
}

// Custom error class for API errors
export class ApiError extends Error {
  public status: number;
  public statusText: string;

  constructor(status: number, statusText: string, message: string) {
    super(message);
    this.name = 'ApiError';
    this.status = status;
    this.statusText = statusText;
  }
}

/**
 * Generic API request function with error handling and retry logic
 */
async function apiRequest<T>(
  endpoint: string,
  options: RequestInit = {},
  retryCount = 0
): Promise<T> {
  const url = `${API_BASE_URL}${endpoint}`;
  
  const config: RequestInit = {
    headers: {
      'Content-Type': 'application/json',
      ...options.headers,
    },
    ...options,
  };

  try {
    const response = await fetch(url, config);
    
    if (!response.ok) {
      const errorText = await response.text();
      throw new ApiError(
        response.status,
        response.statusText,
        errorText || `HTTP ${response.status}: ${response.statusText}`
      );
    }

    // Handle empty responses
    const contentType = response.headers.get('content-type');
    if (contentType && contentType.includes('application/json')) {
      return await response.json();
    } else {
      return await response.text() as unknown as T;
    }
  } catch (error) {
    // Retry logic for network errors (not for HTTP errors)
    if (retryCount < 2 && error instanceof Error && error.message.includes('Network Error')) {
      console.warn(`Network error, retrying... (attempt ${retryCount + 1})`);
      await new Promise(resolve => setTimeout(resolve, 1000 * (retryCount + 1))); // 1s, 2s delay
      return apiRequest<T>(endpoint, options, retryCount + 1);
    }
    
    if (error instanceof ApiError) {
      throw error;
    }
    // Network or other errors
    throw new ApiError(0, 'Network Error', error instanceof Error ? error.message : 'Unknown error');
  }
}

/**
 * Workflow Management API
 */
export const workflowApi = {
  /**
   * Start a new specification workflow
   */
  async startWorkflow(request: StartWorkflowRequest): Promise<SpecState> {
    return apiRequest<SpecState>('/api/spec/start', {
      method: 'POST',
      body: JSON.stringify(request),
    });
  },

  /**
   * Get current workflow status
   */
  async getStatus(): Promise<SpecState> {
    return apiRequest<SpecState>('/api/spec/status');
  },

  /**
   * Submit approval or feedback for a workflow phase
   */
  async submitApproval(request: ApprovalRequest): Promise<SpecState> {
    return apiRequest<SpecState>('/api/spec/approve', {
      method: 'POST',
      body: JSON.stringify(request),
    });
  },

  /**
   * Reset the workflow to start over
   */
  async resetWorkflow(workflowId?: string): Promise<{ message: string }> {
    if (workflowId) {
      return apiRequest<{ message: string }>(`/api/spec/reset/${workflowId}`, {
        method: 'POST',
      });
    } else {
      // If no workflow ID provided, just return success (client-side reset)
      return Promise.resolve({ message: 'Workflow reset successfully' });
    }
  },

  async deleteWorkflow(workflowId: string): Promise<{ message: string }> {
    return apiRequest<{ message: string }>(`/api/spec/${workflowId}`, {
      method: 'DELETE',
    });
  },
};

/**
 * File Management API
 */
export const fileApi = {
  /**
   * Get all generated files
   */
  async getFiles(): Promise<{
    requirements_file?: string;
    design_file?: string;
    tasks_file?: string;
  }> {
    return apiRequest<any>('/api/files/files');
  },

  /**
   * Preview a specific phase document
   */
  async previewDocument(phase: 'requirements' | 'design' | 'tasks'): Promise<string> {
    return apiRequest<string>(`/api/files/preview/${phase}`);
  },
};

/**
 * Settings Management API
 */
export const settingsApi = {
  /**
   * Update application settings
   */
  async updateSettings(request: SettingsUpdateRequest): Promise<{ message: string }> {
    return apiRequest<{ message: string }>('/api/files/settings', {
      method: 'POST',
      body: JSON.stringify(request),
    });
  },

  /**
   * Get local LLM settings
   */
  async getLocalLLMSettings(): Promise<LocalLLMSettings> {
    return apiRequest<LocalLLMSettings>('/api/files/settings/local');
  },

  /**
   * Update local LLM settings
   */
  async updateLocalLLMSettings(request: LocalLLMConfig): Promise<{ message: string }> {
    return apiRequest<{ message: string }>('/api/files/settings/local', {
      method: 'POST',
      body: JSON.stringify(request),
    });
  },

  /**
   * Get all available providers and their status
   */
  async getProviderStatus(): Promise<{ providers: Record<string, ProviderStatus>; default_provider: string; local_provider: string }> {
    return apiRequest<{ providers: Record<string, ProviderStatus>; default_provider: string; local_provider: string }>('/api/llm/providers/status');
  },

  /**
   * Get available models for a specific provider
   */
  async getProviderModels(provider: string): Promise<{ provider: string; models: string[]; current_model: string }> {
    return apiRequest<{ provider: string; models: string[]; current_model: string }>(`/api/llm/models/${provider}`);
  },

  /**
   * Test a specific provider
   */
  async testProvider(provider: string, model: string, apiKey?: string): Promise<{ success: boolean; provider: string; model: string; response: string; usage?: any }> {
    return apiRequest<{ success: boolean; provider: string; model: string; response: string; usage?: any }>('/api/llm/providers/test', {
      method: 'POST',
      body: JSON.stringify({
        provider,
        model,
        api_key: apiKey
      }),
    });
  },

  /**
   * Get comprehensive health status of all providers
   */
  async getProviderHealth(): Promise<ProviderHealthResponse> {
    return apiRequest<ProviderHealthResponse>('/api/llm/health');
  },

  /**
   * Switch to a different provider
   */
  async switchProvider(provider: string, model: string, apiKey?: string): Promise<{ success: boolean; message: string; provider: string; model: string; test_response: string }> {
    return apiRequest<{ success: boolean; message: string; provider: string; model: string; test_response: string }>('/api/llm/switch-provider', {
      method: 'POST',
      body: JSON.stringify({
        provider,
        model,
        api_key: apiKey
      }),
    });
  },
};

/**
 * Utility function to check if the backend is reachable
 */
export async function checkBackendHealth(): Promise<boolean> {
  try {
    const response = await fetch(`${API_BASE_URL}/health`);
    return response.status === 200;
  } catch {
    return false;
  }
} 