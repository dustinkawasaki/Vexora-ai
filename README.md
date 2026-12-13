# VEXORA AI

An independent, self-hostable AI service for the VEXORA ecosystem. It keeps the model runtime separate from VEXORA Bot and VEXORA Security.

## Repository layout

- `backend/` — local HTTP API and model-provider adapter.
- `pwa/` — installable VEXORA AI web app, manifest, icon, and service worker.
- `docs/ARCHITECTURE.md` — system design and security boundaries.
- `.env.example` — configuration template; never put real keys here.

## Development setup

Python 3.11 or newer is recommended.

```bash
python -m venv .venv
# Windows: .venv\\Scripts\\activate
# Linux/macOS: source .venv/bin/activate
pip install -r backend/requirements.txt
cp .env.example .env
uvicorn app.main:app --app-dir backend --host 127.0.0.1 --port 8000
```

Open `http://127.0.0.1:8000/health` for API status and `http://127.0.0.1:8000/app/` for the PWA.

## PWA setup

Set `VEXORA_PWA_PASSWORD` and `VEXORA_PWA_SESSION_SECRET` privately in the server environment. Use a unique password and a long random session secret. Never commit these values. Serve the app over HTTPS for secure cookie protection and browser installation. The PWA login uses an HttpOnly, SameSite=Strict cookie; Bot and Security API keys are never put into browser JavaScript.

The PWA is served by FastAPI at `/app/`. A static GitHub Pages deployment alone is not enough for chat: the API and login must run on the same trusted HTTPS origin.

## Native chat and learning

The PWA uses VEXORA's own deterministic learning engine when no external model is selected. It does not call ChatGPT, Gemini, or another hosted AI model. Teach it in the chat with `Merke dir: Thema = Erklärung` (also accepts `Lerne:`, `Speichere:`, and `Wissen:`). Ask about the topic later; VEXORA retrieves matching saved facts. This first engine is a rule-based knowledge store, not a generative neural language model, so it answers only from facts it can retrieve and will say when it does not know.

Facts are stored in SQLite at `VEXORA_KNOWLEDGE_DB` (default `data/vexora_knowledge.sqlite3`) and persist across backend restarts if the host keeps that file. Keep this database on persistent storage when deploying. The chat training buffer is still temporary and isolated by client, tenant, user, and conversation, with a limit of 200 messages.

When the training round is finished, send exactly `/Ai` (one slash, capital A, lowercase i). VEXORA exports one JSON review package containing the conversation and the saved knowledge for review. The export is not executable code. Do not include passwords, API keys, private personal details, or sensitive records.

## API

- `GET /health` — service status.
- `POST /v1/chat` — authenticated chat and `/Ai` training export.
- `POST /v1/pwa/login` — creates a browser session cookie.
- `POST /v1/pwa/logout` — ends the browser session.

Bot and Security requests use `X-Vexora-Client` and `X-Vexora-API-Key`. The PWA uses its server-side password login instead.

## Model status and device limits

The model provider remains disabled by default. A compatible local inference runtime must be installed and configured before ordinary chat works. The initial phone target has limited physical RAM, so a small quantized model may be needed and performance is not guaranteed.

## Safety and privacy

- Never commit `.env`, API keys, tokens, passwords, private user data, or medical records.
- Do not expose the API publicly without HTTPS, authentication, abuse controls, and a security review.
- The assistant is informational and must not diagnose medical conditions or replace emergency services.
- The API does not execute arbitrary commands, access cameras, or control physical devices.
- The Discord Bot must independently authorize and execute every Discord action.
