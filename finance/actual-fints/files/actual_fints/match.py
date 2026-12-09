from __future__ import annotations


def normalize_number(value) -> str:
    return str(value or "").replace(" ", "").lstrip("0")


def find_account(accounts, mapping):
    """Matches a config mapping against the accounts the bank reported.

    Card accounts have no IBAN, so the account number is the fallback; the bank
    pads it to ten digits in some responses and not in others.
    """
    if mapping.iban:
        wanted = mapping.iban.replace(" ", "").upper()
        for account in accounts:
            if str(account.get("iban") or "").upper() == wanted:
                return account
        return None

    wanted = normalize_number(mapping.account_number)
    if not wanted:
        return None
    for account in accounts:
        if normalize_number(account.get("account_number")) == wanted:
            return account
    return None


def describe_accounts(accounts) -> str:
    parts = []
    for account in accounts:
        label = account.get("iban") or account.get("account_number") or "?"
        parts.append(f"{label} ({account.get('type_name') or account.get('type') or '?'})")
    return ", ".join(parts)
