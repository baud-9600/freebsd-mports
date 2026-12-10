import json
import os
import stat
import tempfile
import unittest

from actual_fints.config import ConfigError, load_config, parse_config


def raw(**overrides):
    config = {
        "bank": {
            "url": "https://fints1.atruvia.de/cgi-bin/hbciservlet",
            "bankId": "83094495",
            "userId": "1234567890",
            "pin": "12345",
            "productId": "ABCDEF12",
        },
        "actual": {
            "serverUrl": "http://127.0.0.1:5006/",
            "apiKey": "key",
            "budgetSyncId": "1cfdbb80-6274-49bf-b0c2-737235a4c81f",
        },
        "accounts": [
            {"iban": "DE74830944950113497305", "accountId": "a1"},
            {"iban": "de89830944950103497305", "accountId": "a2"},
        ],
    }
    config.update(overrides)
    return config


class ConfigTest(unittest.TestCase):
    def test_defaults(self):
        config = parse_config(raw())
        self.assertEqual(config.bank.product_version, "v1.0")
        self.assertEqual(config.bank.tan_timeout, 300)
        self.assertEqual(config.lookback_days, 45)
        self.assertEqual(config.actual.data_dir, "/var/db/actual-fints")
        self.assertEqual(config.actual.server_url, "http://127.0.0.1:5006")

    def test_ibans_are_upper_cased(self):
        self.assertEqual(
            [account.iban for account in parse_config(raw()).accounts],
            ["DE74830944950113497305", "DE89830944950103497305"],
        )

    def test_rejects_missing_pin(self):
        bank = dict(raw()["bank"])
        del bank["pin"]
        with self.assertRaises(ConfigError):
            parse_config(raw(bank=bank))

    def test_rejects_bad_blz(self):
        bank = dict(raw()["bank"], bankId="8309449")
        with self.assertRaises(ConfigError):
            parse_config(raw(bank=bank))

    def test_rejects_duplicate_iban(self):
        accounts = [
            {"iban": "DE74830944950113497305", "accountId": "a1"},
            {"iban": "DE74830944950113497305", "accountId": "a2"},
        ]
        with self.assertRaises(ConfigError):
            parse_config(raw(accounts=accounts))

    def test_accepts_account_number_for_card(self):
        accounts = [{"accountNumber": "0001234567", "accountId": "a1"}]
        config = parse_config(raw(accounts=accounts))
        self.assertIsNone(config.accounts[0].iban)
        self.assertEqual(config.accounts[0].account_number, "0001234567")

    def test_rejects_both_or_neither_identifier(self):
        both = [{"iban": "DE74830944950113497305", "accountNumber": "123", "accountId": "a1"}]
        neither = [{"accountId": "a1"}]
        for accounts in (both, neither):
            with self.assertRaises(ConfigError):
                parse_config(raw(accounts=accounts))

    def test_rejects_missing_credentials(self):
        actual = dict(raw()["actual"])
        del actual["apiKey"]
        with self.assertRaises(ConfigError):
            parse_config(raw(actual=actual))

    def test_bank_only_config_is_enough_for_tan_and_accounts(self):
        partial = {"bank": raw()["bank"]}
        config = parse_config(partial, require_actual=False, require_accounts=False)
        self.assertEqual(config.bank.bank_id, "83094495")
        self.assertEqual(config.accounts, [])

    def test_actual_accounts_needs_the_budget_but_no_mapping_yet(self):
        raw_config = {"bank": raw()["bank"], "actual": raw()["actual"]}
        config = parse_config(raw_config, require_actual=True, require_accounts=False)
        self.assertEqual(config.accounts, [])
        with self.assertRaises(ConfigError):
            parse_config(raw_config, require_actual=True, require_accounts=True)

    def test_strict_mode_still_requires_the_actual_half(self):
        with self.assertRaises(ConfigError):
            parse_config({"bank": raw()["bank"]})

    def test_rejects_world_readable_file(self):
        with tempfile.TemporaryDirectory() as directory:
            path = os.path.join(directory, "config.json")
            with open(path, "w", encoding="utf-8") as handle:
                json.dump(raw(), handle)
            os.chmod(path, 0o644)
            with self.assertRaises(ConfigError):
                load_config(path)

    def test_accepts_group_readable_file(self):
        with tempfile.TemporaryDirectory() as directory:
            path = os.path.join(directory, "config.json")
            with open(path, "w", encoding="utf-8") as handle:
                json.dump(raw(), handle)
            os.chmod(path, 0o640)
            self.assertEqual(load_config(path).bank.bank_id, "83094495")


if __name__ == "__main__":
    unittest.main()
