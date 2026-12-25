import time

from fastapi import APIRouter, HTTPException

from backend.config import settings
from backend.schemas.chat import ChatRequest, ChatResponse
from backend.services.inference import InferenceService
from backend.services.safety import SafetyService
from backend.services.resources import ResourceService


router = APIRouter()

inference_service = InferenceService()
safety_service = SafetyService()
resource_service = ResourceService()


@router.get("/health")
def health_check():
    return {
        "status": "healthy",
        "provider": settings.MODEL_PROVIDER,
        "model_id": inference_service.model_id,
        "model_ready": True
    }


@router.post("/chat", response_model=ChatResponse)
def chat(request: ChatRequest):

    start_time = time.perf_counter()

    # Check the current message and conversation history.
    messages_to_check = [
        request.message,
        *[item.content for item in request.history]
    ]

    for message in messages_to_check:
        safety_result = safety_service.check_message(message)

        if not safety_result["safe"]:
            return ChatResponse(
                reply=(
                    "Your message may contain sensitive numerical "
                    "information. Please remove any OTP, PIN, or "
                    "banking details before continuing. "
                    "Never share these details with anyone."
                ),
                model_id=inference_service.model_id,
                latency_ms=(
                    time.perf_counter() - start_time
                ) * 1000,
                sources=[]
            )

    try:
        # Generate the chatbot response.
        reply = inference_service.generate_response(
            request.message,
            request.history
        )

        # Add a safety reminder.
        reply = safety_service.add_safety_reminder(reply)

        # Retrieve trusted official resources.
        sources = resource_service.get_all_sources()

        latency = (time.perf_counter() - start_time) * 1000

        return ChatResponse(
            reply=reply,
            model_id=inference_service.model_id,
            latency_ms=latency,
            sources=sources
        )

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="An error occurred while generating the response."
        )