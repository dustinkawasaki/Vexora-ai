# VEXORA AI architecture

## Separation

VEXORA AI is its own service. VEXORA Bot and VEXORA Security are clients, not parts of the model runtime. They authenticate with different API keys. Conversation history is not shared between clients in this initial version.

## Components

1. Client application — a local web/mobile interface or an approved VEXORA client.
2. VEXORA AI API — validates client identity and forwards requests to the configured model adapter.
3. Local inference runtime — a replaceable, self-hosted engine. It is not bundled into this API process.

The first adapter targets a locally hosted OpenAI-compatible endpoint. This allows the model runtime to be replaced without rewriting client authentication.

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
