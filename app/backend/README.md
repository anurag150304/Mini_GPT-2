# Mini Chat GPT Backend

FastAPI inference service for a small GPT-2-style language model trained from scratch on TinyStories. The service loads the local model once at startup and exposes both ordinary JSON and streaming chat endpoints.

## Requirements

- Python 3.14 or later.
- [uv](https://docs.astral.sh/uv/).
- Local model artifacts in `src/app/gpt2/params/`:
  - `gpt2_model.pth`
  - `config.json`
  - tokenizer files (`tokenizer.json`, `vocab.json`, and `merges.txt`) or network access for the tokenizer’s first download.

## Run locally

From this directory:

```bash
uv sync
uv run fastapi dev src/app/main.py --port 8080
```

The API is available at `http://localhost:8080`. The interactive API documentation is at `/docs`.

## API

### Health-style root endpoint

`GET /api/v1`

```json
{ "Hello": "World" }
```

### Complete a prompt

`POST /api/v1/model/chat`

```json
{ "prompt": "Once upon a time" }
```

```json
{ "generated_text": "Once upon a time there was..." }
```

Error responses use FastAPI's `{"detail": ...}` shape:

| Status | When |
| --- | --- |
| 400 | Prompt is blank (whitespace only). |
| 422 | Body is malformed or `prompt` is missing, not a string, empty, or longer than 4096 characters. |
| 500 | Text generation or another unexpected server error failed. |
| 503 | The model failed to load at startup. |

### Stream a completion

`POST /api/v1/model/chat/stream`

Uses `text/event-stream`. Each event holds the complete generated continuation so clients can replace the visible assistant text safely as new tokens arrive.

```text
data: {"generated_text":" there"}

data: {"generated_text":" there was"}
```

## Architecture

```text
FastAPI lifespan
  └── GPT2Inference loads tokenizer, configuration, and checkpoint once
        └── /model/chat or /model/chat/stream
              └── GPT-2 decoder-only PyTorch model
```

### Components

- `main.py` creates FastAPI, configures CORS for the local Next.js app, and initializes the model in the application lifespan.
- `routes/chat_route.py` defines the JSON and SSE chat endpoints.
- `schemas/chat_schema.py` defines the request and response shapes.
- `gpt2/model.py` loads artifacts and runs autoregressive inference.
- `gpt2/instance.py` defines token/position embeddings, causal multi-head attention, decoder blocks, and the language-model head.

## Model and generation

The checkpoint configuration uses a vocabulary of 50,257 tokens, model dimension 256, four transformer blocks, four attention heads, and a 256-token context window—about 16 million parameters.

During inference, the newest 256 tokens are passed through the model and the next token is selected repeatedly. Generation currently uses greedy decoding (`argmax`). The configured temperature scales logits but does not change an argmax choice; use sampling with top-k or top-p if temperature-controlled variety is required.

## Frontend integration

The included Next.js client expects this service on port 8080 and sends requests from `http://localhost:3000`. If deploying elsewhere, update both the frontend API base URL and the FastAPI CORS settings.
