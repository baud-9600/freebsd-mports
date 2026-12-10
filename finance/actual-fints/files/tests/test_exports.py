import importlib.util
import unittest

from actual_fints import store

HAVE_DEPS = all(importlib.util.find_spec(module) for module in ("fints", "actual"))


class StoreExportsTest(unittest.TestCase):
    """Guards the store surface: a missing function is only noticed at runtime."""

    def test_store_functions_exist(self):
        for name in (
            "account_balances",
            "deduplicate",
            "import_transactions",
            "ledger_window",
            "list_accounts",
            "undo_last",
        ):
            self.assertTrue(callable(getattr(store, name, None)), f"store.{name} is missing")


@unittest.skipUnless(HAVE_DEPS, "needs fints and actualpy, which the port installs")
class CliExportsTest(unittest.TestCase):
    def test_every_command_has_a_handler(self):
        from actual_fints import cli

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
