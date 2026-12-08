import { mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import { dirname } from 'node:path';

import { FinTSClient, FinTSConfig } from 'lib-fints';

import { payeeOf } from './convert.js';
import { findAccountIn } from './match.js';

export class BankError extends Error {}
export class TanTimeout extends Error {}

const TAN_POLL_MS = 5000;

// TanMediaRequirement from the FinTS BPD: 0 not allowed, 1 optional, 2 required.
const TAN_MEDIA_REQUIRED = 2;

const sleep = ms => new Promise(resolve => setTimeout(resolve, ms));

// Prefer the app based method when the bank offers several: it is the only one
// that can be approved without a TAN generator in reach.
export function chooseTanMethod(methods, wanted) {
  if (!Array.isArray(methods) || methods.length === 0) {
    throw new BankError('the bank reported no TAN method');
  }

  if (wanted != null && wanted !== '') {
    const byId = methods.find(method => String(method.id) === String(wanted));
    if (byId) return byId;
    const byName = methods.filter(method =>
      String(method.name).toLowerCase().includes(String(wanted).toLowerCase()),
    );
    if (byName.length === 1) return byName[0];
    throw new BankError(
      `bank.tanMethod "${wanted}" matches ${byName.length} methods; use the numeric id. Available: ${listTanMethods(methods)}`,
    );
  }

  if (methods.length === 1) return methods[0];

  const decoupled = methods.filter(method => method.isDecoupled);
  if (decoupled.length === 1) return decoupled[0];

  throw new BankError(`bank offers several TAN methods, set bank.tanMethod. Available: ${listTanMethods(methods)}`);
}

export function listTanMethods(methods) {
  return methods.map(method => `${method.id}=${method.name}`).join(', ');
}

function bankAnswers(response) {
  return (response?.bankAnswers ?? [])
    .map(answer => `${answer.code}: ${answer.text}`)
    .join('; ');
}

function check(response, what) {
  if (!response?.success) {
    const reason = bankAnswers(response) || response?.error?.message || 'unknown error';
    throw new BankError(`${what} failed: ${reason}`);
  }
}

export class Bank {
  constructor(config, statePath) {
    this.config = config;
    this.statePath = statePath;
    this.state = this.loadState();
    this.client = null;
  }

  loadState() {
    try {
      return JSON.parse(readFileSync(this.statePath, 'utf8'));
    } catch {
      return {};
    }
  }

  saveState() {
    const bankingInformation = this.client?.config?.bankingInformation;
    const tanMethod = this.client?.config?.selectedTanMethod;
    const state = {
      ...this.state,
      bankingInformation: bankingInformation ?? this.state.bankingInformation,
      tanMethodId: tanMethod?.id ?? this.state.tanMethodId,
      tanMedia: this.client?.config?.tanMedia ?? this.state.tanMedia,
    };
    mkdirSync(dirname(this.statePath), { recursive: true, mode: 0o750 });
    writeFileSync(this.statePath, `${JSON.stringify(state, null, 2)}\n`, { mode: 0o600 });
    this.state = state;
  }

  createClient() {
    const { productId, productVersion, url, bankId, userId, pin } = this.config;
    const { bankingInformation, tanMethodId } = this.state;

    // Reloading the saved banking information keeps the assigned system id,
    // which the bank otherwise invalidates and re-registers on every run.
    const config =
      bankingInformation && tanMethodId
        ? FinTSConfig.fromBankingInformation(
            productId,
            productVersion,
            bankingInformation,
            userId,
            pin,
            tanMethodId,
            this.state.tanMedia ?? undefined,
          )
        : FinTSConfig.forFirstTimeUse(productId, productVersion, url, bankId, userId, pin);

    this.client = new FinTSClient(config);
  }

  async prepare(log) {
    this.createClient();

    if (!this.state.bankingInformation || this.state.tanMethodId == null) {
      log('registering with the bank (first run, may ask for approval)');
      const first = await this.client.synchronize();
      check(first, 'synchronize');
      await this.handleTan(first, log, response => this.client.synchronizeWithTan(response.tanReference));

      const method = chooseTanMethod(this.client.config.availableTanMethods, this.config.tanMethod);
      this.client.selectTanMethod(method.id);
      if (method.tanMediaRequirement === TAN_MEDIA_REQUIRED) {
        this.selectTanMedia(method);
      }
      log(`using TAN method ${method.id} (${method.name})`);

      const second = await this.client.synchronize();
      check(second, 'synchronize');
      this.saveState();
      return;
    }

    const method = chooseTanMethod(this.client.config.availableTanMethods, this.config.tanMethod);
    this.client.selectTanMethod(method.id);
    if (method.tanMediaRequirement === TAN_MEDIA_REQUIRED && !this.state.tanMedia) {
      this.selectTanMedia(method);
    }
  }

  selectTanMedia(method) {
    const names = method.activeTanMedia ?? [];
    const wanted = this.config.tanMedia;
    if (wanted && names.includes(wanted)) {
      this.client.selectTanMedia(wanted);
      return;
    }
    if (names.length === 1) {
      this.client.selectTanMedia(names[0]);
      return;
    }
    throw new BankError(`bank.tanMedia is required, available: ${names.join(', ') || 'none'}`);
  }

  findAccount(mapping) {
    const accounts = this.client.config.bankingInformation?.upd?.bankAccounts ?? [];
    const match = findAccountIn(accounts, mapping);
    if (!match) {
      const label = mapping.iban ?? mapping.accountNumber;
      throw new BankError(`account ${label} is not among the bank's accounts. Known: ${describeAccounts(accounts)}`);
    }
    return match;
  }

  accounts() {
    return this.client.config.bankingInformation?.upd?.bankAccounts ?? [];
  }

  tanMethods() {
    return this.client.config.availableTanMethods ?? [];
  }

  selectedTanMethod() {
    return this.client.config.selectedTanMethod ?? null;
  }

  // The bank may answer with a decoupled approval instead of data; poll until
  // the user confirms in the app or the timeout passes.
  async handleTan(response, log, continueWith) {
    if (!response.requiresTan) return response;

    const challenge = response.tanChallenge ?? 'approval required';
    log(`approval needed: ${challenge}`);
    log(`waiting up to ${this.config.tanTimeoutSeconds}s for the banking app`);

    let current = response;
    let waited = 0;
    while (current.requiresTan && waited < this.config.tanTimeoutSeconds * 1000) {
      await sleep(TAN_POLL_MS);
      waited += TAN_POLL_MS;
      current = await continueWith(current);
    }

    if (current.requiresTan) {
      throw new TanTimeout(`no approval after ${this.config.tanTimeoutSeconds}s`);
    }
    check(current, 'TAN continuation');
    return current;
  }

  async statements(account, from, to, log) {
    let response = await this.client.getAccountStatements(account, from, to);
    if (!response.success && !response.requiresTan) {
      check(response, 'statement fetch');
    }
    response = await this.handleTan(response, log, current =>
      this.client.getAccountStatementsWithTan(current.tanReference),
    );
    this.saveState();
    return response;
  }
}

export function describeAccounts(accounts) {
  return accounts
    .map(account => `${account.iban ?? account.accountNumber} (${account.accountType ?? '?'}, ${account.product ?? '-'})`)
    .join(', ');
}

export function describeAccount(account) {
  return `${account.iban ?? account.accountNumber} ${payeeOf({ remoteName: account.holder1 })}`.trim();
}
