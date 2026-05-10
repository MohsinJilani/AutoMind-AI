from __future__ import annotations

import sqlite3
import threading
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import json

class _SQLiteBaseStore:
    def __init__(self, database_path: str | Path, table_name: str):
        self.database_path = Path(database_path)
        self.database_path.parent.mkdir(parents=True, exist_ok=True)
        self.table_name = table_name
        self._lock = threading.Lock()
        self._initialize()

    def _connect(self) -> sqlite3.Connection:
        connection = sqlite3.connect(self.database_path, check_same_thread=False)
        connection.row_factory = sqlite3.Row
        return connection

    def _initialize(self) -> None:
        raise NotImplementedError


class SupportLogStore(_SQLiteBaseStore):
    def __init__(self, database_path: str | Path):
        super().__init__(database_path, "support_logs")

    def _initialize(self) -> None:
        with self._connect() as connection:
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS support_logs (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    customer_id TEXT,
                    message TEXT NOT NULL,
                    intent TEXT,
                    domain TEXT,
                    confidence REAL,
                    answer TEXT,
                    status TEXT NOT NULL,
                    escalated INTEGER NOT NULL DEFAULT 0,
                    channel TEXT,
                    created_at TEXT NOT NULL,
                    metadata TEXT
                )
                """
            )
            connection.commit()

    def log_interaction(self, payload: dict[str, Any]) -> int:
        record = {
            "customer_id": payload.get("customer_id"),
            "message": payload.get("message", ""),
            "intent": payload.get("intent"),
            "domain": payload.get("domain"),
            "confidence": payload.get("confidence"),
            "answer": payload.get("answer"),
            "status": payload.get("status", "logged"),
            "escalated": int(bool(payload.get("escalated", False))),
            "channel": payload.get("channel", "web"),
            "created_at": datetime.now(timezone.utc).isoformat(),
            "metadata": payload.get("metadata"),
        }

        with self._lock, self._connect() as connection:
            cursor = connection.execute(
                """
                INSERT INTO support_logs (
                    customer_id, message, intent, domain, confidence,
                    answer, status, escalated, channel, created_at, metadata
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    record["customer_id"],
                    record["message"],
                    record["intent"],
                    record["domain"],
                    record["confidence"],
                    record["answer"],
                    record["status"],
                    record["escalated"],
                    record["channel"],
                    record["created_at"],
                    record["metadata"],
                ),
            )
            connection.commit()
            return int(cursor.lastrowid)

    def list_logs(self, limit: int = 50) -> list[dict[str, Any]]:
        with self._connect() as connection:
            rows = connection.execute(
                """
                SELECT id, customer_id, message, intent, domain, confidence,
                       answer, status, escalated, channel, created_at, metadata
                FROM support_logs
                ORDER BY id DESC
                LIMIT ?
                """,
                (limit,),
            ).fetchall()

        return [dict(row) for row in rows]

class InteractionLogStore(_SQLiteBaseStore):
    def __init__(self, database_path: str | Path):
        super().__init__(database_path, "interaction_logs")

    def _initialize(self) -> None:
        with self._connect() as connection:
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS interaction_logs (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    query TEXT NOT NULL,
                    ai_response TEXT NOT NULL,
                    response_type TEXT NOT NULL,
                    status TEXT NOT NULL,
                    intent TEXT,
                    domain TEXT,
                    confidence REAL,
                    escalated INTEGER NOT NULL DEFAULT 0,
                    customer_id TEXT,
                    channel TEXT,
                    cars_json TEXT,
                    metadata TEXT,
                    created_at TEXT NOT NULL
                )
                """
            )
            connection.commit()

    def log_interaction(self, payload: dict[str, Any]) -> int:
        record = {
            "query": payload.get("query", payload.get("message", "")),
            "ai_response": json.dumps(payload.get("ai_response", {}), ensure_ascii=False),
            "response_type": payload.get("type", payload.get("response_type", "fallback")),
            "status": payload.get("status", "logged"),
            "intent": payload.get("intent"),
            "domain": payload.get("domain"),
            "confidence": payload.get("confidence"),
            "escalated": int(bool(payload.get("escalated", False))),
            "customer_id": payload.get("customer_id"),
            "channel": payload.get("channel", "web"),
            "cars_json": json.dumps(payload.get("cars", []), ensure_ascii=False),
            "metadata": json.dumps(payload.get("metadata"), ensure_ascii=False) if payload.get("metadata") is not None else None,
            "created_at": datetime.now(timezone.utc).isoformat(),
        }

        with self._lock, self._connect() as connection:
            cursor = connection.execute(
                """
                INSERT INTO interaction_logs (
                    query, ai_response, response_type, status, intent, domain,
                    confidence, escalated, customer_id, channel, cars_json,
                    metadata, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    record["query"],
                    record["ai_response"],
                    record["response_type"],
                    record["status"],
                    record["intent"],
                    record["domain"],
                    record["confidence"],
                    record["escalated"],
                    record["customer_id"],
                    record["channel"],
                    record["cars_json"],
                    record["metadata"],
                    record["created_at"],
                ),
            )
            connection.commit()
            return int(cursor.lastrowid)

    def list_logs(self, limit: int = 50) -> list[dict[str, Any]]:
        with self._connect() as connection:
            rows = connection.execute(
                """
                SELECT id, query, ai_response, response_type, status, intent, domain,
                       confidence, escalated, customer_id, channel, cars_json,
                       metadata, created_at
                FROM interaction_logs
                ORDER BY id DESC
                LIMIT ?
                """,
                (limit,),
            ).fetchall()

        items: list[dict[str, Any]] = []
        for row in rows:
            item = dict(row)
            item["ai_response"] = json.loads(item["ai_response"])
            item["cars"] = json.loads(item.pop("cars_json") or "[]")
            metadata = item.get("metadata")
            if metadata:
                try:
                    item["metadata"] = json.loads(metadata)
                except json.JSONDecodeError:
                    item["metadata"] = metadata
            items.append(item)

        return items

class SupportLogStore:
    def __init__(self, database_path: str | Path):
        self.database_path = Path(database_path)
        self.database_path.parent.mkdir(parents=True, exist_ok=True)
        self._lock = threading.Lock()
        self._initialize()

    def _connect(self) -> sqlite3.Connection:
        connection = sqlite3.connect(self.database_path, check_same_thread=False)
        connection.row_factory = sqlite3.Row
        return connection

    def _initialize(self) -> None:
        with self._connect() as connection:
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS support_logs (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    customer_id TEXT,
                    message TEXT NOT NULL,
                    intent TEXT,
                    domain TEXT,
                    confidence REAL,
                    answer TEXT,
                    status TEXT NOT NULL,
                    escalated INTEGER NOT NULL DEFAULT 0,
                    channel TEXT,
                    created_at TEXT NOT NULL,
                    metadata TEXT
                )
                """
            )
            connection.commit()

    def log_interaction(self, payload: dict[str, Any]) -> int:
        record = {
            "customer_id": payload.get("customer_id"),
            "message": payload.get("message", ""),
            "intent": payload.get("intent"),
            "domain": payload.get("domain"),
            "confidence": payload.get("confidence"),
            "answer": payload.get("answer"),
            "status": payload.get("status", "logged"),
            "escalated": int(bool(payload.get("escalated", False))),
            "channel": payload.get("channel", "web"),
            "created_at": datetime.now(timezone.utc).isoformat(),
            "metadata": payload.get("metadata"),
        }

        with self._lock, self._connect() as connection:
            cursor = connection.execute(
                """
                INSERT INTO support_logs (
                    customer_id, message, intent, domain, confidence,
                    answer, status, escalated, channel, created_at, metadata
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    record["customer_id"],
                    record["message"],
                    record["intent"],
                    record["domain"],
                    record["confidence"],
                    record["answer"],
                    record["status"],
                    record["escalated"],
                    record["channel"],
                    record["created_at"],
                    record["metadata"],
                ),
            )
            connection.commit()
            return int(cursor.lastrowid)

    def list_logs(self, limit: int = 50) -> list[dict[str, Any]]:
        with self._connect() as connection:
            rows = connection.execute(
                """
                SELECT id, customer_id, message, intent, domain, confidence,
                       answer, status, escalated, channel, created_at, metadata
                FROM support_logs
                ORDER BY id DESC
                LIMIT ?
                """,
                (limit,),
            ).fetchall()

        return [dict(row) for row in rows]
