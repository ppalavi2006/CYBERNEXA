import time
from typing import Literal

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from backend.config import settings
from backend.schemas.chat import ChatRequest, ChatResponse
from backend.services import lora_engine
from backend.services.safety import SafetyService
from backend.services.resources import ResourceService


router = APIRouter()

safety_service = SafetyService()
resource_service = ResourceService()


class CompareRequest(BaseModel):
    message: str
    history: list = []


class ModelResult(BaseModel):
    reply: str
    model_id: str
    latency_ms: float
    sources: list


class CompareResponse(BaseModel):
    base: ModelResult
    lora: ModelResult


@router.get("/health")
def health_check():
    ready = lora_engine.is_ready()
    return {
        "status": "healthy" if ready else "not_ready",
        "provider": settings.MODEL_PROVIDER,
        "model_id": settings.MODEL_ID,
        "adapter": settings.MODEL_ADAPTER_PATH,
        "model_ready": ready,
    }


def _check_safety(request: ChatRequest | CompareRequest) -> str | None:
    messages_to_check = [request.message]
    for item in request.history:
        if isinstance(item, dict):
            role, content = item.get("role"), item.get("content")
        else:
            role, content = item.role, item.content
        if role == "user":
            messages_to_check.append(content)

    for msg in messages_to_check:
        if not safety_service.check_message(msg)["safe"]:
            return (
                "Your message may contain sensitive numerical "
                "information. Please remove any OTP, PIN, or "
                "banking details before continuing. "
                "Never share these details with anyone."
            )
    return None


@router.post("/chat", response_model=ChatResponse)
def chat(request: ChatRequest, mode: Literal["base", "lora"] | None = None):
    start_time = time.perf_counter()

    blocked_reply = _check_safety(request)
    if blocked_reply:
        return ChatResponse(
            reply=blocked_reply,
            model_id=settings.MODEL_ID,
            latency_ms=(time.perf_counter() - start_time) * 1000,
            sources=[],
        )

    provider = mode or getattr(request, "mode", None) or "lora"

    try:
        reply, model_id = lora_engine.generate(
            request.message, request.history, provider
        )
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Generation failed: {exc}") from exc

    return ChatResponse(
        reply=safety_service.add_safety_reminder(reply),
        model_id=model_id,
        latency_ms=(time.perf_counter() - start_time) * 1000,
        sources=resource_service.get_all_sources(),
    )


@router.post("/compare", response_model=CompareResponse)
def compare(request: CompareRequest):
    blocked_reply = _check_safety(request)
    if blocked_reply:
        empty = ModelResult(
            reply=blocked_reply,
            model_id=settings.MODEL_ID,
            latency_ms=0.0,
            sources=[],
        )
        return CompareResponse(base=empty, lora=empty)

    sources = resource_service.get_all_sources()
    results: dict[str, ModelResult] = {}

    for provider in ("base", "lora"):
        start_time = time.perf_counter()
        try:
            reply, model_id = lora_engine.generate(
                request.message, request.history, provider
            )
        except Exception as exc:
            raise HTTPException(
                status_code=500,
                detail=f"Failed generating '{provider}': {exc}",
            ) from exc

        results[provider] = ModelResult(
            reply=safety_service.add_safety_reminder(reply),
            model_id=model_id,
            latency_ms=(time.perf_counter() - start_time) * 1000,
            sources=sources,
        )

    return CompareResponse(base=results["base"], lora=results["lora"])