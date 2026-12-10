import unittest
from types import SimpleNamespace

from actual_fints.store import (
    _split_match,
    _as_date,
    _keeper,
    _incoming_matches,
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

    def test_renamed_payee_still_matches_on_the_notes(self):
        existing = entry("REWE Markt")
        existing.notes = "Kartenzahlung | Einkauf 4711"
        incoming = {"payee": "Lebensmittel", "notes": "Kartenzahlung | Einkauf 4711"}
        self.assertTrue(_incoming_matches(existing, incoming))

    def test_incoming_matches_uses_the_notes(self):
        existing = entry("REWE Markt")
        existing.notes = "Kartenzahlung | Einkauf 4711"
        incoming = {"payee": "REWE Markt", "notes": "Kartenzahlung | Einkauf 0815"}
        self.assertFalse(_incoming_matches(existing, incoming))
        incoming["notes"] = "Kartenzahlung | Einkauf 4711"
        self.assertTrue(_incoming_matches(existing, incoming))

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

    def test_split_parts_add_up_to_the_booking(self):
        a = entry("REWE")
        a.amount = -3000
        b = entry("REWE")
        b.amount = -2000
        c = entry("Shell")
        c.amount = -5000
        self.assertEqual(_split_match([a, b, c], -5000), [a, b])
        self.assertIsNone(_split_match([a, b], -4999))

    def test_date_rendering(self):
        self.assertEqual(_as_date(20260911), "2026-09-11")


if __name__ == "__main__":
    unittest.main()
