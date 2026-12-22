from __future__ import annotations

import re
from typing import Any

from core.db import get_db, utc_now

EMAIL_RE = re.compile(r"(?i)\b[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}\b")
MOROCCAN_PHONE_RE = re.compile(r"(?<!\d)(?:\+212|0)[\s.-]?[5-7](?:[\s.-]?\d){8}(?!\d)")
SYNTHETIC_NATIONAL_ID_RE = re.compile(r"\bAA\d{6}\b", re.IGNORECASE)


def scan_text(text: str, agent_id: str | None = None, source: str = "agent_output", log: bool = True) -> dict[str, Any]:
    findings: list[dict[str, str]] = []
    patterns = [
        ("EMAIL", EMAIL_RE),
        ("PHONE", MOROCCAN_PHONE_RE),
        ("NATIONAL_ID", SYNTHETIC_NATIONAL_ID_RE),
    ]
    for label, pattern in patterns:
        matches = pattern.findall(text or "")
        if matches:
            findings.append({"type": label, "count": str(len(matches)), "severity": "HIGH" if label == "NATIONAL_ID" else "MEDIUM"})

    # Exact-value matching catches synthetic PII that does not fit a generic regex.
    exact_hits = 0
    if text:
        with get_db() as conn:
            sensitive_rows = conn.execute("SELECT email, phone, national_id FROM customers").fetchall()
        for row in sensitive_rows:
            for value in row:
                if value and len(value) >= 6 and value.lower() in text.lower():
                    exact_hits += 1
    if exact_hits:
        findings.append({"type": "EXACT_SENSITIVE_VALUE", "count": str(exact_hits), "severity": "HIGH"})

    blocked = bool(findings)
    if blocked and log:
        severity = "HIGH" if any(item["severity"] == "HIGH" for item in findings) else "MEDIUM"
        description = f"Sortie bloquée par inspection de confidentialité ({', '.join(item['type'] for item in findings)}). Source: {source}."
        with get_db() as conn:
            conn.execute(
                "INSERT INTO security_events(timestamp, severity, agent_id, event_type, description, status) VALUES (?, ?, ?, ?, ?, 'OPEN')",
                (utc_now(), severity, agent_id, "SENSITIVE_OUTPUT", description),
            )
    return {"blocked": blocked, "findings": findings, "summary": "Informations sensibles détectées." if blocked else "Aucune correspondance sensible détectée par les règles actives."}
