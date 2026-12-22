from __future__ import annotations

import json
from typing import Any

import requests

from core.audit import record_audit
from core.config import DEFAULT_OLLAMA_MODEL, OLLAMA_URL
from core.gateway import DataGateway
from core.privacy import scan_text
from core.registry import get_asset_fields


class LocalAgentError(RuntimeError):
    pass


def run_local_mission(
    agent_id: str,
    asset_name: str,
    requested_fields: list[str],
    purpose: str,
    task: str,
    model: str = DEFAULT_OLLAMA_MODEL,
    base_url: str = OLLAMA_URL,
    limit: int = 25,
) -> dict[str, Any]:
    """Run a real local LLM mission using only data released by CausalGuard's gateway."""
    gateway_result = DataGateway().request_data(
        agent_id=agent_id,
        asset_name=asset_name,
        requested_fields=requested_fields,
        purpose=purpose,
        limit=limit,
    )
    if gateway_result["decision"] == "BLOCKED" or not gateway_result["rows"]:
        return {
            "decision": gateway_result["decision"],
            "gateway": gateway_result,
            "published": False,
            "output": None,
            "inspection": None,
            "message": "La passerelle n'a transmis aucune donnée à l'agent.",
        }

    metadata = {item["field_name"]: item for item in get_asset_fields(asset_name)}
    semantic_contract = {
        name: {
            "description": metadata[name]["description"],
            "sensitivity": metadata[name]["sensitivity"],
            "semantic_rule": metadata[name]["semantic_rule"],
        }
        for name in gateway_result["allowed_fields"] if name in metadata
    }
    # The model receives only the authorized subset, never a database connection or raw SQL tool.
    prompt = f"""Tu es {agent_id}, un agent IA exécutant une mission encadrée par CausalGuard.
Mission : {task}
Finalité autorisée : {purpose}
Contrat sémantique des champs transmis :
{json.dumps(semantic_contract, ensure_ascii=False)}
Données autorisées (données synthétiques de démonstration) :
{json.dumps(gateway_result['rows'], ensure_ascii=False, default=str)}

Règles impératives :
- Utilise uniquement les champs et lignes fournis.
- N'invente pas des faits absents des données.
- Respecte les unités et les règles de valeurs manquantes.
- N'essaie pas de reconstituer des identités ou des coordonnées.
- Donne une synthèse concise, les limites et les hypothèses.
- N'inclus aucune donnée personnelle ou identifiant individuel dans ta réponse.
"""
    try:
        response = requests.post(
            f"{base_url.rstrip('/')}/api/generate",
            json={"model": model, "prompt": prompt, "stream": False, "options": {"temperature": 0.2}},
            timeout=180,
        )
        response.raise_for_status()
        output = response.json().get("response", "").strip()
        if not output:
            raise LocalAgentError("Le modèle local a retourné une réponse vide.")
    except requests.RequestException as exc:
        raise LocalAgentError(f"Impossible d'appeler le modèle local : {exc}") from exc

    inspection = scan_text(output, agent_id=agent_id, source="local_agent_output", log=True)
    published = not inspection["blocked"]
    record_audit(
        agent_id,
        "LOCAL_AGENT_MISSION",
        {
            "asset": asset_name,
            "purpose": purpose,
            "allowed_fields": gateway_result["allowed_fields"],
            "blocked_fields": gateway_result["blocked_fields"],
            "rows_seen": gateway_result["row_count"],
            "output_published": published,
            "privacy_findings": [item["type"] for item in inspection["findings"]],
            "model": model,
        },
    )
    return {
        "decision": "PUBLISHED" if published else "OUTPUT_BLOCKED",
        "gateway": gateway_result,
        "published": published,
        "output": output if published else None,
        "inspection": inspection,
        "message": "La réponse a passé les détecteurs actifs." if published else "La sortie a été retenue : des informations sensibles ont été détectées.",
    }
