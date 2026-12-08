from __future__ import annotations

import os
import secrets
from typing import Literal

import httpx
from dotenv import load_dotenv
from fastapi import Depends, FastAPI, Header, HTTPException, status
from pydantic import BaseModel, Field

load_dotenv()

app = FastAPI(title="VEXORA AI", version="0.1.0")

CLIENT_KEYS = {
    "bot": os.getenv("VEXORA_BOT_API_KEY", ""),
    "security": os.getenv("VEXORA_SECURITY_API_KEY", ""),
}
PROVIDER = os.getenv("VEXORA_MODEL_PROVIDER", "disabled").lower()
MODEL_BASE_URL = os.getenv("VEXORA_MODEL_BASE_URL", "http://127.0.0.1:8080").rstrip("/")
MODEL_NAME = os.getenv("VEXORA_MODEL_NAME", "local-model")
REQUEST_TIMEOUT = float(os.getenv("VEXORA_REQUEST_TIMEOUT_SECONDS", "45"))


class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=4000)


class ChatResponse(BaseModel):
    client: Literal["bot", "security"]
    response: str
    provider: str


async def authenticate(
    x_vexora_client: str = Header(alias="X-Vexora-Client"),
    x_vexora_api_key: str = Header(alias="X-Vexora-API-Key"),
) -> str:
    client = x_vexora_client.strip().lower()
    if client not in CLIENT_KEYS:
        raise HTTPException(status_code=401, detail="Invalid client")
    expected = CLIENT_KEYS[client]
    if not expected or expected.startswith("replace-with-"):
        raise HTTPException(status_code=503, detail="API key is not configured")
    if not secrets.compare_digest(expected, x_vexora_api_key):
        raise HTTPException(status_code=401, detail="Invalid credentials")
    return client


@app.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok", "provider": PROVIDER}


@app.post("/v1/chat", response_model=ChatResponse)
async def chat(payload: ChatRequest, client: str = Depends(authenticate)) -> ChatResponse:
    if PROVIDER != "openai-compatible":
        raise HTTPException(
            status_code=503,
            detail="No local model provider is configured. The API is running, but inference is disabled.",
        )

    body = {
        "model": MODEL_NAME,
        "messages": [
            {
                "role": "system",
                "content": (
                    "You are VEXORA AI, an informational assistant. "
                    "Do not claim access to cameras, sensors, accounts, or physical devices. "
                    "Do not diagnose medical conditions or replace emergency services."
                ),
            },
            {"role": "user", "content": payload.message},
        ],
        "temperature": 0.4,
    }

    try:
        async with httpx.AsyncClient(timeout=REQUEST_TIMEOUT) as session:
            result = await session.post(f"{MODEL_BASE_URL}/v1/chat/completions", json=body)
            result.raise_for_status()
            data = result.json()
            answer = data["choices"][0]["message"]["content"]
    except (httpx.HTTPError, KeyError, IndexError, TypeError, ValueError):
        raise HTTPException(status_code=502, detail="Local model runtime returned an invalid response") from None

    return ChatResponse(client=client, response=str(answer), provider=PROVIDER)
