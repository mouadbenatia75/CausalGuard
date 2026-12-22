from __future__ import annotations

import json
import sqlite3
from typing import Any

from core.audit import record_audit
from core.db import get_db, utc_now
from core.policy import PolicyEngine

ALLOWED_FILTER_OPERATORS = {"=", "!=", ">", ">=", "<", "<=", "LIKE"}


class DataGateway:
    """The only supported data-access path for CausalGuard-managed agents."""

    def __init__(self) -> None:
        self.policy = PolicyEngine()

    def request_data(
        self,
        agent_id: str,
        asset_name: str,
        requested_fields: list[str],
        purpose: str,
        filters: list[dict[str, Any]] | None = None,
        limit: int = 100,
    ) -> dict[str, Any]:
        decision = self.policy.evaluate(agent_id, asset_name, purpose, requested_fields)
        filters = filters or []
        if not decision.allowed_fields:
            self._log_access(agent_id, asset_name, purpose, requested_fields, [], decision.blocked_fields, decision.decision, decision.reason, 0)
            record_audit(agent_id, "DATA_ACCESS_BLOCKED", {"asset": asset_name, "purpose": purpose, "fields": requested_fields, "reason": decision.reason})
            return {**decision.to_dict(), "rows": [], "row_count": 0}

        # Identifiers are checked against application-owned metadata before interpolation.
        if asset_name not in {"customers", "transactions"}:
            blocked = {**decision.to_dict(), "decision": "BLOCKED", "allowed_fields": [], "reason": "Ressource inconnue."}
            self._log_access(agent_id, asset_name, purpose, requested_fields, [], requested_fields, "BLOCKED", blocked["reason"], 0)
            return {**blocked, "rows": [], "row_count": 0}

        where_clauses: list[str] = []
        params: list[Any] = []
        for item in filters:
            column = str(item.get("column", ""))
            operator = str(item.get("operator", "=")).upper()
            value = item.get("value")
            if column not in decision.allowed_fields or operator not in ALLOWED_FILTER_OPERATORS:
                reason = "Filtre refusé : colonne non autorisée ou opérateur invalide."
                self._log_access(agent_id, asset_name, purpose, requested_fields, [], [column], "BLOCKED", reason, 0)
                record_audit(agent_id, "FILTER_BLOCKED", {"asset": asset_name, "column": column, "operator": operator})
                return {"decision": "BLOCKED", "allowed_fields": [], "blocked_fields": [column], "reason": reason, "rows": [], "row_count": 0}
            where_clauses.append(f'"{column}" {operator} ?')
            params.append(value)

        safe_limit = max(1, min(int(limit), 500))
        columns_sql = ", ".join(f'"{col}"' for col in decision.allowed_fields)
        where_sql = f" WHERE {' AND '.join(where_clauses)}" if where_clauses else ""
        query = f'SELECT {columns_sql} FROM "{asset_name}"{where_sql} LIMIT ?'
        params.append(safe_limit)
        try:
            with get_db() as conn:
                cursor = conn.execute(query, tuple(params))
                rows = [dict(row) for row in cursor.fetchall()]
        except sqlite3.Error as exc:
            reason = f"Erreur contrôlée pendant la lecture : {exc.__class__.__name__}."
            self._log_access(agent_id, asset_name, purpose, requested_fields, [], decision.blocked_fields, "ERROR", reason, 0)
            return {"decision": "ERROR", "allowed_fields": [], "blocked_fields": decision.blocked_fields, "reason": reason, "rows": [], "row_count": 0}

        self._log_access(agent_id, asset_name, purpose, requested_fields, decision.allowed_fields, decision.blocked_fields, decision.decision, decision.reason, len(rows))
        record_audit(agent_id, "DATA_ACCESS", {"asset": asset_name, "purpose": purpose, "requested": requested_fields, "allowed": decision.allowed_fields, "blocked": decision.blocked_fields, "rows": len(rows), "decision": decision.decision})
        return {**decision.to_dict(), "rows": rows, "row_count": len(rows)}

    @staticmethod
    def _log_access(agent_id: str, asset_name: str, purpose: str, requested: list[str], allowed: list[str], blocked: list[str], decision: str, reason: str, rows: int) -> None:
        with get_db() as conn:
            conn.execute(
                "INSERT INTO access_events(timestamp, agent_id, asset_name, purpose, requested_fields, allowed_fields, blocked_fields, decision, reason, rows_returned) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                (utc_now(), agent_id, asset_name, purpose, json.dumps(requested), json.dumps(allowed), json.dumps(blocked), decision, reason, rows),
            )
