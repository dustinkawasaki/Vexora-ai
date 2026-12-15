"""A small, fully local, rule-based knowledge engine for VEXORA AI.

This is not a pretrained language model. It stores explicitly taught facts in SQLite
and retrieves them with deterministic token matching. No external AI provider is used.
"""
from __future__ import annotations

import os
import re
import sqlite3
import time
from pathlib import Path
from typing import Iterable

TEACHING_PREFIXES = ("merke dir:", "lerne:", "speichere:", "wissen:")


def _database_path() -> Path:
    return Path(os.getenv("VEXORA_KNOWLEDGE_DB", "data/vexora_knowledge.sqlite3"))


def _connect() -> sqlite3.Connection:
    path = _database_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(path, timeout=10)
    connection.execute(
        """CREATE TABLE IF NOT EXISTS facts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            client TEXT NOT NULL,
            tenant_id TEXT NOT NULL,
            user_id TEXT NOT NULL,
            subject TEXT NOT NULL,
            content TEXT NOT NULL,
            created_at INTEGER NOT NULL,
            UNIQUE(client, tenant_id, user_id, subject)
        )"""
    )
    connection.execute(
        """CREATE TABLE IF NOT EXISTS training_messages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            client TEXT NOT NULL,
            tenant_id TEXT NOT NULL,
            user_id TEXT NOT NULL,
            conversation_id TEXT NOT NULL,
            role TEXT NOT NULL CHECK(role IN ('user', 'assistant')),
            content TEXT NOT NULL,
            created_at INTEGER NOT NULL
        )"""
    )
    return connection


def _tokens(value: str) -> set[str]:
    return {
        token for token in re.findall(r"[a-z0-9äöüß]{2,}", value.casefold())
        if token not in {"was", "wer", "wie", "ist", "sind", "der", "die", "das",
                         "ein", "eine", "und", "oder", "mit", "von", "für", "bitte",
                         "kann", "mir", "über", "sich", "the", "what", "who", "how",
                         "is", "are", "the", "and", "for"}
    }


def _scope_values(scope: tuple[str, str, str, str]) -> tuple[str, str, str]:
    client, tenant_id, user_id, _conversation_id = scope
    return client, tenant_id, user_id


def teach(message: str, scope: tuple[str, str, str, str]) -> str | None:
    lowered = message.strip().casefold()
    prefix = next((p for p in TEACHING_PREFIXES if lowered.startswith(p)), None)
    if prefix is None:
        return None
    payload = message.strip()[len(prefix):].strip()
    if "=" in payload:
        subject, content = payload.split("=", 1)
    elif " - " in payload:
        subject, content = payload.split(" - ", 1)
    elif ":" in payload:
        subject, content = payload.split(":", 1)
    else:
        return "Ich brauche ein Thema und eine Erklärung. Beispiel: Merke dir: VEXORA = Meine eigene KI."
    subject, content = subject.strip(), content.strip()
    if not subject or not content:
        return "Bitte gib sowohl ein Thema als auch den dazugehörigen Inhalt an."
    if len(subject) > 120 or len(content) > 2000:
        return "Das Thema darf höchstens 120 und der Inhalt höchstens 2.000 Zeichen lang sein."
    client, tenant_id, user_id = _scope_values(scope)
    with _connect() as db:
        db.execute(
            """INSERT INTO facts(client, tenant_id, user_id, subject, content, created_at)
               VALUES(?, ?, ?, ?, ?, ?)
               ON CONFLICT(client, tenant_id, user_id, subject)
               DO UPDATE SET content=excluded.content, created_at=excluded.created_at""",
            (client, tenant_id, user_id, subject, content, int(time.time())),
        )
    return f"Gespeichert! Ich habe gelernt: {subject}. Du kannst mich später danach fragen."


def answer_from_knowledge(message: str, scope: tuple[str, str, str, str]) -> str:
    client, tenant_id, user_id = _scope_values(scope)
    query_tokens = _tokens(message)
    if not query_tokens:
        return "Schreib mir eine Frage oder bring mir Wissen bei. Zum Beispiel: Merke dir: VEXORA = Meine eigene KI."
    with _connect() as db:
        rows = db.execute(
            """SELECT subject, content FROM facts
               WHERE client=? AND tenant_id=? AND user_id=?
               ORDER BY created_at DESC LIMIT 500""",
            (client, tenant_id, user_id),
        ).fetchall()
    ranked: list[tuple[float, str, str]] = []
    normalized_query = " ".join(query_tokens)
    for subject, content in rows:
        subject_tokens = _tokens(subject)
        content_tokens = _tokens(content)
        if not subject_tokens:
            continue
        overlap = len(query_tokens & subject_tokens)
        score = overlap / max(1, len(subject_tokens))
        if subject.casefold() in message.casefold():
            score += 1.0
        if score >= 0.5 or (subject_tokens <= query_tokens):
            ranked.append((score, subject, content))
    if not ranked:
        return ("Das weiß ich noch nicht. Du kannst es mir beibringen, indem du schreibst:\n"
                "Merke dir: Thema = Erklärung\n"
                "Ich speichere das Wissen und kann es später wiederfinden.")
    ranked.sort(key=lambda item: item[0], reverse=True)
    best = ranked[:3]
    if best[0][0] < 0.5:
        return "Ich finde dazu noch kein passendes gespeichertes Wissen. Erkläre es mir mit „Merke dir: Thema = Erklärung“."
    return "\n".join(f"{subject}: {content}" for _, subject, content in best)


def list_facts(scope: tuple[str, str, str, str]) -> list[dict[str, str]]:
    client, tenant_id, user_id = _scope_values(scope)
    with _connect() as db:
        rows = db.execute(
            """SELECT subject, content FROM facts
               WHERE client=? AND tenant_id=? AND user_id=?
               ORDER BY subject COLLATE NOCASE""",
            (client, tenant_id, user_id),
        ).fetchall()
    return [{"subject": subject, "content": content} for subject, content in rows]


def append_training_message(message: str, role: str, scope: tuple[str, str, str, str]) -> None:
    """Persist one training turn, keeping only the newest 200 messages per conversation."""
    if role not in {"user", "assistant"}:
        raise ValueError("role must be user or assistant")
    client, tenant_id, user_id, conversation_id = scope
    with _connect() as db:
        db.execute(
            """INSERT INTO training_messages
               (client, tenant_id, user_id, conversation_id, role, content, created_at)
               VALUES (?, ?, ?, ?, ?, ?, ?)""",
            (client, tenant_id, user_id, conversation_id, role, message[:4000], int(time.time())),
        )
        db.execute(
            """DELETE FROM training_messages
               WHERE client=? AND tenant_id=? AND user_id=? AND conversation_id=? AND created_at<?
               """,
            (client, tenant_id, user_id, conversation_id, int(time.time()) - 30 * 24 * 60 * 60),
        )
        db.execute(
            """DELETE FROM training_messages WHERE id IN (
                 SELECT id FROM training_messages
                 WHERE client=? AND tenant_id=? AND user_id=? AND conversation_id=?
                 ORDER BY id DESC LIMIT -1 OFFSET 200
               )""",
            (client, tenant_id, user_id, conversation_id),
        )


def get_training_messages(scope: tuple[str, str, str, str]) -> list[dict[str, str]]:
    client, tenant_id, user_id, conversation_id = scope
    with _connect() as db:
        rows = db.execute(
            """SELECT role, content FROM training_messages
               WHERE client=? AND tenant_id=? AND user_id=? AND conversation_id=? AND created_at>=?
               ORDER BY id ASC""",
            (client, tenant_id, user_id, conversation_id, int(time.time()) - 30 * 24 * 60 * 60),
        ).fetchall()
    return [{"role": role, "content": content} for role, content in rows]


def clear_training_messages(scope: tuple[str, str, str, str]) -> None:
    client, tenant_id, user_id, conversation_id = scope
    with _connect() as db:
        db.execute(
            """DELETE FROM training_messages
               WHERE client=? AND tenant_id=? AND user_id=? AND conversation_id=?""",
            (client, tenant_id, user_id, conversation_id),
        )
