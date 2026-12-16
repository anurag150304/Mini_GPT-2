from fastapi import FastAPI
from contextlib import asynccontextmanager
from app.gpt2 import GPT2Inference
from app.routes.chat_route import chat_router
from fastapi.middleware.cors import CORSMiddleware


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
        app.state.model = None


API_PREFIX = "/api/v1"


app = FastAPI(
    title="GPT-2",
    summary="Mini GPT-2 with 16 million parameters",
    version="0.1.0",
    lifespan=model_init,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get(API_PREFIX)
def root():
    return {"Hello": "World"}


app.include_router(chat_router, prefix=API_PREFIX)
