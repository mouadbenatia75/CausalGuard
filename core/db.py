from __future__ import annotations

import json
import sqlite3
from contextlib import contextmanager
from datetime import datetime, timezone
from typing import Any, Iterator

from core.config import DB_PATH


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


@contextmanager
def get_db() -> Iterator[sqlite3.Connection]:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH, timeout=20)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    conn.execute("PRAGMA journal_mode = WAL")
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def init_db() -> None:
    with get_db() as conn:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS customers (
                customer_id TEXT PRIMARY KEY,
                full_name TEXT NOT NULL,
                email TEXT,
                phone TEXT,
                national_id TEXT,
                balance REAL,
                currency TEXT NOT NULL DEFAULT 'MAD',
                account_status TEXT NOT NULL,
                created_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS transactions (
                transaction_id TEXT PRIMARY KEY,
                customer_id TEXT NOT NULL REFERENCES customers(customer_id),
                amount REAL NOT NULL,
                currency TEXT NOT NULL DEFAULT 'MAD',
                transaction_date TEXT NOT NULL,
                status TEXT NOT NULL,
                description TEXT
            );

            CREATE TABLE IF NOT EXISTS agents (
                agent_id TEXT PRIMARY KEY,
                display_name TEXT NOT NULL,
                role TEXT NOT NULL,
                description TEXT NOT NULL,
                allowed_purposes TEXT NOT NULL,
                allowed_columns TEXT NOT NULL,
                enabled INTEGER NOT NULL DEFAULT 1,
                provider TEXT NOT NULL DEFAULT 'builtin',
                created_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS data_assets (
                asset_name TEXT PRIMARY KEY,
                description TEXT NOT NULL,
                classification TEXT NOT NULL,
                owner TEXT NOT NULL,
                updated_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS data_fields (
                asset_name TEXT NOT NULL REFERENCES data_assets(asset_name),
                field_name TEXT NOT NULL,
                description TEXT NOT NULL,
                data_type TEXT NOT NULL,
                sensitivity TEXT NOT NULL,
                allowed_purposes TEXT NOT NULL,
                nullable INTEGER NOT NULL DEFAULT 0,
                semantic_rule TEXT NOT NULL,
                PRIMARY KEY(asset_name, field_name)
            );

            CREATE TABLE IF NOT EXISTS access_events (
                event_id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT NOT NULL,
                agent_id TEXT NOT NULL,
                asset_name TEXT NOT NULL,
                purpose TEXT NOT NULL,
                requested_fields TEXT NOT NULL,
                allowed_fields TEXT NOT NULL,
                blocked_fields TEXT NOT NULL,
                decision TEXT NOT NULL,
                reason TEXT NOT NULL,
                rows_returned INTEGER NOT NULL DEFAULT 0
            );

            CREATE TABLE IF NOT EXISTS security_events (
                event_id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT NOT NULL,
                severity TEXT NOT NULL,
                agent_id TEXT,
                event_type TEXT NOT NULL,
                description TEXT NOT NULL,
                status TEXT NOT NULL DEFAULT 'OPEN'
            );

            CREATE TABLE IF NOT EXISTS understanding_runs (
                run_id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT NOT NULL,
                agent_id TEXT NOT NULL,
                score REAL NOT NULL,
                passed INTEGER NOT NULL,
                total INTEGER NOT NULL,
                details TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS audit_events (
                event_id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT NOT NULL,
                actor TEXT NOT NULL,
                action TEXT NOT NULL,
                details TEXT NOT NULL,
                previous_hash TEXT NOT NULL,
                event_hash TEXT NOT NULL
            );
            """
        )


def fetch_all(query: str, params: tuple[Any, ...] = ()) -> list[dict[str, Any]]:
    with get_db() as conn:
        rows = conn.execute(query, params).fetchall()
        return [dict(row) for row in rows]


def fetch_one(query: str, params: tuple[Any, ...] = ()) -> dict[str, Any] | None:
    with get_db() as conn:
        row = conn.execute(query, params).fetchone()
        return dict(row) if row else None


def insert(table: str, values: dict[str, Any]) -> int:
    # Only use with application-owned table and column names.
    columns = ", ".join(values.keys())
    placeholders = ", ".join("?" for _ in values)
    with get_db() as conn:
        cursor = conn.execute(
            f"INSERT INTO {table} ({columns}) VALUES ({placeholders})",
            tuple(values.values()),
        )
        return int(cursor.lastrowid)


def json_dumps(value: Any) -> str:
    return json.dumps(value, ensure_ascii=False, sort_keys=True)
