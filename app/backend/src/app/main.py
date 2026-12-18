import logging

from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse
from contextlib import asynccontextmanager
from .gpt2.model import GPT2Inference
from .routes.chat_route import chat_router
from fastapi.middleware.cors import CORSMiddleware
from .config.env import env

logger = logging.getLogger(__name__)


@asynccontextmanager
async def model_init(app: FastAPI):

    app.state.model = None

    try:
        app.state.model = GPT2Inference(
            context_size=256,
            max_tokens=100,
            temperature=0.7,
        )
    except Exception:
        logger.exception(
            "Failed to initialize GPT-2 model; chat endpoint will return 503."
        )

    try:
        yield
    finally:
        app.state.model = None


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
    allow_headers=["Content-Type"],
)


@app.exception_handler(Exception)
async def unhandled_exception_handler(request: Request, exc: Exception):
    logger.exception(
        "Unhandled error on %s %s", request.method, request.url.path, exc_info=exc
    )
    response = JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={"detail": "Internal server error."},
    )

    # Starlette serves this handler outside CORSMiddleware, so add CORS headers
    # here or the browser reports a CORS failure instead of the 500.
    if request.headers.get("origin") == env.CLIENT_URL:
        response.headers["Access-Control-Allow-Origin"] = env.CLIENT_URL
        response.headers["Vary"] = "Origin"

    return response


@app.get(env.API_PREFIX)
def root():
    return {
        "status": "OK",
        "message": "Welcome to the GPT-2 API. Use /api/v1/chat for chat functionality.",
    }


app.include_router(chat_router, prefix=env.API_PREFIX)
