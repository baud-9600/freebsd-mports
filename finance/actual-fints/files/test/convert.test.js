import assert from 'node:assert/strict';
import { test } from 'node:test';

import { notesOf, payeeOf, toActualTransactions } from '../src/convert.js';

const day = (year, month, date) => new Date(year, month - 1, date);

function entry(overrides = {}) {
  return {
    entryDate: day(2026, 11, 3),
    valueDate: day(2026, 11, 2),
    amount: -12.34,
    remoteName: 'REWE Markt GmbH',
    purpose: 'SVWZ+Einkauf 4711',
    bookingText: 'KARTENZAHLUNG',
    bankReference: 'REF-1',
    ...overrides,
  };
}

test('keeps sign and converts to cents', () => {
  const { transactions } = toActualTransactions([entry(), entry({ amount: 2500.5, bankReference: 'REF-2' })]);
  assert.equal(transactions[0].amount, -1234);
  assert.equal(transactions[1].amount, 250050);
});

test('uses the booking date, falls back to the value date', () => {
  const { transactions } = toActualTransactions([
    entry(),
    entry({ entryDate: undefined, bankReference: 'REF-2' }),
  ]);
  assert.deepEqual(
    transactions.map(transaction => transaction.date),
    ['2026-11-03', '2026-11-02'],
  );
});

test('strips SEPA prefixes from the payee fallback', () => {
  const transaction = entry({ remoteName: '' });
  assert.equal(payeeOf(transaction), 'Einkauf 4711');
  assert.equal(notesOf(transaction), 'KARTENZAHLUNG | Einkauf 4711');
});

test('prefers the remote name as payee', () => {
  assert.equal(payeeOf(entry()), 'REWE Markt GmbH');
});

test('imported_id stays the same across runs', () => {
  const first = toActualTransactions([entry()]).transactions[0].imported_id;
  const second = toActualTransactions([entry()]).transactions[0].imported_id;
  assert.equal(first, second);
  assert.equal(first, 'fints:REF-1');
});

test('disambiguates identical entries without a bank reference', () => {
  const duplicated = { bankReference: '', e2eReference: '', customerReference: '' };
  const { transactions } = toActualTransactions([
    entry(duplicated),
    entry(duplicated),
    entry(duplicated),
  ]);
  assert.deepEqual(
    transactions.map(transaction => transaction.imported_id.split(':')[1]),
    transactions.map(transaction => transaction.imported_id.split(':')[1]),
  );
  assert.equal(new Set(transactions.map(transaction => transaction.imported_id)).size, 3);
});

test('skips entries without a date', () => {
  const { transactions, skipped } = toActualTransactions([
    entry({ entryDate: undefined, valueDate: undefined }),
    entry(),
  ]);
  assert.equal(transactions.length, 1);
  assert.equal(skipped.length, 1);
});

test('marks imported transactions as cleared', () => {
  assert.equal(toActualTransactions([entry()]).transactions[0].cleared, true);
});
