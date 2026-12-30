// Drawing on the misted windows of the cable car, with a fingertip or the pointer. The scene's graph (tools/MistBuild.cs) finds the finger on the glass and draws at once;
// this page only passes the lines on to those who ride in the same cabin, four times a second, and hands theirs to the graph. Places are millimetres round the car from
// the middle of its doors, and up from the sill, so they fit every cabin wherever it hangs. Nothing is kept: the glass mists over within a minute.
// Only the window at the front and those in the doors can be drawn on. The graph sees to that; lines from older pages that lie above the benches are dropped here.
import { packPoints, readPoints } from "./chalk.ts";

export const TAG = "alp:pane", SEND_EVERY = 250, WIDE = 14408, HIGH = 1280, LONGEST = 24, LINES = 4;
const UNIT = 3.6, JUMP = 400, WAITING = 12, AGAIN = 1000, PER_SENDER = 800, WINDOW = 10_000; // UNIT: a message counts the way round in steps of so many millimetres
const END = 890; // half the width at each end that can be drawn on, a little more than the graph's
/** whether a place so many millimetres round the car is on the doors or on the front window */
export const drawable = (u: number) => u <= END || u >= WIDE - END || Math.abs(u - WIDE / 2) <= END;
const within = (v: number, most: number) => Math.max(0, Math.min(most, Math.round(v)));

export interface PaneWiring {
    shout(message: Record<string, unknown>): void;
    tell(message: string, value: number | string): unknown;
    buzz?(side: number): void;
    now?(): number;
}
/** one piece of a line for the graph: from and to, 18 digits */
export const piece = (u0: number, v0: number, u1: number, v1: number) => [[u0, 5], [v0, 4], [u1, 5], [v1, 4]].map(([v, n]) => String(v).padStart(n, "0")).join("");

export function wirePanes(w: PaneWiring) {
    const now = w.now ?? (() => performance.now()), last: (number[] | null)[] = [null, null], open: (number[] | null)[] = [null, null], felt = [0, 0], spent = new Map<string, { since: number; points: number }>();
    let cabin: number | null = null, told = -Infinity, waiting: number[][] = [];

    function add(hand: number, start: boolean, at: number[]) {
        const before = start ? null : last[hand]; let line = before && open[hand];
        if (!line || line.length >= LONGEST * 2) { if (waiting.length >= WAITING) waiting.shift(); waiting.push(line = before ? [...before] : []); open[hand] = line; } // a new message starts where the one before ended
        line.push(...at); last[hand] = at; if (felt[hand]++ % 3 === 0) w.buzz?.(hand);
    }
    const forget = () => { waiting = []; last.fill(null); open.fill(null); };

    return {
        /** what the graph says: p:<hand>:<1 if a new line>:<mm round>:<mm up> and l:<hand> once the finger is off the glass */
        said(text: string) {
            const [what, h, start, u, v] = text.split(":"), hand = Number(h); if (cabin === null || (hand !== 0 && hand !== 1)) return;
            if (what === "l") { last[hand] = open[hand] = null; felt[hand] = 0; return; }
            const x = Number(u), y = Number(v); if (what !== "p" || !u || !v || !Number.isFinite(x) || !Number.isFinite(y)) return; if (!drawable(x)) { last[hand] = open[hand] = null; return; }
            add(hand, start === "1", [within(x / UNIT, WIDE / UNIT), within(y, HIGH)]);
        },
        press(side: number, on: boolean) { if (cabin !== null || !on) void w.tell(`Pane:hold${side === 0 ? 0 : 1}`, on ? 1 : 0); },
        hear(m: Record<string, unknown>, from: string) {
            if (cabin === null || m.c !== cabin || !Array.isArray(m.s)) return;
            const t = now(); let budget = spent.get(from); if (!budget || t - budget.since > WINDOW) spent.set(from, budget = { since: t, points: 0 }); let out = "";
            for (const raw of m.s.slice(0, LINES)) {
                const pts = readPoints(raw); if (!pts || pts.length > LONGEST * 2 || pts.some((v, i) => v > (i & 1 ? HIGH : WIDE / UNIT))) continue; budget.points += pts.length / 2; if (budget.points > PER_SENDER) break;
                const mm = pts.map((v, i) => (i & 1 ? v : Math.round(v * UNIT))); if (mm.length === 2 && drawable(mm[0])) out += piece(mm[0], mm[1], mm[0], mm[1]);
                for (let i = 2; i < mm.length; i += 2) if (drawable(mm[i - 2]) && drawable(mm[i]) && Math.hypot(mm[i] - mm[i - 2], mm[i + 1] - mm[i - 1]) <= JUMP) out += piece(mm[i - 2], mm[i - 1], mm[i], mm[i + 1]);
            }
            if (out) void w.tell("Pane:lines", out);
        },
        /** every SEND_EVERY. in: number of the cabin the player rides in, null when in none */
        tick(where: number | null) {
            const t = now(); if (where !== cabin) { if (cabin !== null) void w.tell("Pane:on", 0); cabin = where; forget(); spent.clear(); told = -Infinity; }
            if (cabin === null) return; if (t - told >= AGAIN) { told = t; void w.tell("Pane:on", 1); } // said again and again: the graph may only just have woken up
            if (waiting.length) { w.shout({ tag: TAG, c: cabin, s: waiting.splice(0, LINES).map(packPoints) }); open.fill(null); }
        },
    };
}
