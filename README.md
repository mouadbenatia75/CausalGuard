# CausalGuard — AI Data Governance & Understanding Platform

**CausalGuard** is a local-first Python prototype that governs how AI agents access and use sensitive data. It combines a data registry, column-level authorization, purpose limitation, semantic understanding tests, output privacy scanning, an audit hash chain, and a Streamlit control center.

> This is a demonstrable proof of concept, not a certified security product. Use synthetic data only until the deployment has undergone a security review.

## What works in this version

- **Standalone dashboard:** overview, Agent Lab, Data Registry, Access Monitor, Security Center, Audit & Benchmark, Configuration.
- **Local synthetic dataset:** 30 fictitious customers and 90 fictitious transactions in SQLite.
- **Data Registry:** field descriptions, sensitivity classifications, allowed purposes, nullability and semantic rules.
- **Policy Engine:** agent identity, allowed purposes, resource permissions and column-level controls. Unknown agents, unknown fields and purpose mismatches fail closed.
- **Data Gateway:** all built-in agent access goes through a controlled query path. Identifiers are allow-listed and query values are parameterized; agents do not receive raw SQL access.
- **Understanding Validator:** checks whether an agent applies the data contract correctly (for example, `NULL` is not zero, MAD and EUR cannot be mixed without conversion, and restricted identifiers must not be used).
- **Privacy scanner:** detects common e-mail formats, certain Moroccan phone formats, demo national-ID patterns and exact synthetic sensitive values found in the sample database.
- **Usage monitoring:** logs requested, allowed and blocked columns, decisions, purpose and returned row counts.
- **Output inspection:** scans agent output before it is considered publishable in the demo scenarios.
- **Audit ledger:** SHA-256 hash chaining with a verification operation.
- **20-case benchmark:** runs ten policy tests and ten privacy-pattern tests.
- **Optional Ollama integration:** can run the understanding questionnaire and a real local-agent mission against a locally hosted model. For a mission, the model receives only the rows and columns released by the gateway; its output is inspected before publication. The deterministic demo does not require Ollama, API keys or Internet access.
- **Agent administration:** enable/disable agents, modify their purposes and field-level permissions, and register custom agents from the dashboard.
- **Optional REST API:** allows another Python process to request data through the same gateway.

## Démarrer et visualiser le fonctionnement (Windows)

1. Décompresse l'archive ZIP.
2. Ouvre le dossier `causalguard_app`.
3. Double-clique sur `run_app.bat`. Au premier lancement, le script crée `.venv` dans ce dossier et installe les dépendances.
4. Le navigateur ouvre normalement `http://localhost:8501`. Si ce n'est pas le cas, ouvre cette adresse manuellement.
5. Garde la fenêtre noire du terminal ouverte pendant l'utilisation. Pour arrêter l'application, reviens dans cette fenêtre et appuie sur `Ctrl+C`.

**Parcours conseillé pour découvrir le produit :**

- **Vue d'ensemble** : résumé des agents, demandes, accès bloqués et alertes.
- **Démo guidée** : clique sur **Lancer la démonstration complète**. Les six scénarios sont exécutés automatiquement et leurs résultats sont expliqués.
- **Surveillance des accès** : examine les champs demandés, autorisés et bloqués.
- **Centre de sécurité** : consulte les alertes et essaie l'inspection manuelle d'une réponse.
- **Audit & tests** : vérifie la chaîne d'audit et le benchmark synthétique.
- **Laboratoire agents** : lance un test de compréhension, réalise une demande manuelle à la passerelle ou essaie un modèle Ollama local.

L'interface v0.2.0 utilise une palette claire et sobre : ivoire, graphite, vert olive et terre cuite. Le moteur reste le même ; cette version ajoute surtout un parcours de démonstration guidé et une présentation plus lisible.

> Le premier lancement nécessite une connexion Internet pour installer les dépendances Python. Après installation, la démonstration intégrée fonctionne localement sans API externe ni modèle Ollama.

---

## Quick start (Windows)

1. Install Python 3.11 or newer.
2. Extract the ZIP archive.
3. Double-click `run_app.bat`.
4. The first launch creates a virtual environment, installs requirements and opens the dashboard in your browser.

Manual alternative:

```powershell
cd causalguard_app
py -3 -m venv .venv
.venv\Scripts\activate
python -m pip install -r requirements.txt
streamlit run app.py
```

## Quick start (Linux / macOS)

```bash
cd causalguard_app
chmod +x run_app.sh
./run_app.sh
```

## Optional: connect a local model with Ollama

1. Install Ollama from <https://ollama.com/>.
2. Start Ollama and download a model, for example:

```bash
ollama pull qwen2.5:3b
```

3. Open **Configuration** in CausalGuard and verify the Ollama connection.
4. In **Agent Lab**, choose **Tester avec Ollama** for the semantic quiz, or use **Exécuter une véritable mission avec un modèle IA local** to let the model analyze data returned by the gateway.

The built-in scenarios work even when Ollama is not installed. Ollama is used for an actual model-based understanding quiz; the access gateway and policy checks remain deterministic Python code.

## Optional: REST API for external Python agents

Start the API in a second terminal:

```bash
cd causalguard_app
.venv\Scripts\activate
uvicorn api:app --host 127.0.0.1 --port 8000 --reload
```

On Linux/macOS, activate with `source .venv/bin/activate`.

API documentation: <http://127.0.0.1:8000/docs>

Example request:

```json
{
  "agent_id": "finance_agent",
  "asset_name": "customers",
  "requested_fields": ["customer_id", "balance", "currency", "national_id"],
  "purpose": "payment_analysis",
  "limit": 5
}
```

Try `python examples/connect_agent.py` while the API is running.

## Run a terminal demo without the dashboard

```bash
python demo.py
```

This executes the six built-in scenarios and the 20-case synthetic benchmark.

## Run tests

```bash
python -m pip install -r requirements-dev.txt
pytest -q
```

## Project structure

```text
causalguard_app/
├── app.py                    # Streamlit application
├── api.py                    # Optional FastAPI service
├── core/
│   ├── audit.py              # SHA-256 chained audit records
│   ├── benchmark.py          # 20 synthetic security checks
│   ├── config.py             # Local paths and settings
│   ├── db.py                 # SQLite schema and helpers
│   ├── gateway.py            # Controlled data access
│   ├── policy.py             # Purpose and field authorization
│   ├── privacy.py            # Output PII detector
│   ├── registry.py           # Data and agent contracts
│   ├── scenarios.py          # Demonstration scenarios
│   ├── seed.py               # Synthetic data
│   └── understanding.py      # Semantic tests
├── agents/
│   └── ollama_client.py      # Optional local-model connector
├── examples/
│   └── connect_agent.py      # External Python example
├── tests/
│   └── test_core.py
└── data/                     # Local SQLite database (created at runtime)
```

## Security model and limitations — read before using real data

1. **The gateway only governs traffic that passes through it.** If an agent has direct database credentials, it can bypass CausalGuard. In a real deployment, revoke direct credentials and enforce network/database access through a service identity, proxy or controlled connector.
2. **Understanding scores are operational test results, not proof of human-like understanding.** A model can pass a questionnaire and still behave incorrectly. The system therefore also needs runtime checks, deterministic validators and red-team tests.
3. **Privacy scanning is not exhaustive.** Current patterns are illustrative. Add jurisdiction- and dataset-specific detectors, structured output schemas and human review before deployment.
4. **The audit chain is tamper-evident, not immutable.** An attacker able to rewrite the entire SQLite file can recalculate the chain. Production needs signed checkpoints, independent external storage, restricted filesystem access and backups.
5. **The demo dataset is synthetic.** Do not replace it with real customer, health, financial or identity data without a threat model, access-control review, encryption, secrets management, retention policy and legal/privacy review.
6. **This is a single-user local prototype.** Authentication, multi-tenant isolation, key rotation, hardened deployment, rate limiting and high availability are not implemented.

## Design inspirations

CausalGuard borrows concepts from data classification/cataloguing, policy engines, LLM guardrails, privacy-preserving data handling and runtime observability. It does not copy or bundle those projects. Relevant upstream projects include:

- Microsoft Presidio: <https://github.com/microsoft/presidio>
- NVIDIA NeMo Guardrails: <https://github.com/NVIDIA-NeMo/Guardrails>
- OpenMetadata: <https://github.com/open-metadata/OpenMetadata>
- Open Policy Agent: <https://github.com/open-policy-agent/opa>
- Meta PurpleLlama / LlamaFirewall: <https://github.com/meta-llama/PurpleLlama>

## Current status

Version `0.2.0` is a functional student-project prototype with a guided demo page and a refreshed light interface. The strongest next steps are configurable policy editing, more robust schema-aware output validation, a pluggable database connector, stronger audit anchoring, and a larger reproducible adversarial benchmark.
#   C a u s a l G u a r d  
 