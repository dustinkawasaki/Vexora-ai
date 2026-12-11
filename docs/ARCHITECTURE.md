# VEXORA AI architecture

## Separation

VEXORA AI is an independent service. VEXORA Bot and VEXORA Security are separate clients with different API keys and different system instructions. Their conversations are never shared. The Discord-specific profile is applied only to requests authenticated as `bot`; Security does not inherit Discord server rules or tone settings.

## Components

1. Client application — a local web/mobile interface or an approved VEXORA client.
2. VEXORA AI API — authenticates the client, builds its client-specific prompt, and maintains short-lived conversation context.
3. Local inference runtime — a replaceable, self-hosted engine. It is not bundled into this API process.

The adapter targets a locally hosted OpenAI-compatible endpoint. The model can be replaced without rewriting the Bot integration.

## Discord Bot foundation

For a Discord request, the Bot should send:
- `tenant_id`: Discord server (guild) ID
- `user_id`: Discord user ID
- `conversation_id`: a stable ID for the chat/thread/session
- `settings`: trusted settings loaded from the server's admin configuration

The API scopes recent conversation context by **client + server + user + conversation**. This prevents one server or user from receiving another's chat history. Context is held in process memory only, is lost on restart, and is not shared across multiple API workers. It is not a permanent memory feature.

Bot profile options currently include language (German/English), response style (friendly/concise/formal), display name, and server rules. Server rules must be configured by a server administrator through permission-checked Bot commands or a trusted dashboard. The Bot must never copy arbitrary user message text into the `server_rules` field. The AI can explain or suggest moderation actions, but the Discord Bot must separately check permissions and execute actions; the model cannot kick, ban, assign roles, or change server settings by itself.

For public use across many Discord servers, the Bot must validate that the guild is authorized, apply per-server/per-user quotas, rate-limit requests, and store each server's settings in a protected database. Those Discord-side controls are not yet implemented by this API foundation. Do not expose the API key to Discord users or put it in a public repository.

## Android-first path

The target phone has a Unisoc T606 and 4 GB physical RAM. Treat Android as a constrained test host:
- First verify that Python and the API run reliably.
- Keep inference disabled until a compatible Android runtime is selected.
- Test only a small quantized model after checking free storage and memory.
- Monitor heat, battery drain, background restrictions, and response speed.
- Extended/virtual RAM is not equivalent to physical RAM.

The API scaffold alone is not a functioning AI model. A local inference runtime must be installed and configured separately.

## PC migration

Keep prompts, authentication, API routes, and configuration independent of model binaries. On a PC, install a compatible local runtime, point `VEXORA_MODEL_BASE_URL` to its loopback endpoint, and set `VEXORA_MODEL_PROVIDER=openai-compatible`. Keep model files outside Git.

## Security boundaries

- Bind to loopback for local development.
- Use different random API keys for Bot and Security.
- Never store real secrets in Git.
- Do not expose the model port publicly.
- Add TLS, gateway authentication, request quotas, audit logging, and network-level protection before remote deployment.
- No arbitrary tool execution, shell access, camera access, or physical-device control is implemented.
- Do not send sensitive medical or personal data to a public channel. This is not a medical diagnostic system.

## Hidden heartbreak support mode

The Bot client may receive a private UI hint named `ui_mode` in the `/v1/chat` response. When the user describes a breakup or heartbreak, the API can return `heartbreak`; the mode is scoped to the current Bot server/user/conversation and is not a slash command, help entry, or user-facing setting. A user can leave it by clearly changing the topic or asking to return to the normal chat.

In this mode, the assistant should respond with calm, age-appropriate empathy, listen without judgment, avoid pressure or false promises, and offer one gentle next step or question. It must not claim to be a therapist. The Security client never receives this Bot-specific mode.

The API only supplies the `ui_mode` signal. Broken-heart visuals and animation must be implemented by the trusted Bot/web/mobile interface that consumes this field; they are not rendered by the API itself. Keep animation subtle and non-intrusive, and do not display the mode publicly in Discord.
