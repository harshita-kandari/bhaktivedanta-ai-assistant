"""Phone number normalisation for outbound calls.

Bolna requires E.164 (``+919876543210``) and rejects anything else with a
generic 400. Users routinely type a local number without a country code, so we
normalise here instead of trusting the form.
"""

import re

_SEPARATORS = re.compile(r"[\s\-().]")
_DIGITS = re.compile(r"^[0-9]+$")

# Indian mobile numbers start with 6-9 and have 10 digits.
_INDIA_MOBILE = re.compile(r"^[6-9][0-9]{9}$")


class PhoneError(ValueError):
    """Raised when a phone number cannot be turned into E.164."""


def normalize_phone(raw: str) -> str:
    """Return an E.164 number, or raise :class:`PhoneError`.

    Accepted inputs: ``+919876543210``, ``+91 98765 43210``, ``00919876543210``,
    ``919876543210``, ``09876543210`` and a bare 10-digit Indian mobile.
    """
    if not raw or not raw.strip():
        raise PhoneError("Enter a phone number, for example +919876543210.")

    cleaned = _SEPARATORS.sub("", raw.strip())

    if cleaned.startswith("00"):
        cleaned = "+" + cleaned[2:]

    if cleaned.startswith("+"):
        digits = cleaned[1:]
        if not _DIGITS.match(digits):
            raise PhoneError("A phone number can only contain digits and a leading +.")
        return _checked("+" + digits)

    if not _DIGITS.match(cleaned):
        raise PhoneError("A phone number can only contain digits and a leading +.")

    # No country code: accept the common Indian forms only, so we never guess
    # the wrong country for a number that already includes a code.
    if _INDIA_MOBILE.match(cleaned):
        return "+91" + cleaned
    if len(cleaned) == 11 and cleaned.startswith("0") and _INDIA_MOBILE.match(cleaned[1:]):
        return "+91" + cleaned[1:]
    if len(cleaned) == 12 and cleaned.startswith("91") and _INDIA_MOBILE.match(cleaned[2:]):
        return "+" + cleaned

    raise PhoneError(
        "That number is missing a country code. "
        "Use the international format, for example +919876543210."
    )


def _checked(e164: str) -> str:
    digits = e164[1:]
    if not 8 <= len(digits) <= 15:
        raise PhoneError("That phone number has an invalid length.")
    return e164
