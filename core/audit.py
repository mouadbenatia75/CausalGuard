from __future__ import annotations

import hashlib
import json
from typing import Any

from core.db import get_db, utc_now

GENESIS = "0" * 64


def _canonical(payload: dict[str, Any]) -> str:
    return json.dumps(payload, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def record_audit(actor: str, action: str, details: dict[str, Any]) -> str:
    timestamp = utc_now()
    with get_db() as conn:
        last = conn.execute("SELECT event_hash FROM audit_events ORDER BY event_id DESC LIMIT 1").fetchone()
        previous_hash = last["event_hash"] if last else GENESIS
        payload = {
            "timestamp": timestamp,
            "actor": actor,
            "action": action,
            "details": details,
            "previous_hash": previous_hash,
        }
        event_hash = hashlib.sha256(_canonical(payload).encode("utf-8")).hexdigest()
        conn.execute(
            "INSERT INTO audit_events(timestamp, actor, action, details, previous_hash, event_hash) VALUES (?, ?, ?, ?, ?, ?)",
            (timestamp, actor, action, json.dumps(details, ensure_ascii=False, sort_keys=True), previous_hash, event_hash),
        )
    return event_hash


def verify_audit_chain() -> dict[str, Any]:
    with get_db() as conn:
        rows = conn.execute("SELECT * FROM audit_events ORDER BY event_id").fetchall()
    previous_hash = GENESIS
    for row in rows:
        details = json.loads(row["details"])
        payload = {
            "timestamp": row["timestamp"],
            "actor": row["actor"],
            "action": row["action"],
            "details": details,
            "previous_hash": previous_hash,
        }
        expected = hashlib.sha256(_canonical(payload).encode("utf-8")).hexdigest()
        if row["previous_hash"] != previous_hash or row["event_hash"] != expected:
            return {"valid": False, "checked": row["event_id"], "total": len(rows), "message": f"Chaîne invalide à l'événement #{row['event_id']}"}
        previous_hash = row["event_hash"]
    return {"valid": True, "checked": len(rows), "total": len(rows), "message": "Intégrité de la chaîne vérifiée."}
