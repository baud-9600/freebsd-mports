import assert from 'node:assert/strict';
import { chmodSync, mkdtempSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { test } from 'node:test';

import { ConfigError, loadConfig, parseConfig } from '../src/config.js';

function raw(overrides = {}) {
  return {
    bank: {
      url: 'https://fints1.atruvia.de/cgi-bin/hbciservlet',
      bankId: '83094495',
      userId: '1234567890',
      pin: '12345',
      productId: 'ABCDEF12',
      ...overrides.bank,
    },
    actual: {
      serverUrl: 'http://127.0.0.1:5006/',
      apiKey: 'key',
      budgetSyncId: '1cfdbb80-6274-49bf-b0c2-737235a4c81f',
      ...overrides.actual,
    },
    accounts: [
      { iban: 'DE74830944950113497305', accountId: 'a1' },
      { iban: 'de89830944950103497305', accountId: 'a2' },
    ],
    ...overrides.root,
  };
}

test('applies defaults', () => {
  const config = parseConfig(raw());
  assert.equal(config.bank.productVersion, '1.0');
  assert.equal(config.bank.tanTimeoutSeconds, 300);
  assert.equal(config.lookbackDays, 45);
  assert.equal(config.actual.dataDir, '/var/db/actual-fints');
  assert.equal(config.actual.serverUrl, 'http://127.0.0.1:5006');
});

test('upper cases IBANs', () => {
  assert.deepEqual(
    parseConfig(raw()).accounts.map(account => account.iban),
    ['DE74830944950113497305', 'DE89830944950103497305'],
  );
});

test('rejects a missing PIN', () => {
  assert.throws(() => parseConfig(raw({ bank: { pin: undefined } })), ConfigError);
});

test('rejects a BLZ that is not eight digits', () => {
  assert.throws(() => parseConfig(raw({ bank: { bankId: '8309449' } })), /8 digit BLZ/);
});

test('rejects the same IBAN twice', () => {
  assert.throws(
    () => parseConfig(raw({ root: { accounts: [
      { iban: 'DE74830944950113497305', accountId: 'a1' },
      { iban: 'DE74830944950113497305', accountId: 'a2' },
    ] } })),
    /listed twice/,
  );
});

test('accepts an account number for a card account', () => {
  const config = parseConfig(raw({ root: { accounts: [
    { accountNumber: '0001234567', accountId: 'a1', since: '2026-01-01' },
  ] } }));
  assert.equal(config.accounts[0].iban, null);
  assert.equal(config.accounts[0].accountNumber, '0001234567');
});

test('rejects a mapping with both identifiers or none', () => {
  assert.throws(
    () => parseConfig(raw({ root: { accounts: [
      { iban: 'DE74830944950113497305', accountNumber: '123', accountId: 'a1' },
    ] } })),
    /either iban or accountNumber/,
  );
  assert.throws(
    () => parseConfig(raw({ root: { accounts: [{ accountId: 'a1' }] } })),
    /either iban or accountNumber/,
  );
});

test('rejects a config without credentials', () => {
  assert.throws(() => parseConfig(raw({ actual: { apiKey: undefined } })), /apiKey or actual.password/);
});

test('loadConfig refuses a world readable file', () => {
  const directory = mkdtempSync(join(tmpdir(), 'actual-fints-'));
  const path = join(directory, 'config.json');
  writeFileSync(path, JSON.stringify(raw()), { mode: 0o644 });
  chmodSync(path, 0o644);
  assert.throws(() => loadConfig(path), /readable by others/);
});

test('loadConfig reads a 0600 file', () => {
  const directory = mkdtempSync(join(tmpdir(), 'actual-fints-'));
  const path = join(directory, 'config.json');
  writeFileSync(path, JSON.stringify(raw()), { mode: 0o600 });
  chmodSync(path, 0o600);
  assert.equal(loadConfig(path).bank.bankId, '83094495');
});
