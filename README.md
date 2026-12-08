# VEXORA AI

An independent, self-hostable AI service for the VEXORA ecosystem. It is designed to keep the model runtime separate from VEXORA Bot and VEXORA Security.

## Project goals

- Run without ChatGPT or Cloudflare Workers AI.
- Keep the model/runtime replaceable so the project can move from Android to a PC later.
- Provide separate authenticated client identities and policies for Bot and Security.
- Support Discord server-specific settings and isolated conversation context.
- Keep secrets out of source control.

## Important device limitation

The initial target phone has 4 GB of physical RAM. Android's virtual/extended RAM is slower storage-backed memory and is not equivalent to physical RAM. A local language model may therefore need to be very small and heavily quantized, and performance is not guaranteed. The API can be tested independently of a model first.

## Repository layout

- `backend/` — local HTTP API and model-provider adapter.
- `docs/ARCHITECTURE.md` — system design, Discord isolation, and migration path.
- `.env.example` — configuration template; never put real keys here.

## Development setup (PC)

Python 3.11 or newer is recommended.

```bash
python -m venv .venv
# Windows: .venv\\Scripts\\activate
# Linux/macOS: source .venv/bin/activate
pip install -r backend/requirements.txt
cp .env.example .env
uvicorn app.main:app --app-dir backend --host 127.0.0.1 --port 8000
```

Open `http://127.0.0.1:8000/health` to check the API.

## API

- `GET /health` — service status; does not expose secrets.
- `POST /v1/chat` — authenticated chat request.

Authentication uses `X-Vexora-Client` and `X-Vexora-API-Key`. Configure separate keys for `bot` and `security`.

Example Discord Bot request body:

```json
{
  "message": "What are the rules for this server?",
  "tenant_id": "DISCORD_GUILD_ID",
  "user_id": "DISCORD_USER_ID",
  "conversation_id": "CHANNEL_OR_THREAD_SESSION_ID",
  "settings": {
    "bot_name": "VEXORA Bot",
    "language": "de",
    "response_style": "friendly",
    "server_rules": "Trusted rules configured by this server's administrators."
  }
}
```

The API keeps a short recent context separately for each client/server/user/conversation. This memory is temporary and process-local; it is not permanent and does not synchronize between multiple API instances. The Discord Bot must load server rules from admin-controlled settings, not from normal user messages.

## Safety and privacy

- Never commit `.env`, API keys, tokens, passwords, private user data, or medical records.
- Do not expose the API directly to the public internet without TLS, a proper authentication gateway, abuse controls, and a security review.
- The initial assistant is informational. It must not diagnose medical conditions or replace emergency services or qualified professionals.
- The API does not execute arbitrary commands, access cameras, or control physical devices.
- The AI's suggestions do not grant Discord permissions; the Bot must independently authorize and execute every Discord action.

## Status

Discord request/context foundations are added, but the local model provider remains disabled by default. A compatible local model runtime and Discord-side configuration, authorization, quotas, and rate limits must be implemented and tested before public use.
