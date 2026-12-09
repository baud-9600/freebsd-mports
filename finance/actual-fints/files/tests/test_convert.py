from collections import namedtuple
from decimal import Decimal
import datetime
import unittest

from actual_fints.convert import amount_cents, notes_of, payee_of, to_actual, value_date

Entry = namedtuple("Entry", "data")


def entry(**overrides):
    data = {
        "date": datetime.date(2026, 11, 2),
        "entry_date": datetime.date(2026, 11, 3),
        "amount": Decimal("-12.34"),
        "payee": "REWE Markt GmbH",
        "purpose": "SVWZ+Einkauf 4711",
        "booking_text": "KARTENZAHLUNG",
        "bank_reference": "REF-1",
    }
    data.update(overrides)
    return Entry(data)


class ConvertTest(unittest.TestCase):
    def test_amount_from_decimal_and_camt_amount_object(self):
        wrapped = type("Amount", (), {"amount": Decimal("2500.50"), "currency": "EUR"})
        self.assertEqual(amount_cents(entry()), -1234)
        self.assertEqual(amount_cents(entry(amount=wrapped)), 250050)

    def test_prefers_booking_date(self):
        self.assertEqual(value_date(entry()), datetime.date(2026, 11, 3))
        self.assertEqual(
            value_date(entry(entry_date=None)), datetime.date(2026, 11, 2)
        )

    def test_payee_falls_back_to_purpose_without_sepa_prefix(self):
        self.assertEqual(payee_of(entry(payee=None)), "Einkauf 4711")
        self.assertEqual(payee_of(entry()), "REWE Markt GmbH")

    def test_notes_combine_booking_text_and_purpose(self):
        self.assertEqual(notes_of(entry()), "KARTENZAHLUNG | Einkauf 4711")

    def test_imported_id_is_stable(self):
        first, _ = to_actual([entry()])
        second, _ = to_actual([entry()])
        self.assertEqual(first[0]["imported_id"], second[0]["imported_id"])
        self.assertEqual(first[0]["imported_id"], "fints:REF-1")

    def test_identical_entries_get_distinct_ids(self):
        bare = entry(bank_reference=None)
        transactions, _ = to_actual([bare, bare, bare])
        ids = {transaction["imported_id"] for transaction in transactions}
        self.assertEqual(len(ids), 3)

    def test_skips_entries_without_date_or_amount(self):
        transactions, skipped = to_actual(
            [entry(date=None, entry_date=None), entry(amount=None), entry()]
        )
        self.assertEqual(len(transactions), 1)
        self.assertEqual(len(skipped), 2)

    def test_marks_imported_as_cleared(self):
        transactions, _ = to_actual([entry()])
        self.assertTrue(transactions[0]["cleared"])
        self.assertIsInstance(transactions[0]["date"], datetime.date)


if __name__ == "__main__":
    unittest.main()
