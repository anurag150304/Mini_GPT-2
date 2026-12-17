from fastapi import FastAPI
from contextlib import asynccontextmanager
from app.gpt2 import GPT2Inference
from app.routes.chat_route import chat_router
from fastapi.middleware.cors import CORSMiddleware
from app.config.env import env


@asynccontextmanager
async def model_init(app: FastAPI):

    app.state.model = GPT2Inference(
        context_size=256,
        max_tokens=100,
        temperature=0.7,
    )

    try:
        yield
    finally:
        del app.state.model


app = FastAPI(
    title=env.APP_TITLE,
    summary="Mini GPT-2 with 16 million parameters",
    version="0.1.0",
    lifespan=model_init,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[env.CLIENT_URL],
    allow_methods=["GET", "POST"],
)


@app.get(env.API_PREFIX)
def root():
    return {
        "status": "OK",
        "message": "Welcome to the GPT-2 API. Use /api/v1/chat for chat functionality.",
    }


app.include_router(chat_router, prefix=env.API_PREFIX)
