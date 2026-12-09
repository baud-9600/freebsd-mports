from __future__ import annotations

import time

from fints.client import FinTS3PinTanClient, NeedTANResponse
from fints.models import SEPAAccount

TAN_POLL_SECONDS = 5


class BankError(Exception):
    pass


class TanTimeout(BankError):
    pass


def _is_decoupled(params) -> bool:
    return bool(getattr(params, "decoupled_max_status_requests", 0))


class Bank:
    def __init__(self, config, log=print):
        self.config = config
        self.log = log
        self.client: FinTS3PinTanClient | None = None

    def __enter__(self):
        self.client = FinTS3PinTanClient(
            self.config.bank_id,
            self.config.user_id,
            self.config.pin,
            self.config.url,
            product_id=self.config.product_id,
            product_version=self.config.product_version,
            tan_medium=self.config.tan_media,
        )
        self.client.__enter__()
        return self

    def __exit__(self, *exc_info):
        return self.client.__exit__(*exc_info)

    # --- TAN -------------------------------------------------------------

    def tan_methods(self) -> dict:
        return self.client.get_tan_mechanisms()

    def prepare(self) -> str:
        methods = self.tan_methods()
        if not methods:
            raise BankError("the bank reported no TAN method")

        wanted = self.config.tan_method
        if wanted:
            wanted = str(wanted)
            if wanted not in methods:
                raise BankError(
                    f"bank.tanMethod {wanted} is not offered. Available: {self.describe_tan(methods)}"
                )
            chosen = wanted
        elif len(methods) == 1:
            chosen = next(iter(methods))
        else:
            decoupled = [key for key, params in methods.items() if _is_decoupled(params)]
            if len(decoupled) != 1:
                raise BankError(
                    f"bank offers several TAN methods, set bank.tanMethod. Available: {self.describe_tan(methods)}"
                )
            chosen = decoupled[0]

        self.client.set_tan_mechanism(chosen)
        return chosen

    @staticmethod
    def describe_tan(methods) -> str:
        parts = []
        for key, params in methods.items():
            name = getattr(params, "name", "?")
            flags = "decoupled" if _is_decoupled(params) else "tan"
            parts.append(f"{key}={name} ({flags})")
        return ", ".join(parts)

    def _prompt(self, challenge) -> str:
        import sys

        prompt = getattr(challenge, "tan_request", None) or "TAN"
        if not sys.stdin.isatty():
            raise TanTimeout("TAN required and no terminal to enter it")
        return input(f"{prompt}: ").strip()

    def _run(self, call):
        """Runs a client call and carries a decoupled approval through."""
        try:
            return call()
        except NeedTANResponse as challenge:
            deadline = time.monotonic() + self.config.tan_timeout
            while True:
                if getattr(challenge, "decoupled", False):
                    self.log("approval needed, confirm it in the banking app")
                    if time.monotonic() > deadline:
                        raise TanTimeout(
                            f"no approval after {self.config.tan_timeout}s"
                        ) from None
                    time.sleep(TAN_POLL_SECONDS)
                    try:
                        return self.client.send_tan(challenge, "")
                    except NeedTANResponse as again:
                        challenge = again
                        continue

                tan = self._prompt(challenge)
                return self.client.send_tan(challenge, tan)

    # --- data ------------------------------------------------------------

    def accounts(self) -> list[dict]:
        return self.client.get_information().get("accounts", [])

    def _sepa(self, entry: dict) -> SEPAAccount:
        return SEPAAccount(
            iban=entry.get("iban") or "",
            bic=entry.get("bic") or "",
            accountnumber=str(entry.get("account_number") or ""),
            subaccount=entry.get("subaccount_number"),
            blz=self.config.bank_id,
        )

    def transactions(self, entry: dict, start, end) -> list:
        account = self._sepa(entry)
        kind = str(entry.get("type") or "").lower()
        number = str(entry.get("account_number") or "")

        transactions = self._run(lambda: self.client.get_transactions(account, start, end))
        if transactions:
            return transactions

        # Card accounts are not covered by HKKAZ/HKCAZ; the bank exposes them
        # through the separate credit card command.
        if "kreditkarte" in kind or "card" in kind:
            self.log(f"{number}: falling back to the credit card command")
            return self._run(
                lambda: self.client.get_credit_card_transactions(account, number, start, end)
            )

        return transactions
