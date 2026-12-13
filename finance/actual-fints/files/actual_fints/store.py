from __future__ import annotations

import datetime
import decimal
import json
import re
from pathlib import Path


class ActualError(Exception):
    pass


def _open(config):
    from actual import Actual

    return Actual(
        base_url=config.server_url,
        token=config.api_key,
        password=config.password,
        file=config.sync_id,
        data_dir=config.data_dir,
        encryption_password=config.encryption_password,
    )


def list_accounts(config) -> list[tuple[str, str]]:
    from actual.queries import get_accounts

    with _open(config) as actual:
        return [(str(account.id), account.name) for account in get_accounts(actual.session)]


def account_balances(config, account_ids) -> list[tuple[str, int]]:
    """Ledger sum per account, in cents, skipping deleted rows."""
    from actual.queries import get_accounts, get_transactions

    wanted = {str(account_id) for account_id in account_ids}
    balances = []
    with _open(config) as actual:
        session = actual.session
        for account in get_accounts(session):
            if str(account.id) not in wanted:
                continue
            total = sum(
                int(transaction.amount)
                for transaction in get_transactions(session, account=account)
                if not transaction.tombstone
            )
            balances.append((str(account.id), total))
    return balances


def _payee_name(transaction) -> str:
    payee = getattr(transaction, "payee", None)
    return getattr(payee, "name", "") or ""


def _tokens(text: str) -> set[str]:
    cleaned = re.sub(r"[^a-z0-9 ]", " ", (text or "").lower())
    return {word for word in cleaned.split() if len(word) >= 3}


def _same_payee(left, right) -> bool:
    """Fuzzy enough for bank payee naming, strict enough to leave real twins."""
    return _overlap(_tokens(_payee_name(left)), _tokens(_payee_name(right)))


def _overlap(left: set[str], right: set[str]) -> bool:
    if not left or not right:
        return False
    return len(left & right) >= max(1, min(len(left), len(right)) // 2)


def _jaccard(left: set[str], right: set[str], minimum: float = 0.6) -> bool:
    if not left or not right:
        return False
    return len(left & right) / len(left | right) >= minimum


def _same_notes(left, right) -> bool:
    """The purpose text is what tells two equal amounts apart."""
    return _jaccard(_tokens(getattr(left, "notes", "")), _tokens(getattr(right, "notes", "")))


def _same_booking(left, right) -> bool:
    """Same money on the same day, and the same story in the notes."""
    return _same_payee(left, right) and _same_notes(left, right)


def _keeper(cluster):
    """No provenance to prefer, so keep the row that carries the most text."""
    return max(cluster, key=lambda entry: len(entry.notes or ""))


def _as_date(value) -> str:
    text = f"{int(value):08d}"
    return f"{text[:4]}-{text[4:6]}-{text[6:]}"


def _journal_path(config) -> Path:
    return Path(config.data_dir) / "dedupe-journal.jsonl"


def _append_journal(config, entry: dict) -> None:
    path = _journal_path(config)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(entry, ensure_ascii=False) + "\n")
    path.chmod(0o640)


def undo_last(config, log=print) -> int:
    """Brings back what the last dedupe or trim run deleted."""
    from actual.queries import get_accounts, get_transactions

    path = _journal_path(config)
    if not path.is_file():
        log("no journal, nothing to undo")
        return 0

    entries = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]
    if not entries:
        log("the journal is empty")
        return 0
    last = entries[-1]
    if last.get("undone"):
        log(f"the last {last.get('kind', 'run')} was already undone")
        return 0

    wanted = {item["id"] for item in last.get("deleted", [])}
    restored = 0
    with _open(config) as actual:
        session = actual.session
        for account in get_accounts(session):
            for transaction in get_transactions(session, account=account, include_deleted=True):
                if str(transaction.id) in wanted and transaction.tombstone:
                    transaction.tombstone = 0
                    session.add(transaction)
                    restored += 1
        if restored:
            actual.commit()

    last["undone"] = True
    last["undone_at"] = datetime.datetime.now().isoformat(timespec="seconds")
    path.write_text(
        "\n".join(json.dumps(entry, ensure_ascii=False) for entry in entries) + "\n",
        encoding="utf-8",
    )
    log(f"restored {restored} transaction(s) from the last {last.get('kind', 'run')}")
    return restored


def ledger_window(config, account_id, start=None, end=None) -> dict:
    """Sum, count and date range of one account's rows inside a window."""
    from actual.queries import get_accounts, get_transactions

    low = int(start.strftime("%Y%m%d")) if start else 0
    high = int(end.strftime("%Y%m%d")) if end else 99999999
    total = 0
    count = 0
    dates: list[int] = []
    with _open(config) as actual:
        session = actual.session
        for account in get_accounts(session):
            if str(account.id) != str(account_id):
                continue
            for transaction in get_transactions(session, account=account):
                if transaction.tombstone:
                    continue
                if low <= int(transaction.date) <= high:
                    total += int(transaction.amount)
                    count += 1
                    dates.append(int(transaction.date))
    return {
        "sum": total,
        "count": count,
        "first": min(dates) if dates else None,
        "last": max(dates) if dates else None,
    }


def deduplicate(config, account_ids=None, apply=False, pick=False, log=print) -> int:
    """Finds transactions that look like the same booking twice.

    Same account, same day, same amount, and a payee that shares enough words.
    Only marks rows as deleted, the rest of the budget is untouched.
    """
    from actual.queries import get_accounts, get_transactions

    dropped = 0
    auto = apply and not pick
    stop = False
    deleted: list[dict] = []

    with _open(config) as actual:
        session = actual.session
        for account in get_accounts(session):
            if stop:
                break
            if account_ids and str(account.id) not in account_ids:
                continue

            groups: dict[tuple, list] = {}
            for transaction in get_transactions(session, account=account):
                if transaction.tombstone:
                    continue
                groups.setdefault((transaction.date, transaction.amount), []).append(transaction)

            for (date, amount), entries in sorted(groups.items()):
                if stop:
                    break
                if len(entries) < 2:
                    continue
                clusters: list[list] = []
                for entry in entries:
                    for cluster in clusters:
                        if any(_same_booking(entry, member) for member in cluster):
                            cluster.append(entry)
                            break
                    else:
                        clusters.append([entry])

                for cluster in clusters:
                    if len(cluster) < 2:
                        continue
                    keeper = _keeper(cluster)
                    for entry in cluster:
                        if entry is keeper:
                            continue
                        line = (
                            f"{account.name}: {_as_date(date)} {amount / 100:>8.2f} "
                            f"drop {entry.id[:8]} ({_payee_name(entry) or '?'} | "
                            f"{(entry.notes or '')[:36]}) "
                            f"keep {keeper.id[:8]} ({_payee_name(keeper) or '?'} | "
                            f"{(keeper.notes or '')[:36]})"
                        )

                        if pick and not auto:
                            try:
                                answer = input(f"{line} [y/N/a/q] ").strip().lower()
                            except EOFError:
                                answer = "q"
                            if answer == "q":
                                stop = True
                                break
                            if answer == "a":
                                auto = True
                            elif answer != "y":
                                log(f"{line} -> kept")
                                continue
                        else:
                            log(line)

                        dropped += 1
                        deleted.append(
                            {
                                "id": str(entry.id),
                                "account": account.name,
                                "date": _as_date(date),
                                "amount": amount,
                                "payee": _payee_name(entry),
                                "kept": str(keeper.id),
                            }
                        )
                        entry.tombstone = 1
                        session.add(entry)

        if dropped and (auto or pick):
            actual.commit()
            _append_journal(
                config,
                {
                    "kind": "dedupe",
                    "ts": datetime.datetime.now().isoformat(timespec="seconds"),
                    "deleted": deleted,
                },
            )
            log(f"deleted {dropped} duplicate(s), undo with: actual-fints undo")
        elif not apply and not pick:
            log(f"{dropped} duplicate(s) found, nothing deleted (use --apply or --pick)")

    return dropped


def _split_match(rows, amount):
    """Finds a few rows on the same day that add up to the bank's amount.

    Actual may hold a booking as split parts only, so a 50 EUR debit can sit in
    the ledger as 30 + 20. Returns the rows that add up, or None.
    """
    from itertools import combinations

    pool = [row for row in rows if abs(int(row.amount)) <= abs(amount) and int(row.amount) != 0]
    for size in (2, 3, 4):
        if len(pool) < size:
            break
        for combo in combinations(pool, size):
            if sum(int(row.amount) for row in combo) == amount:
                return list(combo)
    return None


def _incoming_matches(existing, incoming: dict) -> bool:
    """Is this incoming booking already in the ledger?

    Same day and amount is only the candidate filter. The purpose text decides:
    a payee may have been renamed in Actual, so it is only consulted when one
    side has no notes at all.
    """
    existing_notes = _tokens(getattr(existing, "notes", "") or "")
    incoming_notes = _tokens(incoming.get("notes") or "")
    if existing_notes and incoming_notes:
        return _jaccard(existing_notes, incoming_notes)
    return _overlap(_tokens(_payee_name(existing)), _tokens(incoming.get("payee") or ""))


def import_transactions(
    config, plan, dry_run=False, explain=False, strict=False, windows=None, log=print
):
    """plan: list of (actual_account_id, [transaction dict, ...]).

    Returns (account_id, fetched, added, skipped) per account.
    """
    from actual.queries import create_transaction, get_accounts, get_transactions

    summary = []
    with _open(config) as actual:
        session = actual.session
        known = {str(account.id): account for account in get_accounts(session)}

        for account_id, transactions in plan:
            account = known.get(str(account_id))
            if account is None:
                raise ActualError(f"Actual account {account_id} not found")

            # Actual stores the bank's id in `financial_id`; actualpy maps the
            # API's `imported_id` argument onto that column.
            reference_rows: dict[str, object] = {}
            existing_by_day: dict[tuple[int, int], list] = {}
            for row in get_transactions(session, account=account):
                if row.tombstone:
                    continue
                if row.financial_id:
                    # A reference identifies a booking regardless of the date
                    # the bank books it under.
                    reference_rows[str(row.financial_id)] = row
                existing_by_day.setdefault((int(row.date), int(row.amount)), []).append(row)

            added = skipped = by_reference = by_content = by_amount = 0
            matched_ids: set[str] = set()
            for transaction in transactions:
                imported_id = transaction["imported_id"]
                bare = imported_id.removeprefix("fints:")
                key = (int(transaction["date"].strftime("%Y%m%d")), int(transaction["amount"]))
                pool = [
                    row for row in existing_by_day.get(key, []) if str(row.id) not in matched_ids
                ]

                # 1. Exact: the bank's own reference is already in financial_id.
                known_row = reference_rows.get(imported_id) or reference_rows.get(bare)
                if known_row is not None:
                    skipped += 1
                    by_reference += 1
                    matched_ids.add(str(known_row.id))
                    continue

                # 2. Content: same day and amount, and the story in the notes.
                content_hit = [row for row in pool if _incoming_matches(row, transaction)]
                if content_hit:
                    skipped += 1
                    by_content += 1
                    matched_ids.update(str(row.id) for row in content_hit)
                    continue

                # 3. Quantity: a booking the user entered by hand has no
                # reference and often no notes, but it still occupies a slot.
                # --strict turns this off for people who would rather have a
                # duplicate than a silently skipped booking.
                if pool and not strict:
                    skipped += 1
                    by_amount += 1
                    matched_ids.add(str(pool[0].id))
                    if explain:
                        log(
                            f"{account.name}: known by amount {_as_date(key[0])} "
                            f"{key[1] / 100:>8.2f} ({_payee_name(pool[0]) or '?'})"
                        )
                    continue

                # 4. Split parts carry the money but not the booking's amount.
                day_rows = [
                    row
                    for (day, _), rows in existing_by_day.items()
                    if day == key[0]
                    for row in rows
                    if str(row.id) not in matched_ids
                ]
                split = _split_match(day_rows, key[1])
                if split:
                    skipped += 1
                    matched_ids.update(str(row.id) for row in split)
                    if explain:
                        log(
                            f"{account.name}: matched as split "
                            f"{_as_date(key[0])} {key[1] / 100:>8.2f} "
                            f"from {len(split)} rows"
                        )
                    continue

                if explain:
                    log(
                        f"{account.name}: new {transaction['date']} "
                        f"{transaction['amount'] / 100:>8.2f} "
                        f"{transaction['payee'][:32]:32s} "
                        f"{(transaction['notes'] or '')[:48]}"
                    )

                added += 1
                if dry_run:
                    continue
                create_transaction(
                    session,
                    date=transaction["date"],
                    account=account,
                    payee=transaction["payee"],
                    notes=transaction["notes"] or "",
                    amount=decimal.Decimal(transaction["amount"]) / 100,
                    imported_id=imported_id,
                    cleared=transaction["cleared"],
                    imported_payee=transaction["imported_payee"],
                )
            summary.append((account_id, len(transactions), added, skipped, by_reference, by_amount))

            if explain:
                start, end = (windows or {}).get(str(account_id), (None, None))
                low = int(start.strftime("%Y%m%d")) if start else 0
                high = int(end.strftime("%Y%m%d")) if end else 99999999
                for (date, amount), rows in sorted(existing_by_day.items()):
                    if not low <= date <= high:
                        continue
                    for row in rows:
                        if str(row.id) in matched_ids:
                            continue
                        if getattr(row, "starting_balance_flag", 0):
                            continue
                        log(
                            f"{account.name}: ledger only {_as_date(date)} "
                            f"{amount / 100:>8.2f} {_payee_name(row)[:32]:32s} "
                            f"{(row.notes or '')[:48]}"
                        )

        if not dry_run and any(entry[2] for entry in summary):
            actual.commit()
        log("budget synced" if not dry_run else "dry run, nothing written")

    return summary
