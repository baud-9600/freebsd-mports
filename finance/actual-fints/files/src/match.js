// Account number comparison: the bank pads to 10 digits in some responses and
// not in others, and a credit card account has no IBAN at all.
export function normalizeNumber(value) {
  return String(value ?? '')
    .replace(/\s+/g, '')
    .replace(/^0+/, '');
}

export function findAccountIn(accounts, mapping) {
  if (mapping.iban) {
    const wanted = mapping.iban.replace(/\s+/g, '').toUpperCase();
    return accounts.find(account => (account.iban ?? '').toUpperCase() === wanted) ?? null;
  }

  const wanted = normalizeNumber(mapping.accountNumber);
  if (!wanted) return null;
  return accounts.find(account => normalizeNumber(account.accountNumber) === wanted) ?? null;
}
