from __future__ import annotations

import argparse
import datetime
import json
import os
import sys

from . import __version__, store
from .bank import Bank, BankError, TanTimeout, is_decoupled
from .config import ConfigError, load_config
from .convert import describe_skipped, to_actual
from .match import describe_accounts, find_account

EXIT_OK = 0
EXIT_ERROR = 1
EXIT_CONFIG = 2
EXIT_BANK = 3
EXIT_TAN = 4

DEFAULT_CONFIG = "/usr/local/etc/actual-fints.json"


def log(message: str) -> None:
    stamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    print(f"{stamp} actual-fints: {message}", flush=True)


def _state_path(config) -> str:
    return os.path.join(config.actual.data_dir, "state.json")


def load_state(path: str) -> dict:
    try:
        with open(path, encoding="utf-8") as handle:
            return json.load(handle)
    except (OSError, json.JSONDecodeError):
        return {}


def save_state(path: str, state: dict) -> None:
    os.makedirs(os.path.dirname(path), mode=0o750, exist_ok=True)
    with open(path, "w", encoding="utf-8") as handle:
        json.dump(state, handle, indent=2)
        handle.write("\n")
    os.chmod(path, 0o600)


def since_for(config, mapping, options, state) -> datetime.date:
    """Start of the window: last run minus a small overlap.

    Asking only for what was added keeps the request inside the bank's recent
    data range, which is what spares the TAN.
    """
    if options.since:
        return datetime.date.fromisoformat(options.since)

    last = (state.get("last_sync") or {}).get(mapping.account_id)
    if last:
        return datetime.date.fromisoformat(last) - datetime.timedelta(days=config.overlap_days)

    if mapping.since:
        return datetime.date.fromisoformat(mapping.since)
    return datetime.date.today() - datetime.timedelta(days=config.lookback_days)


def until_for(mapping, options) -> datetime.date:
    """End of the window; defaults to today.

    A per-account `until` keeps a backfill from overlapping the range another
    sync source already covers.
    """
    if options.until:
        return datetime.date.fromisoformat(options.until)
    if mapping.until:
        return datetime.date.fromisoformat(mapping.until)
    return datetime.date.today()


def command_accounts(config, options) -> int:
    with Bank(config.bank, log, work_dir=config.actual.data_dir) as bank:
        bank.prepare()
        for entry in bank.accounts():
            print(
                "\t".join(
                    [
                        str(entry.get("iban") or "-"),
                        str(entry.get("account_number") or "-"),
                        str(entry.get("type_name") or "-"),
                        str(entry.get("currency") or "-"),
                        str(entry.get("product") or "-"),
                    ]
                )
            )
        if not bank.accounts():
            log("the bank reported no accounts")
    return EXIT_OK


def command_tan(config, options) -> int:
    with Bank(config.bank, log, work_dir=config.actual.data_dir) as bank:
        chosen = bank.prepare()
        for key, params in bank.tan_methods().items():
            decoupled = "decoupled" if is_decoupled(params) else "tan"
            name = getattr(params, "name", "?")
            print(
                "\t".join([str(key), name, decoupled, "selected" if key == chosen else ""])
            )
    return EXIT_OK


def command_actual_accounts(config, options) -> int:
    for account_id, name in store.list_accounts(config.actual):
        print("\t".join([account_id, name]))
    return EXIT_OK


def command_balance(config, options) -> int:
    ledger = dict(store.account_balances(config.actual, [m.account_id for m in config.accounts]))

    with Bank(config.bank, log, work_dir=config.actual.data_dir) as bank:
        bank.prepare()
        accounts = bank.accounts()
        for mapping in config.accounts:
            label = mapping.iban or mapping.account_number
            entry = find_account(accounts, mapping)
            if entry is None:
                log(f"{label}: not among the bank's accounts")
                continue

            balance = bank.balance(entry)
            bank_amount = None
            if balance is not None:
                value = getattr(balance, "amount", None)
                if value is None:
                    value = getattr(balance, "value", None)
                # py-fints wraps it in its own Amount(amount, currency).
                value = getattr(value, "amount", value)
                if value is not None:
                    bank_amount = int(round(float(value) * 100))

            ours = ledger.get(str(mapping.account_id))
            if bank_amount is None or ours is None:
                log(f"{label}: bank={bank_amount} ledger={ours}")
                continue

            delta = ours - bank_amount
            marker = "" if delta == 0 else f"  <-- {delta / 100:+.2f}"
            log(f"{label}: bank={bank_amount / 100:>9.2f} ledger={ours / 100:>9.2f}{marker}")
    return EXIT_OK


def command_dedupe(config, options) -> int:
    if options.undo:
        store.undo_last(config.actual, log=log)
        return EXIT_OK
    account_ids = {mapping.account_id for mapping in config.accounts}
    store.deduplicate(
        config.actual,
        account_ids,
        apply=options.apply,
        pick=options.pick,
        log=log,
    )
    return EXIT_OK


def command_undo(config, options) -> int:
    store.undo_last(config.actual, log=log)
    return EXIT_OK


def select_accounts(config, wanted) -> list:
    """Narrows the configured mappings to the ones the caller asked for.

    Accepts an IBAN, the account number, the Actual account id or its name.
    """
    if not wanted:
        return config.accounts

    names = {account_id: name for account_id, name in store.list_accounts(config.actual)}
    keys = {value.strip().lower() for value in wanted if value and value.strip()}

    chosen = []
    for mapping in config.accounts:
        candidates = {mapping.account_id.lower()}
        if mapping.iban:
            candidates.add(mapping.iban.lower())
        if mapping.account_number:
            candidates.add(mapping.account_number.lower().lstrip("0"))
        name = names.get(mapping.account_id)
        if name:
            candidates.add(name.lower())
        if candidates & keys:
            chosen.append(mapping)

    if not chosen:
        raise ConfigError(
            "no configured account matches "
            + ", ".join(sorted(keys))
            + "; known: "
            + ", ".join(
                f"{mapping.iban or mapping.account_number} ({names.get(mapping.account_id, '?')})"
                for mapping in config.accounts
            )
        )
    return chosen


def command_sync(config, options) -> int:
    month = datetime.date.today().strftime("%Y-%m")
    state_path = _state_path(config)
    state = load_state(state_path)
    selected = select_accounts(config, options.account)

    # The monthly marker exists for the periodic hook, not for a person at a
    # terminal: a manual run always does what it was asked to do.
    if (
        options.scheduled
        and not options.force
        and state.get("last_success_month") == month
    ):
        log(f"already imported for {month}, nothing to do")
        return EXIT_OK

    plan = []
    windows = {}
    ends = {}
    with Bank(config.bank, log, work_dir=config.actual.data_dir) as bank:
        bank.prepare()
        accounts = bank.accounts()
        for mapping in selected:
            label = mapping.iban or mapping.account_number
            entry = find_account(accounts, mapping)
            if entry is None:
                raise BankError(
                    f"account {label} is not among the bank's accounts. Known: {describe_accounts(accounts)}"
                )

            start = since_for(config, mapping, options, state)
            end = until_for(mapping, options)
            log(f"{label}: fetching {start.isoformat()} .. {end.isoformat()}")
            raw = bank.transactions(entry, start, end)
            transactions, skipped = to_actual(raw)
            bank_sum = sum(t["amount"] for t in transactions)
            bank_dates = sorted(t["date"] for t in transactions)
            ours = store.ledger_window(config.actual, mapping.account_id, start, end)

            def span(first, last):
                if first is None:
                    return "-"
                return f"{first.isoformat() if hasattr(first, 'isoformat') else first}..{last.isoformat() if hasattr(last, 'isoformat') else last}"

            log(
                f"{label}: bank {bank_sum / 100:>9.2f} over {len(transactions):4d} rows "
                f"({span(bank_dates[0], bank_dates[-1]) if bank_dates else '-'}), "
                f"ledger {ours['sum'] / 100:>9.2f} over {ours['count']:4d} rows "
                f"({span(ours['first'], ours['last'])}), "
                f"delta {(ours['sum'] - bank_sum) / 100:+.2f}"
            )
            if skipped:
                log(f"{label}: skipped {len(skipped)} entry/entries without usable data")
                for entry in skipped[:3]:
                    log(f"{label}: skipped {describe_skipped(entry)}")
            plan.append((mapping.account_id, transactions))
            windows[str(mapping.account_id)] = (start, end)
            ends[str(mapping.account_id)] = end

    summary = store.import_transactions(
        config.actual,
        plan,
        dry_run=options.dry_run,
        explain=options.explain,
        strict=options.strict,
        windows=windows,
        log=log,
    )
    for account_id, fetched, added, skipped, by_reference, by_amount in summary:
        log(
            f"{account_id}: {fetched} entries, {added} new, {skipped} already known "
            f"({by_reference} by bank reference, {by_amount} by amount)"
        )

    if options.dry_run:
        log("dry run, nothing recorded")
        return EXIT_OK

    # Remember where each account stands, so the next run only asks for what
    # came after it.
    last_sync = state.get("last_sync") or {}
    for account_id, end in ends.items():
        last_sync[account_id] = end.isoformat()
    state["last_sync"] = last_sync

    # A run limited to one account or a short window does not cover the month,
    # so it must not silence the monthly hook.
    if options.since or options.until or options.account:
        save_state(state_path, state)
        log("restricted run, monthly marker left alone")
        return EXIT_OK

    state["last_success_month"] = month
    save_state(state_path, state)
    log("done")
    return EXIT_OK


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="actual-fints", description=__doc__)
    parser.add_argument("--config", default=DEFAULT_CONFIG)
    parser.add_argument("--version", action="version", version=__version__)
    subparsers = parser.add_subparsers(dest="command", required=True)

    for name, help_text in (
        ("sync", "fetch FinTS statements and import them into Actual"),
        ("accounts", "list the accounts the bank delivers over FinTS"),
        ("tan", "list the TAN methods the bank offers"),
        ("actual-accounts", "list the accounts of the Actual budget"),
        ("balance", "compare the bank's balance with the ledger"),
        ("dedupe", "drop transactions that were imported twice"),
        ("undo", "undo the last dedupe run"),
    ):
        sub = subparsers.add_parser(name, help=help_text)
        sub.add_argument("--config", default=argparse.SUPPRESS)
        if name == "sync":
            sub.add_argument("--dry-run", action="store_true")
            sub.add_argument("--force", action="store_true")
            sub.add_argument("--since")
            sub.add_argument("--until")
            sub.add_argument("--explain", action="store_true")
            sub.add_argument(
                "--strict",
                action="store_true",
                help="do not treat a same-day, same-amount row as known",
            )
            sub.add_argument(
                "--scheduled",
                action="store_true",
                help="honour the once-per-month marker (used by the periodic hook)",
            )
            sub.add_argument(
                "--account",
                action="append",
                metavar="IBAN|ID|NAME",
                help="sync only this account (repeatable)",
            )
        if name == "dedupe":
            sub.add_argument("--apply", action="store_true")
            sub.add_argument("--pick", action="store_true")
            sub.add_argument("--undo", action="store_true")

    return parser


def main(argv=None) -> int:
    options = build_parser().parse_args(argv)
    try:
        config = load_config(
            options.config,
            require_actual=options.command
            in ("sync", "actual-accounts", "balance", "dedupe", "undo"),
            require_accounts=options.command in ("sync", "balance", "dedupe"),
        )
    except ConfigError as error:
        print(f"config: {error}", file=sys.stderr)
        return EXIT_CONFIG

    handlers = {
        "sync": command_sync,
        "accounts": command_accounts,
        "tan": command_tan,
        "actual-accounts": command_actual_accounts,
        "balance": command_balance,
        "dedupe": command_dedupe,
        "undo": command_undo,
    }
    try:
        return handlers[options.command](config, options)
    except ConfigError as error:
        print(f"config: {error}", file=sys.stderr)
        return EXIT_CONFIG
    except TanTimeout as error:
        print(f"bank: {error}; the next run retries", file=sys.stderr)
        return EXIT_TAN
    except (BankError, store.ActualError) as error:
        print(f"bank: {error}", file=sys.stderr)
        return EXIT_BANK
    except Exception as error:  # noqa: BLE001 - the CLI reports, never traces
        print(f"error: {error}", file=sys.stderr)
        return EXIT_ERROR


if __name__ == "__main__":
    sys.exit(main())
