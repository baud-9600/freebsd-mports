import { readFileSync, statSync } from 'node:fs';

export class ConfigError extends Error {}

const DEFAULTS = {
  tanTimeoutSeconds: 300,
  lookbackDays: 45,
  productVersion: '1.0',
  dataDir: '/var/db/actual-fints',
};

function fail(message) {
  throw new ConfigError(message);
}

function requireString(obj, key, path) {
  const value = obj?.[key];
  if (typeof value !== 'string' || value.trim() === '') {
    fail(`${path}.${key} is missing or empty`);
  }
  return value.trim();
}

// The bank uses this value to show which software reads the account, and
// rejects a dialog when it is not registered with the DK.
export function parseConfig(raw) {
  if (raw === null || typeof raw !== 'object' || Array.isArray(raw)) {
    fail('config must be a JSON object');
  }

  const bank = raw.bank;
  if (!bank || typeof bank !== 'object') fail('bank section is missing');
  if (!/^\d{8}$/.test(String(bank.bankId ?? ''))) {
    fail('bank.bankId must be an 8 digit BLZ');
  }

  const actual = raw.actual;
  if (!actual || typeof actual !== 'object') fail('actual section is missing');
  if (!actual.apiKey && !actual.password) {
    fail('actual.apiKey or actual.password is required');
  }

  const accounts = raw.accounts;
  if (!Array.isArray(accounts) || accounts.length === 0) {
    fail('accounts must list at least one mapping');
  }
  const seen = new Set();
  for (const [index, entry] of accounts.entries()) {
    const path = `accounts[${index}]`;
    requireString(entry, 'accountId', path);

    const iban = entry.iban ? String(entry.iban).trim().toUpperCase() : null;
    const accountNumber = entry.accountNumber ? String(entry.accountNumber).trim() : null;
    if ((iban ? 1 : 0) + (accountNumber ? 1 : 0) !== 1) {
      fail(`${path} needs either iban or accountNumber`);
    }
    if (iban && !/^[A-Z]{2}\d{2}[A-Z0-9]{11,30}$/.test(iban)) {
      fail(`${path}.iban looks invalid: ${iban}`);
    }

    const key = iban ? `iban:${iban}` : `number:${accountNumber.replace(/^0+/, '')}`;
    if (seen.has(key)) fail(`${path} is listed twice`);
    seen.add(key);
  }

  return {
    bank: {
      url: requireString(bank, 'url', 'bank'),
      bankId: String(bank.bankId),
      userId: requireString(bank, 'userId', 'bank'),
      pin: requireString(bank, 'pin', 'bank'),
      productId: requireString(bank, 'productId', 'bank'),
      productVersion: bank.productVersion ?? DEFAULTS.productVersion,
      tanMethod: bank.tanMethod ?? null,
      tanMedia: bank.tanMedia ?? null,
      tanTimeoutSeconds: Number(bank.tanTimeoutSeconds ?? DEFAULTS.tanTimeoutSeconds),
    },
    actual: {
      serverUrl: requireString(actual, 'serverUrl', 'actual').replace(/\/+$/, ''),
      apiKey: actual.apiKey ?? null,
      password: actual.password ?? null,
      budgetSyncId: requireString(actual, 'budgetSyncId', 'actual'),
      dataDir: actual.dataDir ?? DEFAULTS.dataDir,
    },
    accounts: accounts.map(entry => ({
      iban: entry.iban ? String(entry.iban).trim().toUpperCase() : null,
      accountNumber: entry.accountNumber ? String(entry.accountNumber).trim() : null,
      accountId: entry.accountId,
      since: entry.since ?? null,
    })),
    lookbackDays: Number(raw.lookbackDays ?? DEFAULTS.lookbackDays),
    archiveDir: raw.archiveDir ?? null,
  };
}

export function loadConfig(path) {
  let text;
  try {
    text = readFileSync(path, 'utf8');
  } catch (error) {
    throw new ConfigError(`cannot read ${path}: ${error.message}`);
  }

  // The file holds the banking PIN, so a world readable mode is a real risk,
  // not a style issue.
  const mode = statSync(path).mode & 0o777;
  if (mode & 0o077) {
    throw new ConfigError(`${path} is readable by others (mode ${mode.toString(8)}), expected 0600 or 0640`);
  }

  let raw;
  try {
    raw = JSON.parse(text);
  } catch (error) {
    throw new ConfigError(`${path} is not valid JSON: ${error.message}`);
  }
  return parseConfig(raw);
}
