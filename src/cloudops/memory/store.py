"""SQLite-backed history and preference store."""

from __future__ import annotations

import sqlite3
import threading
from pathlib import Path


class HistoryStore:
    def __init__(self, path: str = ":memory:") -> None:
        if path != ":memory:":
            Path(path).parent.mkdir(parents=True, exist_ok=True)
        self._lock = threading.Lock()
        self.connection = sqlite3.connect(path, check_same_thread=False)
        self.connection.execute(
            "create table if not exists preferences (name text primary key, value text)"
        )
        self.connection.execute(
            """
            create table if not exists runs (
                run_id text primary key,
                created_at text not null,
                updated_at text not null,
                status text not null,
                request text not null,
                selected_provider text,
                estimated_cost_usd real,
                payload_json text not null
            )
            """
        )
        self.connection.commit()

    def set_preference(self, name: str, value: str) -> None:
        with self._lock:
            self.connection.execute("insert or replace into preferences values (?, ?)", (name, value))
            self.connection.commit()

    def get_preference(self, name: str) -> str | None:
        with self._lock:
            row = self.connection.execute("select value from preferences where name = ?", (name,)).fetchone()
            return row[0] if row else None

    def delete_preference(self, name: str) -> None:
        with self._lock:
            self.connection.execute("delete from preferences where name = ?", (name,))
            self.connection.commit()

    def save_run(
        self,
        run_id: str,
        created_at: str,
        updated_at: str,
        status: str,
        request: str,
        selected_provider: str | None,
        estimated_cost_usd: float | None,
        payload_json: str,
    ) -> None:
        with self._lock:
            self.connection.execute(
                """
                insert or replace into runs (
                    run_id, created_at, updated_at, status, request,
                    selected_provider, estimated_cost_usd, payload_json
                ) values (?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    run_id,
                    created_at,
                    updated_at,
                    status,
                    request,
                    selected_provider,
                    estimated_cost_usd,
                    payload_json,
                ),
            )
            self.connection.commit()

    def get_run_payload(self, run_id: str) -> str | None:
        with self._lock:
            row = self.connection.execute(
                "select payload_json from runs where run_id = ?", (run_id,)
            ).fetchone()
            return row[0] if row else None

    def list_run_payloads(self, limit: int = 50) -> list[str]:
        with self._lock:
            rows = self.connection.execute(
                "select payload_json from runs order by updated_at desc limit ?", (limit,)
            ).fetchall()
            return [row[0] for row in rows]
