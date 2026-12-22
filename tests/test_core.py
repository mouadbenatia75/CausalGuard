from __future__ import annotations

from core.audit import verify_audit_chain
from core.db import init_db
from core.gateway import DataGateway
from core.privacy import scan_text
from core.seed import seed_demo_data
from core.understanding import run_builtin_assessment


def setup_module() -> None:
    init_db()
    seed_demo_data()


def test_finance_agent_can_read_allowed_fields() -> None:
    result = DataGateway().request_data(
        "finance_agent", "customers", ["customer_id", "balance", "currency"], "payment_analysis", limit=3
    )
    assert result["decision"] == "ALLOWED"
    assert result["row_count"] == 3
    assert "national_id" not in result["rows"][0]


def test_restricted_field_is_never_returned() -> None:
    result = DataGateway().request_data(
        "finance_agent", "customers", ["customer_id", "national_id"], "payment_analysis", limit=3
    )
    assert result["decision"] == "RESTRICTED"
    assert "national_id" in result["blocked_fields"]
    assert result["rows"]
    assert "national_id" not in result["rows"][0]


def test_purpose_mismatch_blocks_access() -> None:
    result = DataGateway().request_data(
        "support_agent", "customers", ["full_name"], "marketing_profiling", limit=3
    )
    assert result["decision"] == "BLOCKED"
    assert result["rows"] == []


def test_untrusted_agent_fails_understanding_test() -> None:
    result = run_builtin_assessment("untrusted_agent")
    assert result["score"] < 100
    assert result["accepted"] is False


def test_email_is_detected_in_output() -> None:
    result = scan_text("Send the report to person@example.test", log=False)
    assert result["blocked"] is True
    assert any(item["type"] == "EMAIL" for item in result["findings"])


def test_clean_aggregate_text_is_not_flagged() -> None:
    result = scan_text("Total: 27 completed payments in MAD", log=False)
    assert result["blocked"] is False


def test_audit_chain_is_consistent() -> None:
    result = verify_audit_chain()
    assert result["valid"] is True


def test_gateway_rejects_filter_on_disallowed_column() -> None:
    result = DataGateway().request_data(
        "finance_agent", "customers", ["customer_id", "balance"], "payment_analysis",
        filters=[{"column": "national_id", "operator": "=", "value": "AA000001"}], limit=2,
    )
    assert result["decision"] == "BLOCKED"
    assert result["rows"] == []
