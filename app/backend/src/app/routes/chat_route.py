import json
import logging

from fastapi import APIRouter, HTTPException, status, Request
from fastapi.responses import StreamingResponse
from ..schemas import ChatResponse, ChatRequest

logger = logging.getLogger(__name__)

chat_router = APIRouter(
    prefix="/model",
    tags=["model"],
)


@chat_router.post(
    "/chat",
    response_model=ChatResponse,
    status_code=status.HTTP_200_OK,
)
def chat(request: ChatRequest, req: Request):
    model = getattr(req.app.state, "model", None)

    if model is None:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Model is not loaded.",
        )

    if not request.prompt.strip():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Prompt must not be blank.",
        )

    try:
        generated_text = model.generate_text(request.prompt)
    except Exception:
        logger.exception("Text generation failed.")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Text generation failed.",
        )

    return ChatResponse(generated_text=generated_text)


# @chat_router.post("/chat/stream", status_code=status.HTTP_200_OK)
# def stream_chat(request: ChatRequest, req: Request):
#     def events():
#         for generated_text in req.app.state.model.generate_text_stream(request.prompt):
#             payload = json.dumps({"generated_text": generated_text})
#             yield f"data: {payload}\n\n"

#     return StreamingResponse(
#         events(),
#         media_type="text/event-stream",
#         headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
#     )
