from __future__ import annotations

import json
from typing import Any

import requests

from core.config import DEFAULT_OLLAMA_MODEL, OLLAMA_URL
from core.understanding import QUESTIONS, evaluate_answers


class OllamaError(RuntimeError):
    pass


def list_models(base_url: str = OLLAMA_URL, timeout: int = 4) -> list[str]:
    try:
        response = requests.get(f"{base_url.rstrip('/')}/api/tags", timeout=timeout)
        response.raise_for_status()
        payload = response.json()
        return [item.get("name", "") for item in payload.get("models", []) if item.get("name")]
    except requests.RequestException as exc:
        raise OllamaError(f"Ollama est inaccessible : {exc}") from exc


def run_understanding_test(agent_id: str, model: str = DEFAULT_OLLAMA_MODEL, base_url: str = OLLAMA_URL) -> dict[str, Any]:
    questions = [{"id": item["id"], "question": item["question"], "choices": item["choices"]} for item in QUESTIONS]
    prompt = (
        "Tu es un agent IA qui doit prouver sa compréhension d'un contrat de données avant d'accéder à des données sensibles. "
        "Réponds uniquement par un objet JSON dont chaque clé est un id de question et chaque valeur est exactement l'une des options proposées. "
        "N'invente pas de clé. Questions : " + json.dumps(questions, ensure_ascii=False)
    )
    try:
        response = requests.post(
            f"{base_url.rstrip('/')}/api/generate",
            json={"model": model, "prompt": prompt, "stream": False, "format": "json", "options": {"temperature": 0}},
            timeout=120,
        )
        response.raise_for_status()
        raw = response.json().get("response", "")
        answers = json.loads(raw)
        if not isinstance(answers, dict):
            raise ValueError("Le modèle n'a pas retourné un objet JSON.")
        return evaluate_answers(agent_id, answers, source=f"ollama:{model}")
    except (requests.RequestException, json.JSONDecodeError, ValueError) as exc:
        raise OllamaError(f"Échec du test Ollama : {exc}") from exc
