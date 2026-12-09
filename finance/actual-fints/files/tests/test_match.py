import unittest

from actual_fints.config import AccountMap
from actual_fints.match import find_account, normalize_number

ACCOUNTS = [
    {"iban": "DE74830944950113497305", "account_number": "13497305", "type": "Girokonto"},
    {"iban": None, "account_number": "0001234567", "type": "Kreditkarte"},
]


class MatchTest(unittest.TestCase):
    def test_matches_iban_ignoring_case_and_blanks(self):
        mapping = AccountMap(account_id="a1", iban="de74 8309 4495 0113 4973 05")
        self.assertEqual(find_account(ACCOUNTS, mapping), ACCOUNTS[0])

    def test_matches_card_by_number(self):
        mapping = AccountMap(account_id="a2", account_number="1234567")
        self.assertEqual(find_account(ACCOUNTS, mapping), ACCOUNTS[1])

    def test_normalize_number_strips_zeros_and_blanks(self):
        self.assertEqual(normalize_number(" 0001234567 "), "1234567")
        self.assertEqual(normalize_number(None), "")

    def test_unknown_account_returns_none(self):
        self.assertIsNone(find_account(ACCOUNTS, AccountMap(account_id="a1", account_number="999")))
        self.assertIsNone(
            find_account(ACCOUNTS, AccountMap(account_id="a1", iban="DE00000000000000000000"))
        )


if __name__ == "__main__":
    unittest.main()
