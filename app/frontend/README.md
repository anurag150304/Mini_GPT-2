# Mini Chat GPT Frontend

A responsive Next.js chat interface for the project’s GPT-2 inference API. It renders generated text as it arrives, keeps the active conversation readable, and handles pending and failed requests without losing the user’s prompt.

## Features

- Responsive, keyboard-friendly chat UI with a scrollable conversation panel.
- GPT-2 completion streamed into the assistant card as inference produces tokens.
- Input validation, pending state, disabled duplicate sends, and visible request failures.
- A small service layer that centralizes communication with the FastAPI backend.

## Requirements

- [Bun](https://bun.sh/) 1.4 or later (the lockfile uses Bun).
- The backend running at `http://localhost:8080`.

## Run locally

From this directory:

```bash
bun install
bun run dev
```

Open `http://localhost:3000` in a browser.

Useful commands:

```bash
bun run lint
bun run build
bun run start
```

## Architecture

```text
app/page.tsx
  └── useChat hook
        └── chat service
              ├── Axios client: standard JSON request
              └── Fetch: Server-Sent Event stream
                    └── FastAPI at :8080/api/v1
```

### Key files

- `app/page.tsx` renders the interactive chat page and manages the composer.
- `hooks/useChat.ts` owns conversation records, streaming updates, loading state, and user-facing errors.
- `services/chat.service.ts` reads the streaming API response and passes each generated-text update to the hook.
- `lib/axios.ts` provides the shared API base URL and Axios client.

## API contract

The chat UI uses `POST /api/v1/model/chat/stream` with:

```json
{ "prompt": "Once upon a time" }
```

The response is an SSE stream. Each event contains the complete generated continuation available at that point:

```text
data: {"generated_text":" there"}
```

The non-streaming `POST /api/v1/model/chat` endpoint remains available for other clients.

## Configuration

The API base URL is currently set in `lib/axios.ts`. If the backend runs on a different host or port, update `API_BASE_URL` there and configure the backend CORS origin accordingly.
