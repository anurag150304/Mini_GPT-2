from fastapi import APIRouter, status, Request
from app.schemas import ChatResponse, ChatRequest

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
