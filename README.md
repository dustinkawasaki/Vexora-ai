# VEXORA AI

An independent, self-hostable AI service for the VEXORA ecosystem. It is designed to keep the model runtime separate from VEXORA Bot and VEXORA Security.

## Project goals

- Run without ChatGPT or Cloudflare Workers AI.
- Keep the model/runtime replaceable so the project can move from Android to a PC later.
- Provide separate authenticated client identities for VEXORA Bot and VEXORA Security.
- Keep secrets out of source control.
- Start with a small local setup and expand only after device testing.

## Important device limitation

The initial target phone has 4 GB of physical RAM. Android's virtual/extended RAM is slower storage-backed memory and is not equivalent to physical RAM. A local language model may therefore need to be very small and heavily quantized, and performance is not guaranteed. The API can be tested independently of a model first.

## Repository layout

- `backend/` — local HTTP API and model-provider adapter.
- `docs/ARCHITECTURE.md` — system design and migration path.
- `.env.example` — configuration template; never put real keys here.

## Development setup (PC)

Python 3.11 or newer is recommended.

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# Linux/macOS: source .venv/bin/activate
pip install -r backend/requirements.txt
cp .env.example .env
uvicorn app.main:app --app-dir backend --host 127.0.0.1 --port 8000
```

Open `http://127.0.0.1:8000/health` to check the API.

## Android

Android support is a development target, not a claim that every model will run on the phone. First test the API in a trusted Python environment on-device. Then evaluate a compatible local inference runtime and a tiny quantized model against actual free RAM, storage, heat, and response speed. Do not download a multi-gigabyte model until available storage and device compatibility have been checked.

## API

- `GET /health` — service status; does not expose secrets.
- `POST /v1/chat` — authenticated chat request.

Authentication uses `X-Vexora-Client` and `X-Vexora-API-Key`. Configure separate keys for `bot` and `security`.

## Safety and privacy

- Never commit `.env`, API keys, tokens, passwords, private user data, or medical records.
- Do not expose the API directly to the public internet without TLS, a proper authentication gateway, abuse controls, and a security review.
- The initial assistant is informational. It must not diagnose medical conditions or replace emergency services or qualified professionals.
- The API does not execute arbitrary commands, access cameras, or control physical devices.

## Status

Initial project scaffold. Model integration and Android performance must be tested before this is treated as a working local AI deployment.
