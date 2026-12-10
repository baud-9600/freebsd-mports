import unittest
from types import SimpleNamespace

from actual_fints.store import _as_date, _keeper, _same_payee, _tokens


def entry(payee, financial_id=None, notes=""):
    return SimpleNamespace(payee=SimpleNamespace(name=payee), financial_id=financial_id, notes=notes)


class DedupeTest(unittest.TestCase):
    def test_tokens_drop_short_words_and_punctuation(self):
        self.assertEqual(_tokens("REWE Markt GmbH"), {"rewe", "markt", "gmbh"})
        self.assertEqual(_tokens("PAYPAL *STEAM"), {"paypal", "steam"})
        self.assertEqual(_tokens(""), set())

    def test_same_payee_needs_shared_words(self):
        self.assertTrue(_same_payee(entry("REWE Markt GmbH"), entry("REWE SAGT DANKE")))
        self.assertTrue(_same_payee(entry("PayPal Europe S.a.r.l."), entry("PAYPAL EUROPE")))
        self.assertFalse(_same_payee(entry("REWE Markt GmbH"), entry("Shell Tankstelle")))
        self.assertFalse(_same_payee(entry("REWE Markt"), entry("")))

    def test_keeper_prefers_the_imported_row(self):
        old = entry("REWE Markt", financial_id=None)
        new = entry("REWE Markt", financial_id="fints:REF-1")
        self.assertIs(_keeper([old, new]), new)
        self.assertIs(_keeper([new, old]), new)

    def test_keeper_falls_back_to_the_row_with_notes(self):
        bare = entry("REWE", notes="")
        rich = entry("REWE", notes="Kartenzahlung")
        self.assertIs(_keeper([bare, rich]), rich)

    def test_date_rendering(self):
        self.assertEqual(_as_date(20260911), "2026-09-11")


if __name__ == "__main__":
    unittest.main()
