import assert from 'node:assert/strict';
import { test } from 'node:test';

import { findAccountIn, normalizeNumber } from '../src/match.js';

const accounts = [
  { iban: 'DE74830944950113497305', accountNumber: '13497305' },
  { iban: undefined, accountNumber: '0001234567', accountType: 'CreditCardAccount' },
];

test('matches by IBAN regardless of case and spaces', () => {
  assert.equal(findAccountIn(accounts, { iban: 'de74 8309 4495 0113 4973 05' }), accounts[0]);
});

test('matches a card account by number without an IBAN', () => {
  assert.equal(findAccountIn(accounts, { accountNumber: '1234567' }), accounts[1]);
});

test('normalizes leading zeros and blanks', () => {
  assert.equal(normalizeNumber(' 0001234567 '), '1234567');
  assert.equal(normalizeNumber(undefined), '');
});

test('returns null for an unknown account', () => {
  assert.equal(findAccountIn(accounts, { accountNumber: '999' }), null);
  assert.equal(findAccountIn(accounts, { iban: 'DE00000000000000000000' }), null);
});
