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

## Chat and training

Chat normally and teach VEXORA several things in one conversation. When the training round is finished, send exactly `/Ai` (one slash, capital A, lowercase i). VEXORA exports one JSON review package containing the conversation's user and assistant messages. The package is data, not executable code. Review it and extract only reusable, non-sensitive knowledge before adding it to trusted project files.

Training buffers are temporary, isolated by client, tenant, user, and conversation, limited to 200 messages, and lost when the server restarts. Do not include passwords, API keys, private personal details, or sensitive records.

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
