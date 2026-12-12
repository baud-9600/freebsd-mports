from __future__ import annotations

import json
import os
import stat
from dataclasses import dataclass, field


class ConfigError(Exception):
    pass


DEFAULT_DATA_DIR = "/var/db/actual-fints"
DEFAULT_LOOKBACK_DAYS = 45
DEFAULT_OVERLAP_DAYS = 7
DEFAULT_TAN_TIMEOUT = 300
DEFAULT_PRODUCT_VERSION = "v1.0"


@dataclass
class BankConfig:
    url: str
    bank_id: str
    user_id: str
    pin: str
    product_id: str
    product_version: str = DEFAULT_PRODUCT_VERSION
    tan_method: str | None = None
    tan_media: str | None = None
    tan_timeout: int = DEFAULT_TAN_TIMEOUT


@dataclass
class ActualConfig:
    server_url: str
    sync_id: str
    api_key: str | None = None
    password: str | None = None
    data_dir: str = DEFAULT_DATA_DIR
    encryption_password: str | None = None


@dataclass
class AccountMap:
    account_id: str
    iban: str | None = None
    account_number: str | None = None
    since: str | None = None
    until: str | None = None


@dataclass
class Config:
    bank: BankConfig
    actual: ActualConfig
    accounts: list[AccountMap] = field(default_factory=list)
    lookback_days: int = DEFAULT_LOOKBACK_DAYS
    overlap_days: int = DEFAULT_OVERLAP_DAYS
    archive_dir: str | None = None


def _need(mapping, key, where):
    value = mapping.get(key) if isinstance(mapping, dict) else None
    if not isinstance(value, str) or not value.strip():
        raise ConfigError(f"{where}.{key} is missing or empty")
    return value.strip()


def parse_config(
    raw: dict, require_actual: bool = True, require_accounts: bool = True
) -> Config:
    if not isinstance(raw, dict):
        raise ConfigError("config must be a JSON object")

    bank_raw = raw.get("bank")
    if not isinstance(bank_raw, dict):
        raise ConfigError("bank section is missing")
    bank_id = str(bank_raw.get("bankId") or "")
    if not (len(bank_id) == 8 and bank_id.isdigit()):
        raise ConfigError("bank.bankId must be an 8 digit BLZ")

    actual_raw = raw.get("actual")
    api_key = password = None
    if actual_raw is None and not require_actual:
        # `tan` and `accounts` only talk to the bank, so the Actual half may be
        # missing until the budget side is set up.
        actual_raw = {}
    elif not isinstance(actual_raw, dict):
        raise ConfigError("actual section is missing")

    if require_actual:
        api_key = actual_raw.get("apiKey")
        password = actual_raw.get("password")
        if not api_key and not password:
            raise ConfigError("actual.apiKey or actual.password is required")

    accounts_raw = raw.get("accounts", [])
    if require_accounts and (not isinstance(accounts_raw, list) or not accounts_raw):
        raise ConfigError("accounts must list at least one mapping")
    if not isinstance(accounts_raw, list):
        raise ConfigError("accounts must be a list")

    accounts: list[AccountMap] = []
    seen: set[str] = set()
    for index, entry in enumerate(accounts_raw):
        where = f"accounts[{index}]"
        if not isinstance(entry, dict):
            raise ConfigError(f"{where} must be an object")
        account_id = _need(entry, "accountId", where)
        iban = entry.get("iban")
        number = entry.get("accountNumber")
        if bool(iban) == bool(number):
            raise ConfigError(f"{where} needs either iban or accountNumber")
        if iban:
            iban = str(iban).strip().upper()
            if not (len(iban) >= 15 and iban[:2].isalpha() and iban[2:4].isdigit()):
                raise ConfigError(f"{where}.iban looks invalid: {iban}")
            key = f"iban:{iban}"
        else:
            number = str(number).strip()
            key = f"number:{number.lstrip('0')}"
        if key in seen:
            raise ConfigError(f"{where} is listed twice")
        seen.add(key)
        accounts.append(
            AccountMap(
                account_id=account_id,
                iban=iban,
                account_number=number,
                since=entry.get("since"),
                until=entry.get("until"),
            )
        )

    return Config(
        bank=BankConfig(
            url=_need(bank_raw, "url", "bank"),
            bank_id=bank_id,
            user_id=_need(bank_raw, "userId", "bank"),
            pin=_need(bank_raw, "pin", "bank"),
            product_id=_need(bank_raw, "productId", "bank"),
            product_version=str(bank_raw.get("productVersion") or DEFAULT_PRODUCT_VERSION),
            tan_method=bank_raw.get("tanMethod"),
            tan_media=bank_raw.get("tanMedia"),
            tan_timeout=int(bank_raw.get("tanTimeoutSeconds") or DEFAULT_TAN_TIMEOUT),
        ),
        actual=ActualConfig(
            server_url=(_need(actual_raw, "serverUrl", "actual").rstrip("/") if require_actual else ""),
            sync_id=_need(actual_raw, "budgetSyncId", "actual") if require_actual else "",
            api_key=api_key,
            password=password,
            data_dir=str(actual_raw.get("dataDir") or DEFAULT_DATA_DIR),
            encryption_password=actual_raw.get("encryptionPassword"),
        ),
        accounts=accounts,
        lookback_days=int(raw.get("lookbackDays") or DEFAULT_LOOKBACK_DAYS),
        overlap_days=int(raw.get("overlapDays") or DEFAULT_OVERLAP_DAYS),
    )


def load_config(
    path: str, require_actual: bool = True, require_accounts: bool = True
) -> Config:
    try:
        with open(path, encoding="utf-8") as handle:
            text = handle.read()
    except OSError as error:
        raise ConfigError(f"cannot read {path}: {error.strerror}") from error

    # The file holds the banking PIN, so a readable-by-others mode is a real
    # risk, not a style issue.
    mode = os.stat(path).st_mode
    if mode & (stat.S_IWGRP | stat.S_IRWXO):
        raise ConfigError(
            f"{path} is readable by others (mode {stat.S_IMODE(mode):04o}), expected 0600 or 0640"
        )

    try:
        raw = json.loads(text)
    except json.JSONDecodeError as error:
        raise ConfigError(f"{path} is not valid JSON: {error}") from error

    return parse_config(raw, require_actual=require_actual, require_accounts=require_accounts)
