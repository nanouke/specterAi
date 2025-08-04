"""
Performance testing API endpoints for Spec-Bot
Provides endpoints for testing LLM provider performance and generating reports.
"""

from fastapi import APIRouter, HTTPException, BackgroundTasks
from typing import List, Dict, Any, Optional
import asyncio
import json
from datetime import datetime

from tests.performance.test_llm_performance import (
    LLMPerformanceTester,
    create_test_messages,
    create_complex_test_messages
)
from model_discovery import model_discovery, get_model_recommendations, compare_models
from config import settings

router = APIRouter(prefix="/api/performance", tags=["performance"])


@router.post("/test/basic")
async def run_basic_performance_test(
    providers: Optional[List[str]] = None,
    num_requests: int = 5
) -> Dict[str, Any]:
    """Run basic performance test on specified providers"""
    try:
        # Use all available providers if none specified
        if providers is None:
            providers = settings.get_available_providers()
        
        if not providers:
            raise HTTPException(status_code=400, detail="No LLM providers available")
        
        tester = LLMPerformanceTester()
        messages = create_test_messages()
        
        results = {}
        for provider in providers:
            # Use default model for each provider
            if provider == "openai":
                model = "gpt-4.1"
            elif provider == "anthropic":
                model = "claude-3-5-sonnet-20241022"
            elif provider == "lmstudio":
                model = "llama-3.1-8b"
            elif provider == "ollama":
                model = "llama3.2:3b"
            else:
                continue
            
            try:
                result = await tester.test_provider_response_time(
                    provider, model, messages, num_requests
                )
                results[f"{provider}_{model}"] = {
                    "provider": provider,
                    "model": model,
                    "total_requests": result.total_requests,
                    "successful_requests": result.successful_requests,
                    "failed_requests": result.failed_requests,
                    "avg_response_time": result.avg_response_time,
                    "min_response_time": result.min_response_time,
                    "max_response_time": result.max_response_time,
                    "median_response_time": result.median_response_time,
                    "avg_tokens_per_second": result.avg_tokens_per_second,
                    "total_tokens_generated": result.total_tokens_generated,
                    "test_duration": result.test_duration
                }
            except Exception as e:
                results[f"{provider}_{model}"] = {
                    "provider": provider,
                    "model": model,
                    "error": str(e),
                    "total_requests": num_requests,
                    "successful_requests": 0,
                    "failed_requests": num_requests
                }
        
        return {
            "test_type": "basic",
            "timestamp": datetime.now().isoformat(),
            "num_requests": num_requests,
            "results": results
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Performance test failed: {str(e)}")


@router.post("/test/complex")
async def run_complex_performance_test(
    providers: Optional[List[str]] = None,
    num_requests: int = 3
) -> Dict[str, Any]:
    """Run complex performance test with demanding prompts"""
    try:
        if providers is None:
            providers = settings.get_available_providers()
        
        if not providers:
            raise HTTPException(status_code=400, detail="No LLM providers available")
        
        tester = LLMPerformanceTester()
        messages = create_complex_test_messages()
        
        results = {}
        for provider in providers:
            if provider == "openai":
                model = "gpt-4.1"
            elif provider == "anthropic":
                model = "claude-3-5-sonnet-20241022"
            elif provider == "lmstudio":
                model = "llama-3.1-70b"
            elif provider == "ollama":
                model = "llama3.2:70b"
            else:
                continue
            
            try:
                result = await tester.test_provider_response_time(
                    provider, model, messages, num_requests
                )
                results[f"{provider}_{model}"] = {
                    "provider": provider,
                    "model": model,
                    "total_requests": result.total_requests,
                    "successful_requests": result.successful_requests,
                    "failed_requests": result.failed_requests,
                    "avg_response_time": result.avg_response_time,
                    "min_response_time": result.min_response_time,
                    "max_response_time": result.max_response_time,
                    "median_response_time": result.median_response_time,
                    "avg_tokens_per_second": result.avg_tokens_per_second,
                    "total_tokens_generated": result.total_tokens_generated,
                    "test_duration": result.test_duration
                }
            except Exception as e:
                results[f"{provider}_{model}"] = {
                    "provider": provider,
                    "model": model,
                    "error": str(e),
                    "total_requests": num_requests,
                    "successful_requests": 0,
                    "failed_requests": num_requests
                }
        
        return {
            "test_type": "complex",
            "timestamp": datetime.now().isoformat(),
            "num_requests": num_requests,
            "results": results
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Complex performance test failed: {str(e)}")


@router.post("/test/throughput")
async def run_throughput_test(
    providers: Optional[List[str]] = None,
    duration_seconds: int = 60,
    max_concurrent: int = 3
) -> Dict[str, Any]:
    """Run throughput test over sustained period"""
    try:
        if providers is None:
            providers = settings.get_available_providers()
        
        if not providers:
            raise HTTPException(status_code=400, detail="No LLM providers available")
        
        tester = LLMPerformanceTester()
        messages = create_test_messages()
        
        results = {}
        for provider in providers:
            if provider == "openai":
                model = "gpt-4.1"
            elif provider == "anthropic":
                model = "claude-3-5-sonnet-20241022"
            elif provider == "lmstudio":
                model = "llama-3.1-8b"
            elif provider == "ollama":
                model = "llama3.2:3b"
            else:
                continue
            
            try:
                result = await tester.test_throughput(
                    provider, model, messages, duration_seconds, max_concurrent
                )
                results[f"{provider}_{model}"] = {
                    "provider": provider,
                    "model": model,
                    "total_requests": result.total_requests,
                    "successful_requests": result.successful_requests,
                    "failed_requests": result.failed_requests,
                    "avg_response_time": result.avg_response_time,
                    "avg_tokens_per_second": result.avg_tokens_per_second,
                    "total_tokens_generated": result.total_tokens_generated,
                    "test_duration": result.test_duration,
                    "requests_per_second": result.successful_requests / result.test_duration if result.test_duration > 0 else 0
                }
            except Exception as e:
                results[f"{provider}_{model}"] = {
                    "provider": provider,
                    "model": model,
                    "error": str(e),
                    "total_requests": 0,
                    "successful_requests": 0,
                    "failed_requests": 0
                }
        
        return {
            "test_type": "throughput",
            "timestamp": datetime.now().isoformat(),
            "duration_seconds": duration_seconds,
            "max_concurrent": max_concurrent,
            "results": results
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Throughput test failed: {str(e)}")


@router.get("/models/recommendations")
async def get_model_recommendations(
    use_case: str,
    budget_constraint: Optional[float] = None,
    speed_requirement: Optional[int] = None,
    quality_requirement: Optional[int] = None,
    local_only: bool = False
) -> Dict[str, Any]:
    """Get model recommendations based on criteria"""
    try:
        recommendations = get_model_recommendations(
            use_case=use_case,
            budget_constraint=budget_constraint,
            speed_requirement=speed_requirement,
            quality_requirement=quality_requirement,
            local_only=local_only
        )
        
        return {
            "use_case": use_case,
            "criteria": {
                "budget_constraint": budget_constraint,
                "speed_requirement": speed_requirement,
                "quality_requirement": quality_requirement,
                "local_only": local_only
            },
            "recommendations": [
                {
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
                    "is_local": model.is_local
                }
                for model in recommendations
            ]
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get recommendations: {str(e)}")


@router.post("/models/compare")
async def compare_models_endpoint(model_names: List[str]) -> Dict[str, Any]:
    """Compare multiple models"""
    try:
        comparison = compare_models(model_names)
        
        return {
            "models_requested": model_names,
            "comparison": comparison
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to compare models: {str(e)}")


@router.get("/models/metadata")
async def get_model_metadata(model_name: Optional[str] = None) -> Dict[str, Any]:
    """Get metadata for models"""
    try:
        if model_name:
            # Get specific model metadata
            model = model_discovery.get_model_metadata(model_name)
            if not model:
                raise HTTPException(status_code=404, detail=f"Model '{model_name}' not found")
            
            return {
                "model": {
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
            }
        else:
            # Get all models metadata
            all_models = {}
            for name, model in model_discovery.models.items():
                all_models[name] = {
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
                    "is_local": model.is_local
                }
            
            return {
                "models": all_models,
                "total_count": len(all_models)
            }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get model metadata: {str(e)}")


@router.get("/models/by-provider/{provider}")
async def get_models_by_provider(provider: str) -> Dict[str, Any]:
    """Get all models for a specific provider"""
    try:
        models = model_discovery.get_models_by_provider(provider)
        
        return {
            "provider": provider,
            "models": [
                {
                    "name": model.name,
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
                for model in models
            ],
            "count": len(models)
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get models for provider: {str(e)}")


@router.get("/models/local")
async def get_local_models() -> Dict[str, Any]:
    """Get all local models"""
    try:
        models = model_discovery.get_local_models()
        
        return {
            "models": [
                {
                    "name": model.name,
                    "provider": model.provider,
                    "size": model.size.value,
                    "capabilities": [cap.value for cap in model.capabilities],
                    "context_window": model.context_window,
                    "max_output_tokens": model.max_output_tokens,
                    "speed_rating": model.speed_rating,
                    "quality_rating": model.quality_rating,
                    "description": model.description,
                    "requires_gpu": model.requires_gpu,
                    "min_ram_gb": model.min_ram_gb,
                    "min_vram_gb": model.min_vram_gb
                }
                for model in models
            ],
            "count": len(models)
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get local models: {str(e)}")


@router.get("/models/cloud")
async def get_cloud_models() -> Dict[str, Any]:
    """Get all cloud models"""
    try:
        models = model_discovery.get_cloud_models()
        
        return {
            "models": [
                {
                    "name": model.name,
                    "provider": model.provider,
                    "size": model.size.value,
                    "capabilities": [cap.value for cap in model.capabilities],
                    "context_window": model.context_window,
                    "max_output_tokens": model.max_output_tokens,
                    "estimated_cost_per_1k_tokens": model.estimated_cost_per_1k_tokens,
                    "speed_rating": model.speed_rating,
                    "quality_rating": model.quality_rating,
                    "description": model.description
                }
                for model in models
            ],
            "count": len(models)
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get cloud models: {str(e)}")


@router.get("/status")
async def get_performance_status() -> Dict[str, Any]:
    """Get current performance testing status and available providers"""
    try:
        available_providers = settings.get_available_providers()
        
        return {
            "timestamp": datetime.now().isoformat(),
            "available_providers": available_providers,
            "total_providers": len(available_providers),
            "total_models": len(model_discovery.models),
            "local_models": len(model_discovery.get_local_models()),
            "cloud_models": len(model_discovery.get_cloud_models()),
            "capabilities": [cap.value for cap in model_discovery.models["gpt-4.1"].capabilities] if "gpt-4.1" in model_discovery.models else []
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get performance status: {str(e)}") 