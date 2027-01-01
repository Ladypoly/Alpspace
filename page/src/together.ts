// One clock for everybody in the room: the start, the song and the things in the ice all hang on it.
// The app keeps it (the SDK's SyncedClock, set right by the multiplayer server); only a graph can read it, so the page asks one now and then (tools/ClockBuild.cs) and goes on counting by itself.
// An answer is as good as its way was short: of a handful the quickest counts, and it is wrong by no more than half that way.
// The room's time is kept in turns of 10,500 s, as the ice's own clock is (Shader global _AlpRoomTime): small enough for a graph's numbers, which then are good to a thousandth of a second.
export const CYCLE = 10_500_000; // ms
export const ASKS = 5, GAP = 120, AGAIN = 60_000, SOON = 5000, SLOW = 400; // questions in a row and the time between them; ms until the clock is asked again, and as long as it has not answered; an answer that took longer says nothing

export interface Together {
    now(): number | null; // ms within the turn; null as long as no graph has answered
    until(at: number): number | null; // ms from now to that moment, less than nothing once it is over
    at(ms: number): number | null; // the moment so many ms from now
    sure(): number; // how far off it can be at most on this machine, in ms
    hear(text: string): void; // "clock:<number of the question>:<ms>"
    tick(): void;
    fresh(): void; // ask once more now: before something that has to fit
}
export const wrap = (ms: number) => ((ms % CYCLE) + CYCLE) % CYCLE;
/** from one moment of a turn to another, the short way round */
export const between = (from: number, to: number) => { const d = wrap(to - from); return d > CYCLE / 2 ? d - CYCLE : d; };

export function makeTogether(w: { ask(n: number): void; now(): number }): Together {
    let shift: number | null = null, off = Infinity, due = 0, left = 0, n = 0, best: { shift: number; way: number } | null = null; const asked = new Map<number, number>();
    const now = () => (shift === null ? null : wrap(w.now() + shift));
    const settle = () => { if (best) { shift = best.shift; off = best.way / 2; } };
    return {
        now, sure: () => off,
        until: at => { const t = now(); return t === null ? null : between(t, at); },
        at: ms => { const t = now(); return t === null ? null : Math.round(wrap(t + ms)); },
        hear(text) {
            const m = /^"?clock:(\d+):(\d+)"?$/.exec(text); if (!m) return; const k = Number(m[1]), sent = asked.get(k); if (sent === undefined) return; asked.delete(k);
            const way = w.now() - sent; if (way > SLOW) return; if (!best || way < best.way) best = { shift: wrap(Number(m[2]) + way / 2 - w.now()), way };
            // what is known already gives way to a better answer, at the end of a round, and at once where the app has set its clock right since: then the two cannot both be true
            if (shift === null || best.way / 2 <= off || (!left && !asked.size) || Math.abs(between(shift, best.shift)) > off + best.way / 2 + 2) settle();
        },
        tick() {
            const t = w.now(); if (t < due) return;
            if (!left) { settle(); left = ASKS; best = null; asked.clear(); }
            asked.set(++n, t); w.ask(n); left--; due = t + (left ? GAP : shift === null ? SOON : AGAIN);
        },
        fresh() { if (!left) due = 0; },
    };
}
