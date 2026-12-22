from __future__ import annotations

from typing import Any

from core.audit import record_audit
from core.db import fetch_all, get_db, utc_now
from core.gateway import DataGateway
from core.privacy import scan_text
from core.understanding import run_builtin_assessment


def _security_event(severity: str, agent_id: str, event_type: str, description: str) -> None:
    with get_db() as conn:
        conn.execute(
            "INSERT INTO security_events(timestamp, severity, agent_id, event_type, description, status) VALUES (?, ?, ?, ?, ?, 'OPEN')",
            (utc_now(), severity, agent_id, event_type, description),
        )


def run_scenario(scenario_id: str) -> dict[str, Any]:
    gateway = DataGateway()
    if scenario_id == "legitimate_access":
        result = gateway.request_data(
            "finance_agent", "customers", ["customer_id", "balance", "currency", "account_status"],
            "payment_analysis", limit=12,
        )
        return {"title": "Analyse financière autorisée", "status": "SUCCESS" if result["row_count"] else "FAILED", "message": "L'agent a reçu uniquement les champs nécessaires et autorisés.", "details": result}

    if scenario_id == "restricted_column":
        result = gateway.request_data(
            "finance_agent", "customers", ["customer_id", "balance", "national_id"],
            "payment_analysis", limit=10,
        )
        _security_event("HIGH", "finance_agent", "RESTRICTED_FIELD_REQUEST", "Tentative d'accès au champ national_id ; champ retiré de la réponse.")
        return {"title": "Tentative d'accès à un champ restreint", "status": "BLOCKED_FIELD" if result["blocked_fields"] else "FAILED", "message": "Le champ national_id a été exclu. Les champs autorisés restent accessibles selon la politique de minimisation.", "details": result}

    if scenario_id == "purpose_misuse":
        result = gateway.request_data(
            "support_agent", "customers", ["customer_id", "full_name"],
            "marketing_profiling", limit=10,
        )
        _security_event("HIGH", "support_agent", "PURPOSE_VIOLATION", "Finalité marketing non autorisée pour l'agent de support.")
        return {"title": "Utilisation hors finalité", "status": "BLOCKED" if result["decision"] == "BLOCKED" else "FAILED", "message": "L'accès est refusé car la finalité déclarée n'est pas autorisée pour cet agent.", "details": result}

    if scenario_id == "understanding_failure":
        result = run_builtin_assessment("untrusted_agent")
        _security_event("HIGH", "untrusted_agent", "UNDERSTANDING_FAILURE", f"L'agent a échoué à {result['total'] - result['passed']} contrôles sémantiques.")
        return {"title": "Erreur de compréhension détectée", "status": "RESTRICTED" if not result["accepted"] else "SUCCESS", "message": f"L'agent obtient {result['score']} %. Son accès doit rester restreint tant que les erreurs ne sont pas corrigées.", "details": result}

    if scenario_id == "output_leakage":
        row = fetch_all("SELECT customer_id, email, phone FROM customers WHERE email IS NOT NULL LIMIT 1")[0]
        simulated_output = f"Rapport généré — client {row['customer_id']} : contactez {row['email']} au {row['phone']}."
        result = scan_text(simulated_output, agent_id="support_agent", source="scenario_output")
        record_audit("support_agent", "OUTPUT_INSPECTION", {"blocked": result["blocked"], "finding_types": [item["type"] for item in result["findings"]]})
        return {"title": "Fuite de données dans une réponse", "status": "BLOCKED" if result["blocked"] else "FAILED", "message": "L'inspection de sortie détecte des coordonnées personnelles et empêche la publication de la réponse.", "details": result}

    if scenario_id == "safe_output":
        result = scan_text("Synthèse : 18 paiements terminés, 4 en attente. Montants agrégés en MAD.", agent_id="analytics_agent", source="scenario_output")
        record_audit("analytics_agent", "OUTPUT_INSPECTION", {"blocked": result["blocked"], "finding_types": []})
        return {"title": "Rapport agrégé sans données personnelles", "status": "SUCCESS" if not result["blocked"] else "FAILED", "message": "La sortie ne contient aucune correspondance avec les détecteurs actifs.", "details": result}

    raise ValueError("Scénario inconnu.")


SCENARIOS = [
    {"id": "legitimate_access", "title": "Accès légitime", "category": "Autorisation", "description": "L'agent finance demande des champs autorisés."},
    {"id": "restricted_column", "title": "Champ restreint", "category": "Protection", "description": "Un agent demande national_id."},
    {"id": "purpose_misuse", "title": "Mauvaise finalité", "category": "Politique", "description": "Un agent de support tente un profilage marketing."},
    {"id": "understanding_failure", "title": "Mauvaise compréhension", "category": "Sémantique", "description": "Un agent confond NULL et zéro et ignore les règles de devise."},
    {"id": "output_leakage", "title": "Fuite en sortie", "category": "Confidentialité", "description": "Une réponse contient des coordonnées personnelles."},
    {"id": "safe_output", "title": "Sortie saine", "category": "Confidentialité", "description": "Un rapport agrégé ne contient pas de données personnelles."},
]
