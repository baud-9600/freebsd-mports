import { createHash } from 'node:crypto';

const NOTES_LIMIT = 500;

// SEPA clearing prefixes carry metadata, not text the user wants to read.
const SEPA_PREFIX = /^(?:SVWZ|EREF|KREF|MREF|CRED|DBTR|CDTR|PURP|ABWA|ABWE|REMI)\+/;

function isoDate(value) {
  if (!(value instanceof Date) || Number.isNaN(value.getTime())) return null;
  const year = value.getFullYear();
  const month = String(value.getMonth() + 1).padStart(2, '0');
  const day = String(value.getDate()).padStart(2, '0');
  return `${year}-${month}-${day}`;
}

function clean(value) {
  return String(value ?? '')
    .replace(/\s+/g, ' ')
    .trim();
}

function firstLine(value) {
  return clean(value).split(' / ')[0].trim();
}

export function payeeOf(transaction) {
  const name = clean(transaction.remoteName);
  if (name) return name;
  const purpose = firstLine(String(transaction.purpose ?? '').replace(SEPA_PREFIX, ''));
  if (purpose) return purpose.slice(0, 120);
  return clean(transaction.bookingText) || 'Unbekannt';
}

export function notesOf(transaction) {
  return [
    clean(transaction.bookingText),
    clean(String(transaction.purpose ?? '').replace(SEPA_PREFIX, '')),
    clean(transaction.additionalInformation),
  ]
    .filter(Boolean)
    .join(' | ')
    .slice(0, NOTES_LIMIT);
}

// The bank reference is unique per entry and stable across runs, which is what
// `importTransactions` needs. Entries without one get a content hash instead.
function referenceOf(transaction, date, amount) {
  const reference =
    clean(transaction.bankReference) ||
    clean(transaction.e2eReference) ||
    clean(transaction.customerReference);
  if (reference) return reference;

  return createHash('sha1')
    .update(
      [
        date,
        amount,
        payeeOf(transaction),
        clean(transaction.purpose),
        clean(transaction.valueDate?.toISOString?.() ?? ''),
      ].join('\u0001'),
    )
    .digest('hex')
    .slice(0, 16);
}

export function toActualTransactions(transactions) {
  const used = new Map();
  const result = [];
  const skipped = [];

  for (const transaction of transactions) {
    const date = isoDate(transaction.entryDate) ?? isoDate(transaction.valueDate);
    const amountEuros = Number(transaction.amount);
    if (!date || !Number.isFinite(amountEuros)) {
      skipped.push(transaction);
      continue;
    }

    const amount = Math.round(amountEuros * 100);
    const reference = referenceOf(transaction, date, amount);

    // Two identical same-day entries would otherwise collide on the hash.
    const seen = used.get(reference) ?? 0;
    used.set(reference, seen + 1);

    result.push({
      date,
      amount,
      payee_name: payeeOf(transaction),
      imported_payee: clean(transaction.purpose).slice(0, NOTES_LIMIT) || null,
      notes: notesOf(transaction) || null,
      imported_id: `fints:${reference}${seen === 0 ? '' : `#${seen + 1}`}`,
      cleared: true,
    });
  }

  return { transactions: result, skipped };
}
