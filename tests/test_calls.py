import pytest
from pydantic import ValidationError

from app.api.schemas import CallPlaceRequest
from app.core.phone import PhoneError, normalize_phone


def test_call_language_accepts_hindi() -> None:
    request = CallPlaceRequest(recipient_phone_number="+919876543210", language="hi")
    assert request.language == "hi"


def test_call_language_rejects_unknown() -> None:
    with pytest.raises(ValidationError):
        CallPlaceRequest(recipient_phone_number="+919876543210", language="fr")


@pytest.mark.parametrize(
    ("raw", "expected"),
    [
        ("+919876543210", "+919876543210"),
        ("+91 98765 43210", "+919876543210"),
        ("+91-98765-43210", "+919876543210"),
        ("9876543210", "+919876543210"),
        ("09876543210", "+919876543210"),
        ("919876543210", "+919876543210"),
        ("00919876543210", "+919876543210"),
        ("+1 (555) 010-9999", "+15550109999"),
    ],
)
def test_normalize_phone(raw: str, expected: str) -> None:
    assert normalize_phone(raw) == expected


@pytest.mark.parametrize("raw", ["", "12345", "abcdefghij", "+", "5550109999"])
def test_normalize_phone_rejects(raw: str) -> None:
    with pytest.raises(PhoneError):
        normalize_phone(raw)
