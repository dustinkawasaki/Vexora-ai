# VEXORA AI architecture

## Separation

VEXORA AI is an independent service. VEXORA Bot and VEXORA Security are separate API clients with different API keys and system instructions. Their conversations are never shared. The PWA is a separate authenticated client and never receives Bot or Security API keys.

## Components

1. Client application — VEXORA AI PWA or an approved Bot/Security client.
2. VEXORA AI API — authenticates clients, builds client-specific prompts, and maintains short-lived conversation context.
3. Local inference runtime — a replaceable, self-hosted engine, separate from the API process.

## PWA

FastAPI serves the PWA at `/app/` on the same origin as the API. It uses a password configured in the server environment and a signed HttpOnly, SameSite=Strict cookie. Browser JavaScript never receives Bot or Security API keys. HTTPS is required for production deployment and secure cookies. The service worker caches only the app shell; it never caches API requests or chat responses.

## Training command

The exact command `/Ai` ends the current training session. Chat turns are buffered by client + tenant + user + conversation. The command exports one JSON review package. This is untrusted training material, not executable code or trusted system instructions. A reviewer must extract non-sensitive reusable knowledge, write tests, and approve any repository change. Buffers are process-local, limited to 200 messages, and lost on restart.

## Discord Bot

Discord requests should provide `tenant_id` (guild), `user_id`, and `conversation_id`. Server rules must come from trusted administrator configuration. The Bot must independently authorize and execute every Discord action.

## Model runtime

The adapter targets a locally hosted OpenAI-compatible endpoint. The provider remains disabled until a compatible local runtime is installed and configured. Android's extended/virtual RAM is not equivalent to physical RAM; test memory, heat, battery, and response speed before choosing a model.

## Security boundaries

- Bind to loopback for local development.
- Use separate random API keys for Bot and Security.
- Keep PWA password and session secret only in server environment variables.
- Never store real secrets in Git.
- Do not expose the model port publicly.
- Add TLS, gateway authentication, request quotas, audit logging, and network-level protection before remote deployment.
- No arbitrary tool execution, shell access, camera access, or physical-device control is implemented.
- Do not send sensitive medical or personal data to public channels. This is not a medical diagnostic system.
