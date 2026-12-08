#!/usr/bin/env node
import { mkdirSync, writeFileSync, existsSync } from 'node:fs';
import { join } from 'node:path';

import { withBudget } from './actual.js';
import { Bank, BankError, TanTimeout, describeAccounts } from './bank.js';
import { ConfigError, loadConfig } from './config.js';
import { toActualTransactions } from './convert.js';

const DEFAULT_CONFIG = '/usr/local/etc/actual-fints.json';

const EXIT = { ok: 0, error: 1, config: 2, bank: 3, tan: 4 };

function log(message) {
  const stamp = new Date().toISOString().replace('T', ' ').slice(0, 19);
  console.log(`${stamp} actual-fints: ${message}`);
}

function parseArgs(argv) {
  const options = { command: argv[0] ?? 'sync', dryRun: false, force: false, verbose: false, since: null, config: DEFAULT_CONFIG };
  for (let index = 1; index < argv.length; index++) {
    const arg = argv[index];
    if (arg === '--dry-run') options.dryRun = true;
    else if (arg === '--force') options.force = true;
    else if (arg === '--verbose') options.verbose = true;
    else if (arg === '--config') options.config = argv[++index];
    else if (arg === '--since') options.since = argv[++index];
    else throw new ConfigError(`unknown argument ${arg}`);
  }
  return options;
}

function isoDate(date) {
  const year = date.getFullYear();
  const month = String(date.getMonth() + 1).padStart(2, '0');
  const day = String(date.getDate()).padStart(2, '0');
  return `${year}-${month}-${day}`;
}

function fromDate(mapping, config, options) {
  if (options.since) return new Date(`${options.since}T00:00:00`);
  if (mapping.since) return new Date(`${mapping.since}T00:00:00`);
  const date = new Date();
  date.setDate(date.getDate() - config.lookbackDays);
  return date;
}

function archive(config, iban, documents) {
  if (!config.archiveDir || !documents?.length) return 0;
  const directory = join(config.archiveDir, iban);
  mkdirSync(directory, { recursive: true });
  let written = 0;
  for (const [index, document] of documents.entries()) {
    const path = join(directory, `${isoDate(new Date())}-${index + 1}.xml`);
    if (existsSync(path)) continue;
    writeFileSync(path, document.content, { mode: 0o640 });
    written++;
  }
  return written;
}

async function commandAccounts(options) {
  const config = loadConfig(options.config);
  const bank = new Bank(config.bank, join(config.actual.dataDir, 'state.json'));
  await bank.prepare(message => options.verbose && log(message));

  for (const account of bank.accounts()) {
    const transactions = account.allowedTransactions?.length
      ? account.allowedTransactions.join(',')
      : '-';
    console.log(
      [
        account.iban ?? '-',
        account.accountNumber ?? '-',
        account.accountType ?? '-',
        account.product ?? '-',
        account.currency ?? '-',
        transactions,
      ].join('\t'),
    );
  }
  if (bank.accounts().length === 0) log(`no accounts in the response: ${describeAccounts(bank.accounts())}`);
  return EXIT.ok;
}

async function commandTan(options) {
  const config = loadConfig(options.config);
  const bank = new Bank(config.bank, join(config.actual.dataDir, 'state.json'));
  await bank.prepare(message => options.verbose && log(message));

  const selected = bank.selectedTanMethod();
  for (const method of bank.tanMethods()) {
    const media = method.activeTanMedia?.length ? method.activeTanMedia.join(',') : '-';
    console.log(
      [
        method.id,
        method.name,
        method.isDecoupled ? 'decoupled' : 'tan',
        method.id === selected?.id ? 'selected' : '',
        media,
      ].join('\t'),
    );
  }
  if (bank.tanMethods().length === 0) log('the bank reported no TAN method');
  return EXIT.ok;
}

async function commandActualAccounts(options) {
  const config = loadConfig(options.config);
  const accounts = await withBudget(config.actual, api => api.getAccounts());
  for (const account of accounts) {
    console.log([account.id, account.offbudget ? 'offbudget' : 'onbudget', account.closed ? 'closed' : 'open', account.name].join('\t'));
  }
  return EXIT.ok;
}

async function commandSync(options) {
  const config = loadConfig(options.config);
  const bank = new Bank(config.bank, join(config.actual.dataDir, 'state.json'));
  const month = isoDate(new Date()).slice(0, 7);

  if (!options.force && bank.state.lastSuccessMonth === month) {
    log(`already imported for ${month}, nothing to do`);
    return EXIT.ok;
  }

  await bank.prepare(message => options.verbose && log(message));

  const results = await withBudget(config.actual, async api => {
    const collected = [];
    for (const mapping of config.accounts) {
      const label = mapping.iban ?? mapping.accountNumber;
      const account = bank.findAccount(mapping);
      const from = fromDate(mapping, config, options);
      log(`${label}: fetching since ${isoDate(from)}`);

      const response = await bank.statements(account, from, new Date(), message => log(message));
      const archived = archive(config, label, response.rawDocuments);
      if (archived) log(`${label}: archived ${archived} statement document(s)`);

      const { transactions, skipped } = toActualTransactions(
        response.statements.flatMap(statement => statement.transactions),
      );
      if (skipped.length) log(`${label}: skipped ${skipped.length} entry/entries without a usable date`);

      const result = await api.importTransactions(mapping.accountId, transactions, {
        dryRun: options.dryRun,
        defaultCleared: true,
      });
      collected.push({ mapping, fetched: transactions.length, ...result });
    }
    return collected;
  });

  for (const result of results) {
    const label = result.mapping.iban ?? result.mapping.accountNumber;
    log(
      `${label}: ${result.fetched} entries, ${result.added.length} added, ${result.updated.length} updated` +
        (result.errors?.length ? `, ${result.errors.length} error(s): ${JSON.stringify(result.errors[0])}` : ''),
    );
  }

  if (options.dryRun) {
    log('dry run, nothing written and no monthly marker set');
    return EXIT.ok;
  }

  bank.state.lastSuccessMonth = month;
  bank.saveState();
  log('done');
  return EXIT.ok;
}

async function main() {
  let options;
  try {
    options = parseArgs(process.argv.slice(2));
  } catch (error) {
    console.error(`error: ${error.message}`);
    return EXIT.config;
  }

  try {
    if (options.command === 'accounts') return await commandAccounts(options);
    if (options.command === 'tan') return await commandTan(options);
    if (options.command === 'actual-accounts') return await commandActualAccounts(options);
    if (options.command === 'sync') return await commandSync(options);
    console.error(`error: unknown command ${options.command} (sync, accounts, tan, actual-accounts)`);
    return EXIT.config;
  } catch (error) {
    if (error instanceof ConfigError) {
      console.error(`config: ${error.message}`);
      return EXIT.config;
    }
    if (error instanceof TanTimeout) {
      console.error(`bank: ${error.message}; the next run retries`);
      return EXIT.tan;
    }
    if (error instanceof BankError) {
      console.error(`bank: ${error.message}`);
      return EXIT.bank;
    }
    console.error(`error: ${error.stack ?? error.message}`);
    return EXIT.error;
  }
}

process.exitCode = await main();
