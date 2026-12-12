from app.anonymizer import protect_text
from app.response_validator import inspect_response

def test_email_is_replaced():
    protected, entities, mapping = protect_text("Write to alex@example.com", "replace")
    assert "alex@example.com" not in protected
    assert "[EMAIL_ADDRESS_1]" in protected
    assert len(entities) >= 1
    assert mapping["[EMAIL_ADDRESS_1]"] == "alex@example.com"

def test_redaction_removes_email():
    protected, _, _ = protect_text("Write to alex@example.com", "redact")
    assert "alex@example.com" not in protected
    assert "[REDACTED]" in protected

def test_response_validator_flags_email():
    warnings = inspect_response("Contact me at test@example.com")
    assert any("EMAIL_ADDRESS" in warning for warning in warnings)
