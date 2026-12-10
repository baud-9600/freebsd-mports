import unittest
from types import SimpleNamespace

from actual_fints.store import (
    _as_date,
    _is_imported,
    _keeper,
    _same_booking,
    _same_payee,
    _tokens,
)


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

    def test_only_our_rows_count_as_imported(self):
        self.assertTrue(_is_imported(entry("REWE", financial_id="fints:REF-1")))
        self.assertFalse(_is_imported(entry("REWE", financial_id="eb-4711")))
        self.assertFalse(_is_imported(entry("REWE")))

    def test_keeper_prefers_the_row_that_was_already_there(self):
        imported = entry("REWE Markt", financial_id="fints:REF-1")
        from_eb = entry("REWE Markt", financial_id="eb-4711")
        self.assertIs(_keeper([imported, from_eb]), from_eb)

        plain = entry("REWE Markt")
        self.assertIs(_keeper([imported, plain]), plain)

    def test_same_booking_needs_the_notes_too(self):
        penguins = entry("REWE Markt")
        penguins.notes = "Kartenzahlung | Einkauf 4711"
        coffee = entry("REWE Markt")
        coffee.notes = "Kartenzahlung | Einkauf 0815"
        self.assertFalse(_same_booking(penguins, coffee))

        twin = entry("REWE Markt")
        twin.notes = "Kartenzahlung | Einkauf 4711"
        self.assertTrue(_same_booking(penguins, twin))

    def test_keeper_falls_back_to_the_row_with_notes(self):
        bare = entry("REWE", notes="")
        rich = entry("REWE", notes="Kartenzahlung")
        self.assertIs(_keeper([bare, rich]), rich)

    def test_date_rendering(self):
        self.assertEqual(_as_date(20260911), "2026-09-11")


if __name__ == "__main__":
    unittest.main()
