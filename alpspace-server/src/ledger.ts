import type { LedgerRules } from "./core/ledger.ts";

/** Not used: Alpspace has no play money. */
export const LEDGER: LedgerRules = { startBalance: 0, mostBalance: 1, topUp: { amount: 0, mostPerDay: 0, below: 0 }, games: {} };
