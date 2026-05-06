from __future__ import annotations

import json
import sqlite3
from datetime import UTC, datetime
from pathlib import Path
from typing import Any


class EventStore:
    def __init__(self, path: Path) -> None:
        self.path = path

    def initialize(self) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self._connect() as db:
            db.execute(
                """
                CREATE TABLE IF NOT EXISTS events (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    created_at TEXT NOT NULL,
                    source_ip TEXT NOT NULL,
                    protocol TEXT NOT NULL,
                    summary TEXT NOT NULL,
                    payload_json TEXT NOT NULL,
                    score INTEGER NOT NULL,
                    reasons_json TEXT NOT NULL
                )
                """
            )
            db.execute("CREATE INDEX IF NOT EXISTS idx_events_created_at ON events(created_at)")

    def add_event(
        self,
        *,
        source_ip: str,
        protocol: str,
        summary: str,
        payload: dict[str, Any],
        score: int,
        reasons: list[str],
    ) -> int:
        with self._connect() as db:
            cursor = db.execute(
                """
                INSERT INTO events (
                    created_at, source_ip, protocol, summary, payload_json, score, reasons_json
                ) VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    datetime.now(UTC).isoformat(),
                    source_ip,
                    protocol,
                    summary,
                    json.dumps(payload, sort_keys=True),
                    score,
                    json.dumps(reasons),
                ),
            )
            return int(cursor.lastrowid)

    def recent(self, limit: int = 10) -> list[dict[str, Any]]:
        with self._connect() as db:
            db.row_factory = sqlite3.Row
            rows = db.execute(
                """
                SELECT id, created_at, source_ip, protocol, summary, payload_json, score, reasons_json
                FROM events
                ORDER BY id DESC
                LIMIT ?
                """,
                (limit,),
            ).fetchall()
        return [dict(row) for row in rows]

    def _connect(self) -> sqlite3.Connection:
        return sqlite3.connect(self.path)

