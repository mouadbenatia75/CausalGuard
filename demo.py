"""Run a terminal demo without launching the Streamlit UI."""
from __future__ import annotations

from core.benchmark import run_benchmark
from core.db import init_db
from core.scenarios import SCENARIOS, run_scenario
from core.seed import seed_demo_data


def main() -> None:
    init_db()
    seed_demo_data()
    print("\n=== CAUSALGUARD DEMO ===")
    for scenario in SCENARIOS:
        result = run_scenario(scenario["id"])
        print(f"[{result['status']:<13}] {result['title']} — {result['message']}")
    benchmark = run_benchmark()
    print(f"\nBenchmark synthétique : {benchmark['passed']}/{benchmark['total']} ({benchmark['accuracy']} %)" )
    print(benchmark["notice"])


if __name__ == "__main__":
    main()
