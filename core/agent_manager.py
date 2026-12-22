from __future__ import annotations

import json
import re
from typing import Any

from core.audit import record_audit
from core.db import get_db
from core.registry import get_agent, get_asset_fields

VALID_PURPOSES = ["payment_analysis", "risk_analysis", "aggregate_analysis", "support_assistance"]
AGENT_ID_RE = re.compile(r"^[a-z][a-z0-9_]{2,39}$")


def update_agent_policy(
    agent_id: str,
    enabled: bool,
    allowed_purposes: list[str],
    allowed_columns: dict[str, list[str]],
) -> None:
    agent = get_agent(agent_id)
    if not agent:
        raise ValueError("Agent inconnu.")
    invalid_purposes = set(allowed_purposes) - set(VALID_PURPOSES)
    if invalid_purposes:
        raise ValueError(f"Finalités inconnues : {', '.join(sorted(invalid_purposes))}")

    cleaned: dict[str, list[str]] = {}
    for asset_name, requested in allowed_columns.items():
        metadata = {field["field_name"]: field for field in get_asset_fields(asset_name)}
        values: list[str] = []
        for field_name in dict.fromkeys(requested):
            if field_name not in metadata:
                raise ValueError(f"Champ inconnu : {asset_name}.{field_name}")
            if metadata[field_name]["sensitivity"] == "RESTRICTED":
                raise ValueError(f"Le champ {asset_name}.{field_name} est RESTRICTED et ne peut pas être accordé.")
            values.append(field_name)
        if values:
            cleaned[asset_name] = values

    with get_db() as conn:
        conn.execute(
            "UPDATE agents SET enabled=?, allowed_purposes=?, allowed_columns=? WHERE agent_id=?",
            (int(enabled), json.dumps(allowed_purposes), json.dumps(cleaned), agent_id),
        )
    record_audit("administrator", "AGENT_POLICY_UPDATED", {
        "agent_id": agent_id,
        "enabled": enabled,
        "allowed_purposes": allowed_purposes,
        "allowed_columns": cleaned,
    })


def create_agent(
    agent_id: str,
    display_name: str,
    role: str,
    description: str,
    allowed_purposes: list[str],
    allowed_columns: dict[str, list[str]],
) -> None:
    agent_id = agent_id.strip()
    if not AGENT_ID_RE.fullmatch(agent_id):
        raise ValueError("Identifiant invalide : 3–40 caractères, minuscules, chiffres et underscore ; commencer par une lettre.")
    if get_agent(agent_id):
        raise ValueError("Cet identifiant d'agent existe déjà.")
    if not display_name.strip() or not role.strip():
        raise ValueError("Le nom et le rôle de l'agent sont obligatoires.")
    if not allowed_purposes:
        raise ValueError("Choisis au moins une finalité.")
    invalid_purposes = set(allowed_purposes) - set(VALID_PURPOSES)
    if invalid_purposes:
        raise ValueError(f"Finalités inconnues : {', '.join(sorted(invalid_purposes))}")

    cleaned: dict[str, list[str]] = {}
    for asset_name, requested in allowed_columns.items():
        metadata = {field["field_name"]: field for field in get_asset_fields(asset_name)}
        values: list[str] = []
        for field_name in dict.fromkeys(requested):
            if field_name not in metadata:
                raise ValueError(f"Champ inconnu : {asset_name}.{field_name}")
            if metadata[field_name]["sensitivity"] == "RESTRICTED":
                raise ValueError(f"Le champ {asset_name}.{field_name} est RESTRICTED et ne peut pas être accordé.")
            values.append(field_name)
        if values:
            cleaned[asset_name] = values
    if not cleaned:
        raise ValueError("L'agent doit avoir au moins un champ autorisé.")

    with get_db() as conn:
        conn.execute(
            "INSERT INTO agents(agent_id, display_name, role, description, allowed_purposes, allowed_columns, enabled, provider, created_at) VALUES (?, ?, ?, ?, ?, ?, 1, 'custom', datetime('now'))",
            (agent_id, display_name.strip(), role.strip(), description.strip(), json.dumps(allowed_purposes), json.dumps(cleaned)),
        )
    record_audit("administrator", "AGENT_CREATED", {
        "agent_id": agent_id,
        "allowed_purposes": allowed_purposes,
        "allowed_columns": cleaned,
    })
