import json

from fastapi import APIRouter, status, Request
from fastapi.responses import StreamingResponse
from ..schemas import ChatResponse, ChatRequest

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
    generated_text = req.app.state.model.generate_text(request.prompt)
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
