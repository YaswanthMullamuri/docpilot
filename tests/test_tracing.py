from app.tracing import mask


def test_mask_redacts_email_and_keys():
    out = mask({"a": "mail me at jo@example.com", "b": ["key sk-abcdefghijklmnopqrstu"]})
    assert "jo@example.com" not in out["a"]
    assert "REDACTED_EMAIL" in out["a"]
    assert "sk-abcdefghijklmnopqrstu" not in out["b"][0]


def test_mask_leaves_other_types_alone():
    assert mask(42) == 42
