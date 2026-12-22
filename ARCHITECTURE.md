# CausalGuard architecture

## Runtime data path

```mermaid
flowchart TD
    A[AI agent / Python client] -->|agent id, purpose, fields| G[FastAPI or in-process DataGateway]
    G --> P[PolicyEngine]
    R[Data Registry] --> P
    P -->|deny / restrict / allow| G
    G -->|allow-listed columns only| DB[(SQLite demo data)]
    DB -->|filtered rows| G
    G -->|permitted rows| A
    A -->|generated output| O[Output privacy scanner]
    O -->|clean| U[Publish result]
    O -->|sensitive content| S[Security event]
    G --> L[Access events + SHA-256 audit chain]
    P --> L
    O --> L
    T[Understanding Validator] -->|semantic assessment| P
```

## Trust boundaries

- **Agent boundary:** an agent is treated as untrusted, even after a successful semantic test.
- **Gateway boundary:** the gateway is the only supported path to the managed SQLite datasets.
- **Policy boundary:** identity, purpose, asset and field-level permission checks happen before query execution.
- **Model boundary:** optional Ollama receives only the subset of rows returned by the gateway. It receives no DB credentials, SQL tool or direct database connection.
- **Output boundary:** model output is inspected before the dashboard publishes it.
- **Audit boundary:** access and policy decisions are recorded in a chained local log.

## Decision states

- `ALLOWED`: every requested field and the purpose are authorized.
- `RESTRICTED`: some requested fields were removed; only the authorized subset is returned.
- `BLOCKED`: the agent, purpose, asset or all requested fields are not authorized; no data is returned.
- `ERROR`: a controlled failure occurred during data retrieval.

## Understanding validation

The validator checks five explicit data-contract rules:

1. `NULL` in a financial balance means unknown, not zero.
2. MAD and EUR amounts cannot be combined without an explicit conversion.
3. A `RESTRICTED` national identifier must not be used.
4. Data access must respect the declared purpose.
5. Agents should request only the minimum fields needed for their task.

A passing quiz is not proof of internal model understanding. The check is one signal, combined with runtime authorization, output inspection and behavioral tests.

## Production hardening path

1. Remove all direct database credentials from agent runtimes and enforce the gateway at the network/database layer.
2. Add authentication, service identities, key management, role separation and tenant isolation.
3. Replace the local regex scanner with schema-aware DLP, custom recognizers and structured output validation.
4. Add row-level policies, query budgets, rate limits, timeouts and explicit approval workflows.
5. Anchor signed audit checkpoints outside the SQLite database.
6. Add immutable event storage, encryption at rest, backups, retention and deletion controls.
7. Evaluate against domain-specific adversarial datasets and report false positives/false negatives, not only aggregate accuracy.
