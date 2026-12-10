from __future__ import annotations

import datetime
import hashlib
import re
from decimal import Decimal, InvalidOperation

NOTES_LIMIT = 500

# SEPA clearing prefixes carry metadata, not text the user wants to read.
SEPA_PREFIX = re.compile(
    r"^(?:SVWZ|EREF|KREF|MREF|CRED|DBTR|CDTR|PURP|ABWA|ABWE|REMI)\+"
)

PAYEE_KEYS = ("payee", "applicant_name", "recipient_name", "name")
PURPOSE_KEYS = ("purpose", "remittance_information", "additional_purpose")


def _data(transaction):
    """py-fints wraps both MT940 and CAMT entries in a namedtuple with .data."""
    from collections.abc import Mapping

    data = getattr(transaction, "data", transaction)
    return data if isinstance(data, Mapping) else {}


def _text(value) -> str:
    if value is None:
        return ""
    if isinstance(value, (list, tuple)):
        value = " ".join(str(part) for part in value)
    return " ".join(str(value).split())


def _first(data, keys) -> str:
    for key in keys:
        text = _text(data.get(key))
        if text:
            return text
    return ""


def payee_of(transaction) -> str:
    data = _data(transaction)
    name = _first(data, PAYEE_KEYS)
    if name:
        return name
    purpose = SEPA_PREFIX.sub("", _first(data, PURPOSE_KEYS))
    return purpose[:120] or "Unbekannt"


def notes_of(transaction) -> str:
    data = _data(transaction)
    parts = [
        _text(data.get("booking_text")),
        SEPA_PREFIX.sub("", _first(data, PURPOSE_KEYS)),
        _text(data.get("additional_purpose")),
    ]
    return " | ".join(part for part in parts if part)[:NOTES_LIMIT]


def amount_cents(transaction) -> int | None:
    value = _data(transaction).get("amount")
    # The CAMT path wraps the value in fints.models.Amount, MT940 uses Decimal.
    value = getattr(value, "amount", value)
    if value is None:
        return None
    try:
        return int((Decimal(str(value)) * 100).quantize(Decimal("1")))
    except (InvalidOperation, ValueError):
        return None


def value_date(transaction) -> datetime.date | None:
    data = _data(transaction)
    for key in ("entry_date", "date", "value_date"):
        value = data.get(key)
        if isinstance(value, datetime.datetime):
            return value.date()
        if isinstance(value, datetime.date):
            return value
    return None


def _reference(transaction, date, cents, payee) -> str:
    data = _data(transaction)
    for key in ("bank_reference", "end_to_end_reference", "eref", "customer_reference"):
        reference = _text(data.get(key))
        if reference:
            return reference
    digest = hashlib.sha1(
        "\x01".join(
            [
                date.isoformat(),
                str(cents),
                payee,
                _first(data, PURPOSE_KEYS),
                _text(data.get("date")),
            ]
        ).encode("utf-8")
    ).hexdigest()
    return digest[:16]


def describe_skipped(transaction) -> str:
    """Shows why an entry was dropped; only the fields that decide it."""
    data = _data(transaction)
    parts = [f"type={type(transaction).__name__}"]
    for key in ("date", "entry_date", "amount", "credit_debit_indicator", "status"):
        if key in data:
            parts.append(f"{key}={data.get(key)!r}")
    if len(parts) == 1:
        parts.append(f"repr={str(transaction)[:160]}")
        parts.append(f"keys={sorted(data)}")
    return ", ".join(parts)


def to_actual(transactions) -> tuple[list[dict], list]:
    """Converts py-fints transactions into the shape actualpy/create_transaction wants."""
    converted: list[dict] = []
    skipped: list = []
    used: dict[str, int] = {}

    for transaction in transactions:
        date = value_date(transaction)
        cents = amount_cents(transaction)
        if date is None or cents is None:
            skipped.append(transaction)
            continue

        payee = payee_of(transaction)
        reference = _reference(transaction, date, cents, payee)

        # Two identical same-day entries would otherwise collide on the hash.
        seen = used.get(reference, 0)
        used[reference] = seen + 1

        converted.append(
            {
                "date": date,
                "amount": cents,
                "payee": payee,
                "imported_payee": _first(_data(transaction), PURPOSE_KEYS)[:NOTES_LIMIT]
                or None,
                "notes": notes_of(transaction) or None,
                # The bank's own reference, so the same booking can be matched
                # exactly against rows another importer wrote from CAMT/XML.
                "imported_id": reference + (f"#{seen + 1}" if seen else ""),
                "cleared": True,
            }
        )

    return converted, skipped
