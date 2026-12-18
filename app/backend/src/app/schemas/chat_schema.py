from pydantic import BaseModel, Field


class ChatRequest(BaseModel):
    prompt: str = Field(min_length=1, max_length=4096)


class ChatResponse(BaseModel):
    generated_text: str
