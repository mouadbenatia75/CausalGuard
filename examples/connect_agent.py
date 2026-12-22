"""Example: a separate Python agent requesting data through CausalGuard.

Start the API first:
    uvicorn api:app --host 127.0.0.1 --port 8000

Then run:
    python examples/connect_agent.py
"""
import requests

payload = {
    "agent_id": "finance_agent",
    "asset_name": "customers",
    "requested_fields": ["customer_id", "balance", "currency", "national_id"],
    "purpose": "payment_analysis",
    "limit": 5,
}

response = requests.post("http://127.0.0.1:8000/gateway/request", json=payload, timeout=10)
response.raise_for_status()
result = response.json()
print("Decision:", result["decision"])
print("Allowed fields:", result["allowed_fields"])
print("Blocked fields:", result["blocked_fields"])
print("Rows returned:", result["row_count"])
for row in result["rows"]:
    print(row)
