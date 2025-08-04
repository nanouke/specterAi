#!/usr/bin/env python3
"""
Performance monitoring script for Spec-Bot LLM providers
Run this script to test and compare performance of different LLM providers.
"""

import asyncio
import sys
import os
from pathlib import Path

# Add the backend directory to the Python path
sys.path.insert(0, str(Path(__file__).parent))

from tests.performance.test_llm_performance import (
    LLMPerformanceTester,
    create_test_messages,
    create_complex_test_messages
)
from config import settings


async def run_basic_performance_test():
    """Run basic performance test on available providers"""
    print("🚀 Starting Basic Performance Test")
    print("=" * 50)
    
    tester = LLMPerformanceTester()
    messages = create_test_messages()
    
    # Test available providers
    providers_to_test = []
    if settings.openai_api_key:
        providers_to_test.append(("openai", "gpt-4.1"))
    if settings.anthropic_api_key:
        providers_to_test.append(("anthropic", "claude-3-5-sonnet-20241022"))
    
    if not providers_to_test:
        print("❌ No LLM providers configured. Please set API keys in environment.")
        return
    
    print(f"📊 Testing {len(providers_to_test)} providers with 5 requests each...")
    
    for provider, model in providers_to_test:
        print(f"\n🔍 Testing {provider} with model {model}...")
        result = await tester.test_provider_response_time(provider, model, messages, num_requests=5)
        tester.results.append(result)
    
    print("\n" + "=" * 50)
    tester.print_summary()
    
    # Save results
    filename = tester.save_results()
    print(f"\n💾 Results saved to: {filename}")
    
    return tester


async def run_complex_performance_test():
    """Run complex performance test with more demanding prompts"""
    print("\n🚀 Starting Complex Performance Test")
    print("=" * 50)
    
    tester = LLMPerformanceTester()
    messages = create_complex_test_messages()
    
    # Test available providers
    providers_to_test = []
    if settings.openai_api_key:
        providers_to_test.append(("openai", "gpt-4.1"))
    if settings.anthropic_api_key:
        providers_to_test.append(("anthropic", "claude-3-5-sonnet-20241022"))
    
    if not providers_to_test:
        print("❌ No LLM providers configured. Please set API keys in environment.")
        return
    
    print(f"📊 Testing {len(providers_to_test)} providers with complex prompts (3 requests each)...")
    
    for provider, model in providers_to_test:
        print(f"\n🔍 Testing {provider} with model {model} (complex prompt)...")
        result = await tester.test_provider_response_time(provider, model, messages, num_requests=3)
        tester.results.append(result)
    
    print("\n" + "=" * 50)
    tester.print_summary()
    
    # Save results
    filename = tester.save_results("complex_performance_results.json")
    print(f"\n💾 Complex test results saved to: {filename}")
    
    return tester


async def run_provider_comparison():
    """Run detailed comparison between providers"""
    print("\n🚀 Starting Provider Comparison")
    print("=" * 50)
    
    tester = LLMPerformanceTester()
    messages = create_test_messages()
    
    providers = []
    if settings.openai_api_key:
        providers.append(("openai", "gpt-4.1"))
    if settings.anthropic_api_key:
        providers.append(("anthropic", "claude-3-5-sonnet-20241022"))
    
    if len(providers) < 2:
        print("❌ Need at least 2 providers configured for comparison.")
        return
    
    print(f"📊 Comparing {len(providers)} providers with 10 requests each...")
    
    results = await tester.compare_providers(providers, messages, num_requests=10)
    
    for provider_key, result in results.items():
        tester.results.append(result)
    
    print("\n" + "=" * 50)
    tester.print_summary()
    
    # Save results
    filename = tester.save_results("provider_comparison_results.json")
    print(f"\n💾 Comparison results saved to: {filename}")
    
    return tester


async def run_throughput_test():
    """Run throughput test over sustained period"""
    print("\n🚀 Starting Throughput Test")
    print("=" * 50)
    
    tester = LLMPerformanceTester()
    messages = create_test_messages()
    
    # Test available providers
    providers_to_test = []
    if settings.openai_api_key:
        providers_to_test.append(("openai", "gpt-4.1"))
    if settings.anthropic_api_key:
        providers_to_test.append(("anthropic", "claude-3-5-sonnet-20241022"))
    
    if not providers_to_test:
        print("❌ No LLM providers configured. Please set API keys in environment.")
        return
    
    print(f"📊 Testing throughput for {len(providers_to_test)} providers (60 seconds each)...")
    
    for provider, model in providers_to_test:
        print(f"\n🔍 Testing {provider} with model {model} throughput...")
        result = await tester.test_throughput(provider, model, messages, duration_seconds=60, max_concurrent=3)
        tester.results.append(result)
    
    print("\n" + "=" * 50)
    tester.print_summary()
    
    # Save results
    filename = tester.save_results("throughput_test_results.json")
    print(f"\n💾 Throughput test results saved to: {filename}")
    
    return tester


def print_usage():
    """Print usage information"""
    print("""
🔧 Spec-Bot Performance Monitor

Usage: python performance_monitor.py [test_type]

Available test types:
  basic      - Basic performance test (5 requests per provider)
  complex    - Complex performance test with demanding prompts
  compare    - Detailed provider comparison (10 requests per provider)
  throughput - Throughput test over 60 seconds
  all        - Run all tests sequentially

Examples:
  python performance_monitor.py basic
  python performance_monitor.py compare
  python performance_monitor.py all

Environment Setup:
  Set your API keys in environment variables:
  - OPENAI_API_KEY for OpenAI testing
  - ANTHROPIC_API_KEY for Anthropic testing
""")


async def main():
    """Main function"""
    if len(sys.argv) < 2:
        print_usage()
        return
    
    test_type = sys.argv[1].lower()
    
    print("🎯 Spec-Bot Performance Monitor")
    print("=" * 50)
    
    # Check available providers
    available_providers = []
    if settings.openai_api_key:
        available_providers.append("OpenAI")
    if settings.anthropic_api_key:
        available_providers.append("Anthropic")
    
    if not available_providers:
        print("❌ No LLM providers configured!")
        print("Please set OPENAI_API_KEY and/or ANTHROPIC_API_KEY environment variables.")
        return
    
    print(f"✅ Available providers: {', '.join(available_providers)}")
    
    if test_type == "basic":
        await run_basic_performance_test()
    elif test_type == "complex":
        await run_complex_performance_test()
    elif test_type == "compare":
        await run_provider_comparison()
    elif test_type == "throughput":
        await run_throughput_test()
    elif test_type == "all":
        print("\n🔄 Running all performance tests...")
        await run_basic_performance_test()
        await run_complex_performance_test()
        await run_provider_comparison()
        await run_throughput_test()
        print("\n✅ All tests completed!")
    else:
        print(f"❌ Unknown test type: {test_type}")
        print_usage()


if __name__ == "__main__":
    asyncio.run(main()) 