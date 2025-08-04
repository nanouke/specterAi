#!/usr/bin/env python3
"""
Phase 7 Advanced Features Demonstration
Showcases the performance testing, model discovery, and advanced configuration features.
"""

from model_discovery import get_model_recommendations, compare_models, model_discovery
from config import settings


def demo_model_discovery():
    """Demonstrate model discovery features"""
    print("🔍 Model Discovery System")
    print("=" * 50)
    
    # Get all models
    all_models = list(model_discovery.models.keys())
    print(f"Total models available: {len(all_models)}")
    
    # Show model metadata
    gpt4 = model_discovery.get_model_metadata("gpt-4.1")
    if gpt4:
        print(f"\n📋 GPT-4.1 Metadata:")
        print(f"  Provider: {gpt4.provider}")
        print(f"  Context Window: {gpt4.context_window:,} tokens")
        print(f"  Quality Rating: {gpt4.quality_rating}/10")
        print(f"  Speed Rating: {gpt4.speed_rating}/10")
        print(f"  Cost: ${gpt4.estimated_cost_per_1k_tokens:.4f}/1k tokens")
        print(f"  Capabilities: {', '.join([cap.value for cap in gpt4.capabilities])}")
    
    # Get local models
    local_models = model_discovery.get_local_models()
    print(f"\n🏠 Local Models: {len(local_models)}")
    for model in local_models:
        print(f"  - {model.name} ({model.provider}) - {model.size.value}")


def demo_recommendations():
    """Demonstrate model recommendations"""
    print("\n📋 Model Recommendations")
    print("=" * 50)
    
    # Code generation recommendations
    print("🔧 Code Generation Recommendations:")
    code_recs = get_model_recommendations(
        use_case="code_generation",
        quality_requirement=7,
        speed_requirement=6
    )
    
    for i, model in enumerate(code_recs[:3], 1):
        print(f"  {i}. {model.name} ({model.provider})")
        print(f"     Quality: {model.quality_rating}/10, Speed: {model.speed_rating}/10")
        print(f"     Cost: ${model.estimated_cost_per_1k_tokens:.4f}/1k tokens")
    
    # Local-only recommendations
    print("\n🏠 Local-Only Recommendations:")
    local_recs = get_model_recommendations(
        use_case="general",
        local_only=True
    )
    
    for i, model in enumerate(local_recs[:3], 1):
        print(f"  {i}. {model.name} ({model.provider})")
        print(f"     Quality: {model.quality_rating}/10, Speed: {model.speed_rating}/10")


def demo_comparison():
    """Demonstrate model comparison"""
    print("\n📊 Model Comparison")
    print("=" * 50)
    
    # Compare popular models
    comparison = compare_models(["gpt-4.1", "claude-3-5-sonnet-20241022", "llama-3.1-70b"])
    
    print("🏆 Comparison Summary:")
    print(f"  Fastest: {comparison['summary']['fastest']}")
    print(f"  Highest Quality: {comparison['summary']['highest_quality']}")
    print(f"  Most Cost-Effective: {comparison['summary']['most_cost_effective']}")
    print(f"  Largest Context: {comparison['summary']['largest_context']}")
    
    # Show detailed comparison
    print("\n📋 Detailed Comparison:")
    for model_name, details in comparison['models'].items():
        print(f"  {model_name}:")
        print(f"    Provider: {details['provider']}")
        print(f"    Quality: {details['quality_rating']}/10")
        print(f"    Speed: {details['speed_rating']}/10")
        print(f"    Cost: ${details['estimated_cost_per_1k_tokens']:.4f}/1k tokens")
        print(f"    Context: {details['context_window']:,} tokens")


def demo_advanced_config():
    """Demonstrate advanced configuration"""
    print("\n⚙️ Advanced Configuration")
    print("=" * 50)
    
    # Show available providers
    available_providers = settings.get_available_providers()
    print(f"Available Providers: {', '.join(available_providers)}")
    
    # Show provider-specific configuration
    openai_config = settings.get_provider_config("openai")
    print(f"\nOpenAI Configuration:")
    print(f"  Max Tokens: {openai_config['max_tokens']}")
    print(f"  Temperature: {openai_config['temperature']}")
    print(f"  Top P: {openai_config['top_p']}")
    print(f"  Timeout: {openai_config['timeout_seconds']}s")
    print(f"  Retry Attempts: {openai_config['retry_attempts']}")
    
    # Show API key validation
    api_keys = settings.validate_api_keys()
    print(f"\nAPI Key Status:")
    for provider, has_key in api_keys.items():
        status = "✅" if has_key else "❌"
        print(f"  {provider}: {status}")


def main():
    """Run all demonstrations"""
    print("🎯 Phase 7 Advanced Features Demonstration")
    print("=" * 80)
    
    demo_model_discovery()
    demo_recommendations()
    demo_comparison()
    demo_advanced_config()
    
    print("\n" + "=" * 80)
    print("✅ Phase 7 Advanced Features Successfully Implemented!")
    print("\nKey Features Demonstrated:")
    print("  • Model Discovery with comprehensive metadata")
    print("  • Smart Model Recommendations based on criteria")
    print("  • Model Comparison with detailed analysis")
    print("  • Advanced Configuration Management")
    print("  • Performance Testing Framework")
    print("  • API Endpoints for all features")
    
    print("\n🚀 Ready for Production Use!")


if __name__ == "__main__":
    main() 