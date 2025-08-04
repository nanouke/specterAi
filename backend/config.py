"""
Configuration management for Spec-Bot backend
Uses Pydantic settings to load and validate environment variables.
"""

from pydantic import BaseModel, Field
from pydantic_settings import BaseSettings
from typing import List, Optional
import os
from pathlib import Path


class Settings(BaseSettings):
    """Application configuration loaded from environment variables"""
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = False
        extra = "ignore"  # Ignore extra fields from environment
    
    # API Keys
    openai_api_key: Optional[str] = Field(None, env="OPENAI_API_KEY")
    anthropic_api_key: Optional[str] = Field(None, env="ANTHROPIC_API_KEY")
    tavily_api_key: Optional[str] = Field(None, env="TAVILY_API_KEY")
    
    # Application Settings
    environment: str = Field("development", env="ENVIRONMENT")
    log_level: str = Field("info", env="LOG_LEVEL")
    cors_origins: str = Field(
        "http://localhost:3000,http://localhost:5173", 
        env="CORS_ORIGINS"
    )
    
    # File Storage
    output_dir: str = Field(".specbot/specs", env="OUTPUT_DIR")
    backup_dir: str = Field(".specbot/backups", env="BACKUP_DIR")
    
    # LLM Configuration
    default_llm_provider: str = Field("lmstudio", env="DEFAULT_LLM_PROVIDER")
    default_model: str = Field("default", env="DEFAULT_MODEL")
    max_tokens: int = Field(4000, env="MAX_TOKENS")
    temperature: float = Field(0.7, env="TEMPERATURE")
    
    # Advanced LLM Configuration
    top_p: float = Field(1.0, env="TOP_P")
    frequency_penalty: float = Field(0.0, env="FREQUENCY_PENALTY")
    presence_penalty: float = Field(0.0, env="PRESENCE_PENALTY")
    stop_sequences: Optional[str] = Field(None, env="STOP_SEQUENCES")
    timeout_seconds: int = Field(60, env="TIMEOUT_SECONDS")
    retry_attempts: int = Field(3, env="RETRY_ATTEMPTS")
    retry_delay: float = Field(1.0, env="RETRY_DELAY")
    
    # Provider-specific configurations
    openai_max_tokens: Optional[int] = Field(None, env="OPENAI_MAX_TOKENS")
    openai_temperature: Optional[float] = Field(None, env="OPENAI_TEMPERATURE")
    anthropic_max_tokens: Optional[int] = Field(None, env="ANTHROPIC_MAX_TOKENS")
    anthropic_temperature: Optional[float] = Field(None, env="ANTHROPIC_TEMPERATURE")
    
    # Local LLM Configuration
    lmstudio_base_url: str = Field("http://localhost:1234", env="LMSTUDIO_BASE_URL")
    ollama_base_url: str = Field("http://localhost:11434", env="OLLAMA_BASE_URL")
    local_llm_provider: str = Field("lmstudio", env="LOCAL_LLM_PROVIDER")
    
    # Local LLM Advanced Configuration
    lmstudio_max_tokens: Optional[int] = Field(None, env="LMSTUDIO_MAX_TOKENS")
    lmstudio_temperature: Optional[float] = Field(None, env="LMSTUDIO_TEMPERATURE")
    ollama_max_tokens: Optional[int] = Field(None, env="OLLAMA_MAX_TOKENS")
    ollama_temperature: Optional[float] = Field(None, env="OLLAMA_TEMPERATURE")
    
    # Workflow Configuration
    approval_timeout: int = Field(3600, env="APPROVAL_TIMEOUT")  # 1 hour
    max_revision_attempts: int = Field(3, env="MAX_REVISION_ATTEMPTS")
    enable_research: bool = Field(True, env="ENABLE_RESEARCH")
    
    @property
    def cors_origins_list(self) -> List[str]:
        """Convert CORS origins string to list"""
        return [origin.strip() for origin in self.cors_origins.split(",")]
    
    def ensure_directories(self) -> None:
        """Create necessary directories if they don't exist"""
        Path(self.output_dir).mkdir(parents=True, exist_ok=True)
        Path(self.backup_dir).mkdir(parents=True, exist_ok=True)
    
    def validate_api_keys(self) -> dict:
        """Validate which API keys are available"""
        return {
            "openai": bool(self.openai_api_key),
            "anthropic": bool(self.anthropic_api_key),
            "tavily": bool(self.tavily_api_key and self.enable_research)
        }
    
    def get_provider_config(self, provider: str) -> dict:
        """Get provider-specific configuration"""
        base_config = {
            "max_tokens": self.max_tokens,
            "temperature": self.temperature,
            "top_p": self.top_p,
            "frequency_penalty": self.frequency_penalty,
            "presence_penalty": self.presence_penalty,
            "timeout_seconds": self.timeout_seconds,
            "retry_attempts": self.retry_attempts,
            "retry_delay": self.retry_delay
        }
        
        # Add provider-specific overrides
        if provider == "openai":
            if self.openai_max_tokens is not None:
                base_config["max_tokens"] = self.openai_max_tokens
            if self.openai_temperature is not None:
                base_config["temperature"] = self.openai_temperature
        elif provider == "anthropic":
            if self.anthropic_max_tokens is not None:
                base_config["max_tokens"] = self.anthropic_max_tokens
            if self.anthropic_temperature is not None:
                base_config["temperature"] = self.anthropic_temperature
        elif provider == "lmstudio":
            if self.lmstudio_max_tokens is not None:
                base_config["max_tokens"] = self.lmstudio_max_tokens
            if self.lmstudio_temperature is not None:
                base_config["temperature"] = self.lmstudio_temperature
        elif provider == "ollama":
            if self.ollama_max_tokens is not None:
                base_config["max_tokens"] = self.ollama_max_tokens
            if self.ollama_temperature is not None:
                base_config["temperature"] = self.ollama_temperature
        
        # Add stop sequences if configured
        if self.stop_sequences:
            base_config["stop"] = [seq.strip() for seq in self.stop_sequences.split(",")]
        
        return base_config
    
    def get_available_providers(self) -> List[str]:
        """Get list of available providers based on configuration"""
        providers = []
        
        if self.openai_api_key:
            providers.append("openai")
        if self.anthropic_api_key:
            providers.append("anthropic")
        
        # Local providers are always available if URLs are configured
        if self.lmstudio_base_url:
            providers.append("lmstudio")
        if self.ollama_base_url:
            providers.append("ollama")
        
        return providers


# Global settings instance
settings = Settings()

# Ensure required directories exist
settings.ensure_directories() 