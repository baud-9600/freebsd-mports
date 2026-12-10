from __future__ import annotations

import logging
import os
import re
import tempfile
import time
from pathlib import Path

from fints.client import FinTS3PinTanClient, NeedTANResponse
from fints.models import SEPAAccount

TAN_POLL_SECONDS = 5


class BankAnswers(logging.Handler):
    """Keeps the failing HIRMS replies the bank sent.

    py-fints either logs them through _log_response (structured) or inside its
    debug dump of the received message, so both shapes are parsed. A rejected
    dialog otherwise surfaces as "Could not find system_id", which says nothing
    about the reason.
    """

    PAIR = re.compile(r"code = '(\d{4})',\s*text = '([^']*)'", re.S)

    def __init__(self):
        super().__init__(level=logging.DEBUG)
        self.messages: list[str] = []

    def emit(self, record):
        code = getattr(record, "fints_response_code", None)
        if code:
            text = getattr(record, "fints_response_text", "")
            self._add(str(code), text)
            return
        for code, text in self.PAIR.findall(record.getMessage()):
            self._add(code, text)

    def _add(self, code, text):
        if code.startswith(("0", "1")) or code == "9800":
            return
        entry = f"{code} {text}".strip()
        if entry not in self.messages:
            self.messages.append(entry)

    def summary(self) -> str:
        if not self.messages:
            return ""
        return "; bank says: " + ", ".join(self.messages)

# Account type codes from the FinTS UPD, see the HIUPD segment definition.
ACCOUNT_TYPES = (
    (1, 9, "Girokonto"),
    (10, 19, "Sparkonto"),
    (20, 29, "Festgeld"),
    (30, 39, "Depot"),
    (40, 49, "Kredit"),
    (50, 59, "Kreditkarte"),
    (60, 69, "Fonds"),
    (70, 79, "Bausparen"),
    (80, 89, "Versicherung"),
)


class BankError(Exception):
    pass


class TanTimeout(BankError):
    pass


def account_type_name(code) -> str:
    try:
        code = int(code)
    except (TypeError, ValueError):
        return str(code or "?")
    for low, high, name in ACCOUNT_TYPES:
        if low <= code <= high:
            return name
    return f"Typ {code}"


def is_card(code) -> bool:
    try:
        return 50 <= int(code) <= 59
    except (TypeError, ValueError):
        return False


def is_decoupled(params) -> bool:
    # The field name differs between HITANS versions; the poll number is the
    # only one that marks a decoupled procedure in all of them.
    value = getattr(params, "decoupled_max_poll_number", None)
    try:
        return value is not None and int(value) > 0
    except (TypeError, ValueError):
        return False


_is_decoupled = is_decoupled


class Bank:
    def __init__(self, config, log=print, work_dir=None):
        self.config = config
        self.log = log
        self.work_dir = work_dir or tempfile.gettempdir()
        self.client: FinTS3PinTanClient | None = None

    def __enter__(self):
        self.answers = BankAnswers()
        self._logger = logging.getLogger("fints")
        self._old_level = self._logger.level
        # The bank's reply codes only appear at debug level.
        self._logger.setLevel(logging.DEBUG)
        self._logger.addHandler(self.answers)

        # A persisted system id lets the bank tie the dialog to the client it
        # already authenticated, which is what its 90 day SCA window hangs on.
        state = Path(self.work_dir) / "client.state"
        from_data = state.read_bytes() if state.is_file() else None
        self._state_path = state

        self.client = FinTS3PinTanClient(
            self.config.bank_id,
            self.config.user_id,
            self.config.pin,
            self.config.url,
            product_id=self.config.product_id,
            product_version=self.config.product_version,
            tan_medium=self.config.tan_media,
            from_data=from_data,
        )
        # The dialog is opened in prepare(), after the TAN method is chosen:
        # py-fints refuses set_tan_mechanism while a dialog is standing.
        self._entered = False
        return self

    def __exit__(self, exc_type, exc, tb):
        try:
            if self._entered:
                self.client.__exit__(exc_type, exc, tb)
        finally:
            # Only a run that got through without an exception leaves a state
            # worth keeping; a half-finished dialog poisons the next start.
            if exc_type is None:
                try:
                    blob = self.client.deconstruct()
                    if blob:
                        state = self._state_path
                        state.write_bytes(blob)
                        state.chmod(0o640)
                        # Root writes must not lock out the periodic run, which
                        # runs as the owner of the data directory.
                        if os.geteuid() == 0:
                            owner = state.parent.stat()
                            os.chown(state, owner.st_uid, owner.st_gid)
                except Exception:
                    # A state file that cannot be written is annoying, not fatal.
                    pass
            self._logger.removeHandler(self.answers)
            self._logger.setLevel(self._old_level)

    def _open_dialog(self) -> None:
        try:
            self.client.__enter__()
            self._entered = True
        except Exception as error:
            raise BankError(f"dialog failed: {error}{self.answers.summary()}") from error

    # --- TAN -------------------------------------------------------------

    def tan_methods(self) -> dict:
        return self.client.get_tan_mechanisms()

    def prepare(self) -> str:
        try:
            # Bootstrap: fetches the bank parameters and, with them, the
            # available TAN mechanisms. Must run before the dialog opens.
            self.client.fetch_tan_mechanisms()
        except Exception as error:
            raise BankError(f"TAN method lookup failed: {error}{self.answers.summary()}") from error

        methods = self.tan_methods()
        if not methods:
            # With a restored client state the bank parameters may be absent,
            # so the advertised list is empty even though a method is set.
            if not self.config.tan_method:
                raise BankError("the bank reported no TAN method")
            chosen = str(self.config.tan_method)
            self.log(f"using the configured TAN method {chosen}")
            self.client.set_tan_mechanism(chosen)
            self._open_dialog()
            return chosen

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
                    "bank offers several TAN methods, set bank.tanMethod. Available: "
                    + self.describe_tan(methods)
                )
            chosen = decoupled[0]

        self.client.set_tan_mechanism(chosen)
        self._open_dialog()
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

        if not sys.stdin.isatty():
            raise TanTimeout(
                f"TAN required ({self._describe_challenge(challenge)}) and no terminal to enter it"
            )
        return input("TAN: ").strip()

    def _challenge_lines(self, challenge) -> list[str]:
        """Explains the challenge; photoTAN images are filed away, not printed."""
        from pathlib import Path

        matrix = getattr(challenge, "challenge_matrix", None)
        if matrix:
            mime, payload = matrix
            suffix = (mime.split("/")[-1] or "png").replace("jpeg", "jpg")
            directory = Path(self.work_dir) / "tan"
            directory.mkdir(parents=True, exist_ok=True)
            path = directory / f"challenge-{time.strftime('%Y%m%d-%H%M%S')}.{suffix}"
            path.write_bytes(payload)
            path.chmod(0o640)
            return [
                f"challenge image written to {path}",
                "open it, scan it with the TAN generator, then enter the TAN",
            ]

        hhduc = getattr(challenge, "challenge_hhduc", None)
        if hhduc:
            return [f"chipTAN code for the generator: {hhduc[:200]}"]

        text = str(getattr(challenge, "challenge", "") or "")
        # py-fints leaves the bank's HTML in place for structured challenges.
        text = re.sub(r"<br\s*/?>", "\n", text, flags=re.I)
        text = re.sub(r"<[^>]+>", " ", text)
        lines = [" ".join(line.split()) for line in text.splitlines()]
        return [line for line in lines if line] or ["see banking app"]

    def _describe_challenge(self, challenge) -> str:
        lines = self._challenge_lines(challenge)
        return " / ".join(lines)[:160]

    def _solve_tan(self, challenge):
        """Answers a TAN challenge and keeps answering until the bank is happy.

        py-fints both raises and returns NeedTANResponse depending on the call,
        so callers hand it over as a value.
        """
        deadline = time.monotonic() + self.config.tan_timeout
        while True:
            if getattr(challenge, "decoupled", False):
                self.log("approval needed, confirm it in the banking app")
                if time.monotonic() > deadline:
                    raise TanTimeout(f"no approval after {self.config.tan_timeout}s") from None
                time.sleep(TAN_POLL_SECONDS)
                answer = ""
            else:
                for line in self._challenge_lines(challenge):
                    self.log(line)
                answer = self._prompt(challenge)

            try:
                result = self.client.send_tan(challenge, answer)
            except NeedTANResponse as again:
                challenge = again
                continue

            if isinstance(result, NeedTANResponse):
                challenge = result
                continue
            return result

    def _run(self, call):
        """Runs a client call and carries a TAN approval through."""
        try:
            result = call()
        except NeedTANResponse as challenge:
            result = challenge
        except BankError:
            raise
        except Exception as error:
            raise BankError(f"{error}{self.answers.summary()}") from error

        if isinstance(result, NeedTANResponse):
            return self._solve_tan(result)
        return result

    # --- data ------------------------------------------------------------

    def accounts(self) -> list[dict]:
        """Merges the UPD list (includes card accounts) with the SEPA list.

        Only the SEPA list carries the BIC, which the statement commands need.
        """
        info = self._run(self.client.get_information).get("accounts", [])
        sepa = {}
        for account in self._run(self.client.get_sepa_accounts):
            sepa[(account.iban or account.accountnumber or "").upper()] = account

        merged = []
        for entry in info:
            iban = (entry.get("iban") or "").upper() or None
            number = str(entry.get("account_number") or "")
            merged.append(
                {
                    "iban": iban,
                    "account_number": number or None,
                    "type": entry.get("type"),
                    "type_name": account_type_name(entry.get("type")),
                    "currency": entry.get("currency"),
                    "product": entry.get("product_name"),
                    "sepa": sepa.get(iban or number.upper()),
                }
            )
        return merged

    def _expand(self, item):
        """Unpacks what py-fints returns for the CAMT path.

        Some statements come back as nested containers: a list holding the
        raw camt.052 document (or a list of Nones for empty touchdown slots)
        instead of ready-made transactions.
        """
        from fints.camt_parser import camt053_to_dict
        from fints.models import Transaction as FinTsTransaction

        if isinstance(item, (list, tuple)):
            for sub in item:
                yield from self._expand(sub)
        elif isinstance(item, (bytes, bytearray)):
            head = bytes(item[:512])
            if b"<Document" in head or b"<?xml" in bytes(item[:64]):
                for entry in camt053_to_dict(bytes(item)):
                    yield FinTsTransaction(entry)
        elif item is not None:
            yield item

    def transactions(self, entry: dict, start, end) -> list:
        account = entry.get("sepa")
        number = entry.get("account_number") or ""

        if account is not None:
            raw = self._run(lambda: self.client.get_transactions(account, start, end))
            transactions = list(self._expand(raw))
            if transactions:
                return transactions

        if is_card(entry.get("type")):
            self.log(f"{number}: using the credit card command")
            if account is None:
                account = SEPAAccount(
                    iban=entry.get("iban") or "",
                    bic="",
                    accountnumber=number,
                    subaccount=None,
                    blz=self.config.bank_id,
                )
            return self._run(
                lambda: self.client.get_credit_card_transactions(
                    account, number, start, end
                )
            )

        if account is None:
            raise BankError(f"{number}: the bank offers no statement access for this account")
        return []
