"""Optional REST API for integrating external Python agents with CausalGuard.

Run with: uvicorn api:app --host 127.0.0.1 --port 8000
"""
from __future__ import annotations

from typing import Any

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from core.db import fetch_all, init_db
from core.gateway import DataGateway
from core.registry import get_agents
from core.seed import seed_demo_data

app = FastAPI(title="CausalGuard API", version="0.2.0", description="Local data governance gateway for AI agents")


class DataRequest(BaseModel):
    agent_id: str
    asset_name: str
    requested_fields: list[str] = Field(min_length=1, max_length=20)
    purpose: str
    limit: int = Field(default=100, ge=1, le=500)
    filters: list[dict[str, Any]] = Field(default_factory=list)


@app.on_event("startup")
def startup() -> None:
    init_db()
    seed_demo_data()


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok", "service": "CausalGuard API"}


@app.get("/agents")
def agents() -> list[dict[str, Any]]:
    return get_agents()


@app.get("/events/access")
def access_events(limit: int = 50) -> list[dict[str, Any]]:
    safe_limit = max(1, min(limit, 200))
    return fetch_all("SELECT * FROM access_events ORDER BY event_id DESC LIMIT ?", (safe_limit,))


@app.post("/gateway/request")
def gateway_request(request: DataRequest) -> dict[str, Any]:
    try:
        return DataGateway().request_data(
            request.agent_id, request.asset_name, request.requested_fields,
            request.purpose, request.filters, request.limit,
        )
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
