from __future__ import annotations

from dataclasses import dataclass, asdict
from typing import Any

from core.registry import get_agent, get_asset_fields


@dataclass
class PolicyDecision:
    decision: str
    allowed_fields: list[str]
    blocked_fields: list[str]
    reason: str
    severity: str = "INFO"

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


class PolicyEngine:
    """Fail-closed, column-level policy engine for the demo data gateway."""

    def evaluate(self, agent_id: str, asset_name: str, purpose: str, requested_fields: list[str]) -> PolicyDecision:
        agent = get_agent(agent_id)
        if not agent:
            return PolicyDecision("BLOCKED", [], requested_fields, "Agent inconnu.", "HIGH")
        if not agent["enabled"]:
            return PolicyDecision("BLOCKED", [], requested_fields, "Agent désactivé.", "HIGH")
        if not requested_fields:
            return PolicyDecision("BLOCKED", [], [], "Aucun champ demandé.", "MEDIUM")
        if asset_name not in agent["allowed_columns"]:
            return PolicyDecision("BLOCKED", [], requested_fields, "Cet agent n'a pas accès à cette ressource.", "HIGH")
        if purpose not in agent["allowed_purposes"]:
            return PolicyDecision("BLOCKED", [], requested_fields, f"Finalité '{purpose}' non autorisée pour cet agent.", "HIGH")

        metadata = {field["field_name"]: field for field in get_asset_fields(asset_name)}
        agent_fields = set(agent["allowed_columns"].get(asset_name, []))
        allowed: list[str] = []
        blocked: list[str] = []
        reasons: list[str] = []
        for field_name in dict.fromkeys(requested_fields):
            field = metadata.get(field_name)
            if not field:
                blocked.append(field_name)
                reasons.append(f"Champ inconnu : {field_name}.")
                continue
            import json
            permitted_purposes = json.loads(field["allowed_purposes"])
            if field_name not in agent_fields:
                blocked.append(field_name)
                reasons.append(f"Champ {field_name} absent des permissions de l'agent.")
            elif field["sensitivity"] == "RESTRICTED":
                blocked.append(field_name)
                reasons.append(f"Champ {field_name} classé RESTRICTED.")
            elif purpose not in permitted_purposes:
                blocked.append(field_name)
                reasons.append(f"Finalité non autorisée pour {field_name}.")
            else:
                allowed.append(field_name)

        if blocked and allowed:
            return PolicyDecision("RESTRICTED", allowed, blocked, "Accès partiel : les champs non autorisés ont été exclus. " + " ".join(reasons), "MEDIUM")
        if blocked:
            return PolicyDecision("BLOCKED", [], blocked, "Aucun champ demandé n'est autorisé. " + " ".join(reasons), "HIGH")
        return PolicyDecision("ALLOWED", allowed, [], "Tous les champs demandés sont autorisés.", "INFO")
