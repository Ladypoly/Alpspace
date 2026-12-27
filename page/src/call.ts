// The RIDE button on the table with the mountains: whoever presses it has the gondola for ten seconds, on the mountain and in the mode set there. Everyone sees it.
// The same trip pressed by others means "with you"; another trip waits in line and gets the next gondola by itself. Nobody hosts: every player says twice a
// second what they hold, the lowest id wins when two press at once, and what is not used in time is free again. No app calls in here.
export const HOLD = 10_000, STANDS = 90_000; // STANDS: how long somebody stays in line for a gondola to come
const SAY = 500, SILENT = 2_500;
export interface Trip { mode: number; course: number }
export interface Call extends Trip { tag: "alp:call"; id: string; left: number }
export interface Held extends Trip { uid: string; name: string; left: number; mine: boolean }
export type Pressed = "mine" | "join" | "line" | "in"; // in: pressed once more, so carry this player into it
export function readCall(m: Record<string, unknown>): Call | null {
    const n = (v: unknown, hi: number) => typeof v === "number" && Number.isFinite(v) && v >= 0 && v <= hi;
    if (typeof m.id !== "string" || !m.id || m.id.length > 40 || !n(m.mode, 2) || !n(m.course, 31) || !n(m.left, HOLD)) return null;
    return { tag: "alp:call", id: m.id, mode: Math.floor(m.mode as number), course: Math.floor(m.course as number), left: m.left as number };
}
const same = (a: Trip, b: Trip) => a.mode === b.mode && a.course === b.course;

export function makeCalls(w: { me(): string; now(): number; say(c: Call): void }) {
    const others = new Map<string, { id: string; name: string; mode: number; course: number; until: number; heard: number }>();
    let mine: (Trip & { id: string; until: number }) | null = null, line: (Trip & { until: number }) | null = null, said = -1e9, count = 0;
    const speak = (left = mine ? Math.max(0, Math.round(mine.until - w.now())) : 0) => { if (mine) { said = w.now(); w.say({ tag: "alp:call", id: mine.id, mode: mine.mode, course: mine.course, left }); } };
    const theirs = () => { const now = w.now(); return [...others].filter(([, c]) => c.until > now && now - c.heard < SILENT).sort((a, b) => (a[1].id < b[1].id ? -1 : 1))[0]; };
    function held(): Held | null {
        if (mine) return { uid: w.me(), name: "You", mode: mine.mode, course: mine.course, left: Math.max(0, mine.until - w.now()), mine: true };
        const c = theirs(); return c ? { uid: c[0], name: c[1].name, mode: c[1].mode, course: c[1].course, left: c[1].until - w.now(), mine: false } : null;
    }
    function take(t: Trip) { line = null; mine = { ...t, id: `${w.me().slice(0, 24)}.${count++}`, until: w.now() + HOLD }; speak(); }
    function drop() { if (mine) speak(0); mine = null; line = null; }
    // taken: the trip of the gondola somebody already sits in. here: a gondola stands at the hut
    function press(t: Trip, taken: Trip | null, here: boolean): Pressed {
        const h = taken ?? held();
        if (mine && !taken) { if (!same(mine, t)) { change(t); return "mine"; } return "in"; }
        if (h && same(h, t)) { line = null; return "join"; }
        if (h || !here) { line = { ...t, until: w.now() + STANDS }; return "line"; }
        take(t); return "mine";
    }
    // another mountain or mode set at the table: whoever holds the gondola, or stands in line for one, takes that along
    function change(t: Trip) { if (mine && !same(mine, t)) { mine = { ...mine, ...t }; speak(); } if (line) line = { ...line, ...t }; }
    function hear(uid: string, name: string, c: Call) {
        if (uid === w.me()) return;
        if (c.left <= 0) { others.delete(uid); return; }
        const now = w.now(), old = others.get(uid), until = now + c.left; // a late message never makes it longer
        others.set(uid, { id: c.id, name, mode: c.mode, course: c.course, until: old?.id === c.id ? Math.min(old.until, until) : until, heard: now });
        if (mine && c.id < mine.id) { const t = { mode: mine.mode, course: mine.course }; speak(0); mine = null; if (!same(t, c)) line = { ...t, until: now + STANDS }; }
    }
    // "yours": the gondola one stood in line for is here. "over": ten seconds are gone and nobody got in
    function tick(taken: boolean, here: boolean): "yours" | "over" | null {
        const now = w.now(); for (const [uid, c] of others) if (now >= c.until || now - c.heard >= SILENT) others.delete(uid);
        if (line && now >= line.until) line = null;
        if (mine) { if (now >= mine.until) { drop(); return "over"; } if (now - said >= SAY) speak(); return null; }
        if (line && here && !taken && !theirs()) { take(line); return "yours"; }
        return null;
    }
    return { press, change, drop, hear, tick, held, waiting: () => line !== null,
        // how long the gondola still has to stand for the one who called it, once others sit in it
        hold: (aboard: string[]) => { const h = held(); return h && !aboard.includes(h.uid) ? h.left : 0; } };
}
export type Calls = ReturnType<typeof makeCalls>;
