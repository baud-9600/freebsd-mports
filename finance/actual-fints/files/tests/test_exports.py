import unittest

from actual_fints import cli, store


class ExportsTest(unittest.TestCase):
    """Guards the command surface: a missing function is only noticed at runtime."""

    def test_store_functions_exist(self):
        for name in (
            "account_balances",
            "deduplicate",
            "import_transactions",
            "ledger_sum",
            "list_accounts",
            "undo_last",
        ):
            self.assertTrue(callable(getattr(store, name, None)), f"store.{name} is missing")

    def test_every_command_has_a_handler(self):
        handlers = {
            "sync": "command_sync",
            "accounts": "command_accounts",
            "tan": "command_tan",
            "actual-accounts": "command_actual_accounts",
            "balance": "command_balance",
            "dedupe": "command_dedupe",
            "undo": "command_undo",
        }
        for command, function in handlers.items():
            self.assertTrue(
                callable(getattr(cli, function, None)),
                f"{command} maps to missing {function}",
            )


if __name__ == "__main__":
    unittest.main()
