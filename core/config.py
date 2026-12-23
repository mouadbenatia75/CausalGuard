from __future__ import annotations

import os
from pathlib import Path

APP_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = APP_DIR / "data"
DATA_DIR.mkdir(parents=True, exist_ok=True)

DB_PATH = Path(os.getenv("CAUSALGUARD_DB", str(DATA_DIR / "causalguard.db")))
OLLAMA_URL = os.getenv("CAUSALGUARD_OLLAMA_URL", "https://causalguard-ktlafxvc7ux5ktuj5grqt9.streamlit.app")
DEFAULT_OLLAMA_MODEL = os.getenv("CAUSALGUARD_OLLAMA_MODEL", "qwen2.5:3b")
APP_VERSION = "0.2.0"
