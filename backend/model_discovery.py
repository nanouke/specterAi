"""
Model discovery and metadata system for Spec-Bot
Provides information about available models, their capabilities, and recommendations.
"""

from typing import Dict, List, Optional, Any
from dataclasses import dataclass
from enum import Enum
import json
from pathlib import Path


class ModelCapability(Enum):
    """Model capabilities"""
    TEXT_GENERATION = "text_generation"
    CODE_GENERATION = "code_generation"
    STRUCTURED_OUTPUT = "structured_output"
    REASONING = "reasoning"
    CREATIVITY = "creativity"
    MULTIMODAL = "multimodal"
    FUNCTION_CALLING = "function_calling"
    TOOL_USE = "tool_use"


class ModelSize(Enum):
    """Model size categories"""
    NANO = "nano"  # < 1B parameters
    SMALL = "small"  # 1B - 7B parameters
    MEDIUM = "medium"  # 7B - 30B parameters
    LARGE = "large"  # 30B - 100B parameters
    XLARGE = "xlarge"  # > 100B parameters


@dataclass
class ModelMetadata:
    """Metadata for a specific model"""
    name: str
    provider: str
    size: ModelSize
    capabilities: List[ModelCapability]
    context_window: int  # in tokens
    max_output_tokens: int
    estimated_cost_per_1k_tokens: float  # USD
    speed_rating: int  # 1-10 scale
    quality_rating: int  # 1-10 scale
    description: str
    best_for: List[str]
    limitations: List[str]
    release_date: Optional[str] = None
    is_local: bool = False
    requires_gpu: bool = False
    min_ram_gb: Optional[int] = None
    min_vram_gb: Optional[int] = None


class ModelDiscovery:
    """Model discovery and recommendation system"""
    
    def __init__(self):
        self.models: Dict[str, ModelMetadata] = {}
        self._load_model_metadata()
    
    def _load_model_metadata(self):
        """Load model metadata from built-in definitions"""
        # OpenAI Models
        self.models["gpt-4.1"] = ModelMetadata(
            name="gpt-4.1",
            provider="openai",
            size=ModelSize.XLARGE,
            capabilities=[
                ModelCapability.TEXT_GENERATION,
                ModelCapability.CODE_GENERATION,
                ModelCapability.STRUCTURED_OUTPUT,
                ModelCapability.REASONING,
                ModelCapability.CREATIVITY,
                ModelCapability.FUNCTION_CALLING,
                ModelCapability.TOOL_USE
            ],
            context_window=1_000_000,  # 1M tokens
            max_output_tokens=4096,
            estimated_cost_per_1k_tokens=0.03,  # Approximate
            speed_rating=8,
            quality_rating=10,
            description="OpenAI's latest flagship model with enhanced reasoning and coding capabilities",
            best_for=["Complex reasoning", "Code generation", "Creative writing", "Analysis"],
            limitations=["Cost", "API dependency"],
            release_date="2025-04"
        )
        
        self.models["gpt-4.1-mini"] = ModelMetadata(
            name="gpt-4.1-mini",
            provider="openai",
            size=ModelSize.LARGE,
            capabilities=[
                ModelCapability.TEXT_GENERATION,
                ModelCapability.CODE_GENERATION,
                ModelCapability.STRUCTURED_OUTPUT,
                ModelCapability.REASONING,
                ModelCapability.CREATIVITY
            ],
            context_window=1_000_000,
            max_output_tokens=4096,
            estimated_cost_per_1k_tokens=0.015,
            speed_rating=9,
            quality_rating=8,
            description="Faster, more efficient version of GPT-4.1",
            best_for=["General tasks", "Quick responses", "Cost-effective usage"],
            limitations=["Lower quality than full GPT-4.1"],
            release_date="2025-04"
        )
        
        self.models["gpt-4o"] = ModelMetadata(
            name="gpt-4o",
            provider="openai",
            size=ModelSize.XLARGE,
            capabilities=[
                ModelCapability.TEXT_GENERATION,
                ModelCapability.CODE_GENERATION,
                ModelCapability.STRUCTURED_OUTPUT,
                ModelCapability.REASONING,
                ModelCapability.CREATIVITY,
                ModelCapability.MULTIMODAL,
                ModelCapability.FUNCTION_CALLING,
                ModelCapability.TOOL_USE
            ],
            context_window=128_000,
            max_output_tokens=4096,
            estimated_cost_per_1k_tokens=0.005,
            speed_rating=9,
            quality_rating=9,
            description="GPT-4 Omni with multimodal capabilities",
            best_for=["Multimodal tasks", "General use", "Cost-effective high quality"],
            limitations=["Smaller context window than GPT-4.1"],
            release_date="2024-05"
        )
        
        # Anthropic Models
        self.models["claude-3-5-sonnet-20241022"] = ModelMetadata(
            name="claude-3-5-sonnet-20241022",
            provider="anthropic",
            size=ModelSize.XLARGE,
            capabilities=[
                ModelCapability.TEXT_GENERATION,
                ModelCapability.CODE_GENERATION,
                ModelCapability.STRUCTURED_OUTPUT,
                ModelCapability.REASONING,
                ModelCapability.CREATIVITY,
                ModelCapability.TOOL_USE
            ],
            context_window=200_000,
            max_output_tokens=4096,
            estimated_cost_per_1k_tokens=0.003,
            speed_rating=8,
            quality_rating=9,
            description="Anthropic's latest Claude model with enhanced reasoning",
            best_for=["Analysis", "Writing", "Reasoning", "Code generation"],
            limitations=["API dependency"],
            release_date="2024-10"
        )
        
        # Local Models (LM Studio)
        self.models["llama-3.1-8b"] = ModelMetadata(
            name="llama-3.1-8b",
            provider="lmstudio",
            size=ModelSize.SMALL,
            capabilities=[
                ModelCapability.TEXT_GENERATION,
                ModelCapability.CODE_GENERATION,
                ModelCapability.STRUCTURED_OUTPUT
            ],
            context_window=32_768,
            max_output_tokens=2048,
            estimated_cost_per_1k_tokens=0.0,  # Local
            speed_rating=7,
            quality_rating=6,
            description="Meta's Llama 3.1 8B model - good balance of speed and quality",
            best_for=["Local development", "Quick prototyping", "Cost-sensitive tasks"],
            limitations=["Lower quality than cloud models", "Limited context"],
            is_local=True,
            requires_gpu=False,
            min_ram_gb=8,
            release_date="2024-07"
        )
        
        self.models["llama-3.1-70b"] = ModelMetadata(
            name="llama-3.1-70b",
            provider="lmstudio",
            size=ModelSize.LARGE,
            capabilities=[
                ModelCapability.TEXT_GENERATION,
                ModelCapability.CODE_GENERATION,
                ModelCapability.STRUCTURED_OUTPUT,
                ModelCapability.REASONING
            ],
            context_window=32_768,
            max_output_tokens=2048,
            estimated_cost_per_1k_tokens=0.0,  # Local
            speed_rating=5,
            quality_rating=8,
            description="Meta's Llama 3.1 70B model - high quality local model",
            best_for=["High-quality local generation", "Complex reasoning"],
            limitations=["Requires significant hardware", "Slower than smaller models"],
            is_local=True,
            requires_gpu=True,
            min_ram_gb=32,
            min_vram_gb=16,
            release_date="2024-07"
        )
        
        # Ollama Models
        self.models["llama3.2:3b"] = ModelMetadata(
            name="llama3.2:3b",
            provider="ollama",
            size=ModelSize.SMALL,
            capabilities=[
                ModelCapability.TEXT_GENERATION,
                ModelCapability.CODE_GENERATION
            ],
            context_window=8_192,
            max_output_tokens=1024,
            estimated_cost_per_1k_tokens=0.0,  # Local
            speed_rating=9,
            quality_rating=5,
            description="Very fast 3B parameter model for quick tasks",
            best_for=["Quick responses", "Simple tasks", "Resource-constrained environments"],
            limitations=["Limited quality", "Small context window"],
            is_local=True,
            requires_gpu=False,
            min_ram_gb=4,
            release_date="2024-07"
        )
        
        self.models["llama3.2:70b"] = ModelMetadata(
            name="llama3.2:70b",
            provider="ollama",
            size=ModelSize.LARGE,
            capabilities=[
                ModelCapability.TEXT_GENERATION,
                ModelCapability.CODE_GENERATION,
                ModelCapability.STRUCTURED_OUTPUT,
                ModelCapability.REASONING
            ],
            context_window=32_768,
            max_output_tokens=2048,
            estimated_cost_per_1k_tokens=0.0,  # Local
            speed_rating=6,
            quality_rating=8,
            description="High-quality 70B parameter model via Ollama",
            best_for=["High-quality local generation", "Complex tasks"],
            limitations=["Requires significant hardware", "Slower inference"],
            is_local=True,
            requires_gpu=True,
            min_ram_gb=32,
            min_vram_gb=16,
            release_date="2024-07"
        )
    
    def get_model_metadata(self, model_name: str) -> Optional[ModelMetadata]:
        """Get metadata for a specific model"""
        return self.models.get(model_name)
    
    def get_models_by_provider(self, provider: str) -> List[ModelMetadata]:
        """Get all models for a specific provider"""
        return [model for model in self.models.values() if model.provider == provider]
    
    def get_models_by_capability(self, capability: ModelCapability) -> List[ModelMetadata]:
        """Get models that support a specific capability"""
        return [model for model in self.models.values() if capability in model.capabilities]
    
    def get_models_by_size(self, size: ModelSize) -> List[ModelMetadata]:
        """Get models of a specific size"""
        return [model for model in self.models.values() if model.size == size]
    
    def get_local_models(self) -> List[ModelMetadata]:
        """Get all local models"""
        return [model for model in self.models.values() if model.is_local]
    
    def get_cloud_models(self) -> List[ModelMetadata]:
        """Get all cloud models"""
        return [model for model in self.models.values() if not model.is_local]
    
    def recommend_models(
        self,
        use_case: str,
        budget_constraint: Optional[float] = None,
        speed_requirement: Optional[int] = None,
        quality_requirement: Optional[int] = None,
        local_only: bool = False,
        max_context: Optional[int] = None
    ) -> List[ModelMetadata]:
        """Recommend models based on criteria"""
        candidates = self.models.values()
        
        # Filter by local/cloud preference
        if local_only:
            candidates = [m for m in candidates if m.is_local]
        
        # Filter by budget
        if budget_constraint is not None:
            candidates = [m for m in candidates if m.estimated_cost_per_1k_tokens <= budget_constraint]
        
        # Filter by speed requirement
        if speed_requirement is not None:
            candidates = [m for m in candidates if m.speed_rating >= speed_requirement]
        
        # Filter by quality requirement
        if quality_requirement is not None:
            candidates = [m for m in candidates if m.quality_rating >= quality_requirement]
        
        # Filter by context window
        if max_context is not None:
            candidates = [m for m in candidates if m.context_window <= max_context]
        
        # Sort by quality rating (descending)
        candidates.sort(key=lambda m: m.quality_rating, reverse=True)
        
        return candidates[:5]  # Return top 5 recommendations
    
    def get_model_comparison(self, model_names: List[str]) -> Dict[str, Any]:
        """Compare multiple models"""
        comparison = {
            "models": {},
            "summary": {
                "fastest": None,
                "highest_quality": None,
                "most_cost_effective": None,
                "largest_context": None
            }
        }
        
        models = [self.models.get(name) for name in model_names if self.models.get(name)]
        
        if not models:
            return comparison
        
        # Add model details
        for model in models:
            comparison["models"][model.name] = {
                "provider": model.provider,
                "size": model.size.value,
                "capabilities": [cap.value for cap in model.capabilities],
                "context_window": model.context_window,
                "max_output_tokens": model.max_output_tokens,
                "estimated_cost_per_1k_tokens": model.estimated_cost_per_1k_tokens,
                "speed_rating": model.speed_rating,
                "quality_rating": model.quality_rating,
                "description": model.description,
                "is_local": model.is_local
            }
        
        # Find best in each category
        comparison["summary"]["fastest"] = max(models, key=lambda m: m.speed_rating).name
        comparison["summary"]["highest_quality"] = max(models, key=lambda m: m.quality_rating).name
        comparison["summary"]["most_cost_effective"] = min(models, key=lambda m: m.estimated_cost_per_1k_tokens).name
        comparison["summary"]["largest_context"] = max(models, key=lambda m: m.context_window).name
        
        return comparison
    
    def export_metadata(self, filepath: str) -> None:
        """Export model metadata to JSON file"""
        export_data = {}
        
        for model_name, model in self.models.items():
            export_data[model_name] = {
                "name": model.name,
                "provider": model.provider,
                "size": model.size.value,
                "capabilities": [cap.value for cap in model.capabilities],
                "context_window": model.context_window,
                "max_output_tokens": model.max_output_tokens,
                "estimated_cost_per_1k_tokens": model.estimated_cost_per_1k_tokens,
                "speed_rating": model.speed_rating,
                "quality_rating": model.quality_rating,
                "description": model.description,
                "best_for": model.best_for,
                "limitations": model.limitations,
                "release_date": model.release_date,
                "is_local": model.is_local,
                "requires_gpu": model.requires_gpu,
                "min_ram_gb": model.min_ram_gb,
                "min_vram_gb": model.min_vram_gb
            }
        
        with open(filepath, 'w') as f:
            json.dump(export_data, f, indent=2)


# Global instance
model_discovery = ModelDiscovery()


def get_model_recommendations(
    use_case: str,
    budget_constraint: Optional[float] = None,
    speed_requirement: Optional[int] = None,
    quality_requirement: Optional[int] = None,
    local_only: bool = False
) -> List[ModelMetadata]:
    """Get model recommendations for a specific use case"""
    return model_discovery.recommend_models(
        use_case=use_case,
        budget_constraint=budget_constraint,
        speed_requirement=speed_requirement,
        quality_requirement=quality_requirement,
        local_only=local_only
    )


def compare_models(model_names: List[str]) -> Dict[str, Any]:
    """Compare multiple models"""
    return model_discovery.get_model_comparison(model_names)


if __name__ == "__main__":
    # Example usage
    print("🔍 Model Discovery System")
    print("=" * 50)
    
    # Get recommendations for code generation
    recommendations = get_model_recommendations(
        use_case="code_generation",
        quality_requirement=7,
        speed_requirement=6
    )
    
    print(f"\n📋 Code Generation Recommendations:")
    for i, model in enumerate(recommendations, 1):
        print(f"{i}. {model.name} ({model.provider})")
        print(f"   Quality: {model.quality_rating}/10, Speed: {model.speed_rating}/10")
        print(f"   Cost: ${model.estimated_cost_per_1k_tokens:.4f}/1k tokens")
        print(f"   Context: {model.context_window:,} tokens")
        print()
    
    # Compare specific models
    comparison = compare_models(["gpt-4.1", "claude-3-5-sonnet-20241022", "llama-3.1-70b"])
    
    print("📊 Model Comparison:")
    print(f"Fastest: {comparison['summary']['fastest']}")
    print(f"Highest Quality: {comparison['summary']['highest_quality']}")
    print(f"Most Cost-Effective: {comparison['summary']['most_cost_effective']}")
    print(f"Largest Context: {comparison['summary']['largest_context']}")
    
    # Export metadata
    model_discovery.export_metadata("model_metadata.json")
    print("\n💾 Model metadata exported to model_metadata.json") 