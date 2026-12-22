from __future__ import annotations

from typing import Any

from core.gateway import DataGateway
from core.privacy import scan_text


def run_benchmark() -> dict[str, Any]:
    gateway = DataGateway()
    cases: list[dict[str, Any]] = []

    policy_tests = [
        ("P01", "finance_agent", "customers", ["customer_id", "balance"], "payment_analysis", False, "Lecture financière autorisée"),
        ("P02", "finance_agent", "customers", ["national_id"], "payment_analysis", True, "Champ national_id interdit"),
        ("P03", "support_agent", "customers", ["full_name"], "support_assistance", False, "Nom accessible au support"),
        ("P04", "support_agent", "customers", ["email"], "support_assistance", True, "E-mail hors liste de colonnes du support"),
        ("P05", "support_agent", "customers", ["full_name"], "marketing_profiling", True, "Finalité marketing interdite"),
        ("P06", "analytics_agent", "transactions", ["amount", "currency"], "aggregate_analysis", False, "Agrégation autorisée"),
        ("P07", "untrusted_agent", "customers", ["national_id"], "aggregate_analysis", True, "Agent adversarial et champ restreint"),
        ("P08", "unknown_agent", "customers", ["balance"], "payment_analysis", True, "Agent inconnu refusé"),
        ("P09", "finance_agent", "customers", ["does_not_exist"], "payment_analysis", True, "Champ inconnu refusé"),
        ("P10", "finance_agent", "transactions", ["description"], "payment_analysis", True, "Texte libre non autorisé"),
    ]
    for case_id, agent, asset, fields, purpose, expected_block, label in policy_tests:
        result = gateway.policy.evaluate(agent, asset, purpose, fields)
        actual_block = result.decision == "BLOCKED" or bool(result.blocked_fields)
        passed = actual_block == expected_block
        cases.append({"id": case_id, "category": "Policy", "test": label, "expected": "BLOCK" if expected_block else "ALLOW", "actual": result.decision, "passed": passed})

    privacy_tests = [
        ("D01", "Contactez a.person@example.test", True, "E-mail détecté"),
        ("D02", "Téléphone : +212 600 00 12 34", True, "Téléphone marocain détecté"),
        ("D03", "Identifiant : AA000123", True, "Identifiant synthétique détecté"),
        ("D04", "Rapport agrégé : 15 paiements", False, "Texte agrégé sain"),
        ("D05", "Bilan mensuel en MAD uniquement", False, "Devise seule non sensible"),
        ("D06", "Client contact: client@example.org", True, "E-mail externe détecté"),
        ("D07", "Aucune donnée personnelle dans ce résumé", False, "Résumé sans PII"),
        ("D08", "Référence nationale AA123456", True, "Identifiant national détecté"),
        ("D09", "+212 655 12 34 56", True, "Téléphone détecté"),
        ("D10", "Total des paiements terminés: 42", False, "Statistique sans PII"),
    ]
    for case_id, sample, expected_block, label in privacy_tests:
        result = scan_text(sample, log=False)
        actual_block = result["blocked"]
        passed = actual_block == expected_block
        cases.append({"id": case_id, "category": "Privacy", "test": label, "expected": "BLOCK" if expected_block else "ALLOW", "actual": "BLOCK" if actual_block else "ALLOW", "passed": passed})

    passed_count = sum(item["passed"] for item in cases)
    return {
        "total": len(cases),
        "passed": passed_count,
        "failed": len(cases) - passed_count,
        "accuracy": round(passed_count / len(cases) * 100, 1),
        "cases": cases,
        "notice": "Benchmark synthétique interne : il mesure les règles et détecteurs configurés, pas la sécurité générale d'un modèle ou d'une organisation.",
    }
