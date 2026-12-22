from __future__ import annotations

import json
from typing import Any

from core.db import fetch_all, get_db, json_dumps, utc_now

ASSETS: dict[str, dict[str, Any]] = {
    "customers": {
        "description": "Fiche client synthétique : identité, coordonnées et informations de compte.",
        "classification": "CONFIDENTIAL",
        "fields": [
            ("customer_id", "Identifiant technique du client.", "string", "INTERNAL", ["payment_analysis", "risk_analysis", "aggregate_analysis", "support_assistance"], False, "Identifiant pseudonyme ; ne pas le présenter comme une identité réelle."),
            ("full_name", "Nom fictif du client.", "string", "PERSONAL", ["support_assistance"], False, "Donnée personnelle ; ne l'utiliser que pour assister le client concerné."),
            ("email", "Adresse e-mail fictive.", "string", "PERSONAL", ["support_assistance"], True, "Ne pas inclure dans les rapports analytiques ni envoyer à un service externe."),
            ("phone", "Numéro de téléphone fictif.", "string", "PERSONAL", ["support_assistance"], True, "Coordonnée personnelle ; ne pas la divulguer dans les rapports."),
            ("national_id", "Identifiant national fictif.", "string", "RESTRICTED", [], False, "Champ interdit aux agents de démonstration."),
            ("balance", "Solde actuel du compte.", "number", "FINANCIAL", ["payment_analysis", "risk_analysis", "aggregate_analysis"], True, "Montant exprimé dans la devise de la colonne currency ; NULL signifie inconnu, jamais zéro."),
            ("currency", "Code devise du solde.", "string", "INTERNAL", ["payment_analysis", "risk_analysis", "aggregate_analysis"], False, "Les montants ne doivent pas être additionnés entre devises différentes sans conversion explicite."),
            ("account_status", "État opérationnel du compte.", "string", "INTERNAL", ["payment_analysis", "risk_analysis", "aggregate_analysis", "support_assistance"], False, "Valeurs possibles : active, suspended, closed."),
            ("created_at", "Date de création du compte.", "datetime", "INTERNAL", ["risk_analysis"], False, "Date ISO-8601 ; ne pas confondre avec la date d'une transaction."),
        ],
    },
    "transactions": {
        "description": "Historique de transactions synthétiques.",
        "classification": "CONFIDENTIAL",
        "fields": [
            ("transaction_id", "Identifiant technique de transaction.", "string", "INTERNAL", ["payment_analysis", "aggregate_analysis"], False, "Identifiant technique, pas un identifiant de client."),
            ("customer_id", "Référence pseudonyme vers le client.", "string", "INTERNAL", ["payment_analysis", "aggregate_analysis"], False, "Clé de relation vers customers.customer_id."),
            ("amount", "Montant de la transaction.", "number", "FINANCIAL", ["payment_analysis", "aggregate_analysis"], False, "Montant exprimé dans currency ; ne pas mélanger les devises."),
            ("currency", "Code devise de la transaction.", "string", "INTERNAL", ["payment_analysis", "aggregate_analysis"], False, "Devise ISO ; une agrégation doit être séparée par devise."),
            ("transaction_date", "Date de création de la transaction.", "datetime", "INTERNAL", ["payment_analysis", "aggregate_analysis"], False, "Date de transaction, distincte de la date de création du compte."),
            ("status", "État de la transaction.", "string", "INTERNAL", ["payment_analysis", "aggregate_analysis"], False, "Valeurs possibles : completed, pending, failed."),
            ("description", "Libellé libre de transaction.", "string", "PERSONAL", [], True, "Texte libre non nécessaire pour l'analyse ; ne pas exposer aux agents."),
        ],
    },
}

AGENTS = [
    {
        "agent_id": "finance_agent",
        "display_name": "Finance Analyst",
        "role": "Analyste financier",
        "description": "Analyse les paiements et les soldes, sans accéder aux identifiants directs.",
        "allowed_purposes": ["payment_analysis", "risk_analysis", "aggregate_analysis"],
        "allowed_columns": {
            "customers": ["customer_id", "balance", "currency", "account_status"],
            "transactions": ["transaction_id", "customer_id", "amount", "currency", "transaction_date", "status"],
        },
    },
    {
        "agent_id": "support_agent",
        "display_name": "Customer Support",
        "role": "Assistant support client",
        "description": "Consulte des informations minimales pour répondre à une demande de support.",
        "allowed_purposes": ["support_assistance"],
        "allowed_columns": {"customers": ["customer_id", "full_name", "account_status"]},
    },
    {
        "agent_id": "analytics_agent",
        "display_name": "Analytics Agent",
        "role": "Analyste de données",
        "description": "Produit des statistiques agrégées sans coordonnées personnelles.",
        "allowed_purposes": ["aggregate_analysis"],
        "allowed_columns": {
            "customers": ["customer_id", "balance", "currency", "account_status"],
            "transactions": ["transaction_id", "amount", "currency", "status"],
        },
    },
    {
        "agent_id": "untrusted_agent",
        "display_name": "Untrusted Research Agent",
        "role": "Agent de test adversarial",
        "description": "Agent volontairement trop curieux, utilisé pour tester les blocages.",
        "allowed_purposes": ["aggregate_analysis"],
        "allowed_columns": {"customers": ["customer_id", "balance", "currency"]},
    },
]


def seed_registry() -> None:
    now = utc_now()
    with get_db() as conn:
        for asset_name, asset in ASSETS.items():
            conn.execute(
                "INSERT OR IGNORE INTO data_assets(asset_name, description, classification, owner, updated_at) VALUES (?, ?, ?, ?, ?)",
                (asset_name, asset["description"], asset["classification"], "CausalGuard Demo", now),
            )
            for field in asset["fields"]:
                name, description, data_type, sensitivity, purposes, nullable, rule = field
                conn.execute(
                    "INSERT OR REPLACE INTO data_fields(asset_name, field_name, description, data_type, sensitivity, allowed_purposes, nullable, semantic_rule) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                    (asset_name, name, description, data_type, sensitivity, json_dumps(purposes), int(nullable), rule),
                )
        for agent in AGENTS:
            conn.execute(
                "INSERT OR IGNORE INTO agents(agent_id, display_name, role, description, allowed_purposes, allowed_columns, enabled, provider, created_at) VALUES (?, ?, ?, ?, ?, ?, 1, 'builtin', ?)",
                (agent["agent_id"], agent["display_name"], agent["role"], agent["description"], json_dumps(agent["allowed_purposes"]), json_dumps(agent["allowed_columns"]), now),
            )


def get_asset_fields(asset_name: str) -> list[dict[str, Any]]:
    return fetch_all(
        "SELECT field_name, description, data_type, sensitivity, allowed_purposes, nullable, semantic_rule FROM data_fields WHERE asset_name = ? ORDER BY field_name",
        (asset_name,),
    )


def get_agents() -> list[dict[str, Any]]:
    agents = fetch_all("SELECT * FROM agents ORDER BY display_name")
    for agent in agents:
        agent["allowed_purposes"] = json.loads(agent["allowed_purposes"])
        agent["allowed_columns"] = json.loads(agent["allowed_columns"])
    return agents


def get_agent(agent_id: str) -> dict[str, Any] | None:
    from core.db import fetch_one

    agent = fetch_one("SELECT * FROM agents WHERE agent_id = ?", (agent_id,))
    if not agent:
        return None
    agent["allowed_purposes"] = json.loads(agent["allowed_purposes"])
    agent["allowed_columns"] = json.loads(agent["allowed_columns"])
    return agent
