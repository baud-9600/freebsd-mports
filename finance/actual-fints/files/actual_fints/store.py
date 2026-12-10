from __future__ import annotations

import decimal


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


def import_transactions(config, plan, dry_run=False, log=print):
    """plan: list of (actual_account_id, [transaction dict, ...]).

    Returns (account_id, fetched, added) per account.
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
            existing = {
                transaction.financial_id
                for transaction in get_transactions(session, account=account)
                if transaction.financial_id
            }

            added = 0
            for transaction in transactions:
                if transaction["imported_id"] in existing:
                    continue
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
                    imported_id=transaction["imported_id"],
                    cleared=transaction["cleared"],
                    imported_payee=transaction["imported_payee"],
                )
            summary.append((account_id, len(transactions), added))

        if not dry_run and any(added for _, _, added in summary):
            actual.commit()
        log("budget synced" if not dry_run else "dry run, nothing written")

    return summary
