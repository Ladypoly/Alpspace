// The card game at the round table: the rules alone, no scene and no clock. A black card asks, everybody but the judge answers with white ones from their hand,
// the judge picks the funniest, the next one judges. Cards: hahdeck.json (Holograms Against Humanity, see there). Whoever runs the room keeps the table; the others ask it.
// With only two or three at the table the Yeti and the dog throw in a card of their own, so that there is always something to choose from.
import deck from "./hahdeck.json" with { type: "json" };

export const SEATS = 5, HAND = 7, GOAL = 5, MIN = 2, ANSWERS = 4, GUESTS = ["The Yeti", "The dog"] as const;
export const SECONDS = { wait: 6, pick: 75, judge: 75, show: 9, over: 14 } as const; // each step ends by itself
export type Phase = keyof typeof SECONDS;
export const BLACK = deck.black as unknown as [string, number][], WHITE = deck.white as string[];
export interface Table {
    n: number; // counts every change
    phase: Phase; judge: number; black: number;
    seats: (string | null)[]; score: number[]; missed: number[]; hands: number[][];
    played: number[][]; // by seat, then the guests'; empty = nothing yet
    order: number[]; // whose answers lie where, mixed; only from "judge" on
    winner: number | null; // seat, or a guest from SEATS on
    seed: number; at: [black: number, white: number]; // where in the mixed piles
}
export type Ask = { do: "sit"; seat: number } | { do: "stand" } | { do: "play"; round: number; cards: number[] } | { do: "pick"; round: number; which: number }; // round: at[0], so that a late answer does not land under the next question

export function mixed(count: number, seed: number) {
    let s = seed >>> 0 || 1; const next = () => { s = (s + 0x6D2B79F5) >>> 0; let t = s; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
    const a = Array.from({ length: count }, (_, i) => i); for (let i = count - 1; i > 0; i--) { const j = Math.floor(next() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; } return a;
}
let known: [seed: number, black: number[], white: number[]] | null = null;
const piles = (seed: number) => (known?.[0] === seed ? known : (known = [seed, mixed(BLACK.length, seed), mixed(WHITE.length, seed + 1)]));

export const fresh = (seed: number): Table => ({ n: 0, phase: "wait", judge: -1, black: -1, seats: Array(SEATS).fill(null), score: Array(SEATS).fill(0), missed: Array(SEATS).fill(0), hands: Array.from({ length: SEATS }, () => []), played: Array.from({ length: SEATS + GUESTS.length }, () => []), order: [], winner: null, seed, at: [0, 0] });
const copy = (t: Table): Table => ({ ...t, n: t.n + 1, seats: [...t.seats], score: [...t.score], missed: [...t.missed], hands: t.hands.map(h => [...h]), played: t.played.map(p => [...p]), order: [...t.order], at: [...t.at] });
export const taken = (t: Table) => t.seats.flatMap((u, i) => (u === null ? [] : [i]));
export const need = (t: Table) => BLACK[t.black]?.[1] ?? 1;
export const answering = (t: Table) => taken(t).filter(i => i !== t.judge);
export const seatOf = (t: Table, uid: string) => t.seats.indexOf(uid);
export const waitingFor = (t: Table) => (t.phase === "pick" ? answering(t).filter(i => !t.played[i].length) : t.phase === "judge" ? [t.judge] : []);

function draw(t: Table) { // a card that nobody holds; the pile goes round
    const pile = piles(t.seed)[2], held = new Set([...t.hands.flat(), ...t.played.flat()]);
    for (let k = 0; k < pile.length; k++) { const c = pile[t.at[1]++ % pile.length]; if (!held.has(c)) return c; } return 0;
}
function deal(t: Table) { for (const i of taken(t)) while (t.hands[i].length < HAND) t.hands[i].push(draw(t)); }
function round(t: Table) { // the next one judges
    const at = taken(t); t.played = t.played.map(() => []); t.order = []; t.winner = null;
    if (at.length < MIN) { t.phase = "wait"; t.judge = -1; t.black = -1; return t; }
    t.judge = at.find(i => i > t.judge) ?? at[0]; t.black = piles(t.seed)[1][t.at[0]++ % BLACK.length]; t.phase = "pick"; deal(t); return t;
}
function reveal(t: Table) {
    const all = answering(t).filter(i => t.played[i].length); if (!all.length) return round(t);
    for (let g = 0; g < GUESTS.length && all.length < 3; g++) { t.played[SEATS + g] = Array.from({ length: need(t) }, () => draw(t)); all.push(SEATS + g); }
    t.order = mixed(all.length, t.seed + t.n * 7919).map(i => all[i]); t.phase = "judge"; return t;
}
const settle = (t: Table) => (t.phase === "pick" && taken(t).length >= MIN && !waitingFor(t).length ? reveal(t) : t);

/** what a request makes of the table; null when it may not be, or is too late */
export function ask(was: Table, uid: string, q: Ask): Table | null {
    const mine = seatOf(was, uid), t = copy(was);
    if (q.do === "sit") {
        if (was.seats[q.seat] !== null || mine === q.seat) return null;
        if (mine >= 0) return null; // one seat each
        t.seats[q.seat] = uid; t.score[q.seat] = t.missed[q.seat] = 0; t.hands[q.seat] = []; t.played[q.seat] = []; if (t.phase === "pick") deal(t); return t;
    }
    if (mine < 0 || ("round" in q && q.round !== was.at[0])) return null;
    if (q.do === "stand") {
        t.seats[mine] = null; t.score[mine] = t.missed[mine] = 0; t.hands[mine] = []; if (t.phase === "pick") t.played[mine] = [];
        if (taken(t).length < MIN || (mine === t.judge && (t.phase === "pick" || t.phase === "judge"))) return round(t); return settle(t);
    }
    if (q.do === "play") {
        if (t.phase !== "pick" || mine === t.judge || t.played[mine].length || q.cards.length !== need(t) || new Set(q.cards).size !== q.cards.length || q.cards.some(c => !t.hands[mine].includes(c))) return null;
        t.played[mine] = [...q.cards]; t.hands[mine] = t.hands[mine].filter(c => !q.cards.includes(c)); t.missed[mine] = 0; return settle(t);
    }
    if (t.phase !== "judge" || mine !== t.judge || !(q.which in t.order)) return null;
    t.winner = t.order[q.which]; t.missed[mine] = 0; if (t.winner < SEATS) t.score[t.winner]++; t.phase = t.winner < SEATS && t.score[t.winner] >= GOAL ? "over" : "show"; return t;
}
/** the time for this step has run out. Whoever slept through two of their turns gives up the seat */
export function late(was: Table): Table {
    const t = copy(was), slow = waitingFor(was);
    for (const i of slow) if (++t.missed[i] >= 2) { t.seats[i] = null; t.hands[i] = []; t.score[i] = 0; t.missed[i] = 0; }
    if (was.phase === "pick") return taken(t).length < MIN || t.seats[t.judge] === null ? round(t) : reveal(t);
    if (was.phase === "over") t.score = t.score.map(() => 0);
    return round(t);
}
/** those who are no longer here give up their seats */
export function without(t: Table, here: (uid: string) => boolean): Table | null { let out: Table | null = null; for (const u of t.seats) if (u !== null && !here(u)) out = ask(out ?? t, u, { do: "stand" }) ?? out; return out; }

const whole = (v: unknown, lo: number, hi: number): v is number => typeof v === "number" && Number.isInteger(v) && v >= lo && v < hi;
const list = (v: unknown, most: number, hi: number): v is number[] => Array.isArray(v) && v.length <= most && v.every(c => whole(c, 0, hi));
export function readAsk(m: Record<string, unknown>): Ask | null {
    if (m.do === "stand") return { do: "stand" }; if (m.do === "sit") return whole(m.seat, 0, SEATS) ? { do: "sit", seat: m.seat } : null; if (!whole(m.round, 0, 1e9)) return null;
    if (m.do === "play") return list(m.cards, 2, WHITE.length) && m.cards.length ? { do: "play", round: m.round, cards: m.cards } : null;
    return m.do === "pick" && whole(m.which, 0, ANSWERS + GUESTS.length) ? { do: "pick", round: m.round, which: m.which } : null;
}
export function readTable(raw: unknown): Table | null {
    if (typeof raw !== "object" || !raw) return null; const t = raw as Table, places = SEATS + GUESTS.length;
    const ok = whole(t.n, 0, 1e9) && typeof t.phase === "string" && Object.hasOwn(SECONDS, t.phase) && whole(t.judge, -1, SEATS) && whole(t.black, -1, BLACK.length) && Array.isArray(t.seats) && t.seats.length === SEATS && t.seats.every(u => u === null || (typeof u === "string" && u.length < 80))
        && list(t.score, SEATS, 1000) && t.score.length === SEATS && list(t.missed, SEATS, 100) && t.missed.length === SEATS && Array.isArray(t.hands) && t.hands.length === SEATS && t.hands.every(h => list(h, HAND, WHITE.length)) && Array.isArray(t.played) && t.played.length === places && t.played.every(p => list(p, 2, WHITE.length))
        && list(t.order, places, places) && (t.winner === null || whole(t.winner, 0, places)) && whole(t.seed, 0, 2 ** 32) && list(t.at, 2, 1e9) && t.at.length === 2;
    return ok && (t.phase === "wait" || t.black >= 0) ? t : null;
}
/** the black card's sentence with the answers in its gaps */
export function told(black: number, cards: number[]) {
    const [text] = BLACK[black], bare = cards.map(c => WHITE[c].replace(/\.$/, "")); let i = 0;
    const full = text.replace(/____/g, () => (i < bare.length ? `<color=#7FF6FF>${bare[i++]}</color>` : "____")); return i ? full : `${text}\n<color=#7FF6FF>${bare.join("\n")}</color>`;
}
