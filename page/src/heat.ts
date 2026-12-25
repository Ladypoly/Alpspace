// Races and trick runs in groups of up to six. No app calls in here, so the tests can play six riders against each other.
// Every rider says twice a second how things stand with them. Nobody hosts: the rider with the lowest id in a waiting group keeps its
// countdown, and when that one leaves the next takes over with the same time. A lost message is made good by the next one.
export type HeatMode = 0 | 1; // race, tricks
type Phase = "gather" | "ride" | "done" | "out";
export interface Beacon { tag: "alp:heat"; id: string; mode: HeatMode; course: number; phase: Phase; left: number; here: boolean; ready: boolean; z: number; time: number; score: number; wins: number; was?: [string, number, number] }
export interface Rider { uid: string; name: string; phase: Phase; here: boolean; ready: boolean; z: number; time: number; score: number; wins: number; heard: number; left: number }
interface Heat { id: string; mode: HeatMode; course: number; riders: Map<string, Rider>; firstDone: number; settled: boolean; told: Set<string> }
export type News =
    | { kind: "go" } | { kind: "joined"; name: string } | { kind: "gone"; name: string } | { kind: "ahead"; name: string } | { kind: "behind"; name: string }
    | { kind: "finished"; name: string; time: number; score: number } | { kind: "final"; place: number; of: number; winner: string; mode: HeatMode };

export const GROUP = 6;
export const GATHER = 30_000, FULL = 6_000, QUICK = 3_400, SEATING = 5_000, LONGEST = 75_000, LOCK = 3_000;
const SAY = 500, SILENT = 6_000, WAIT_FOR_LAST = 60_000, CLEAR = 8, TOLD = 8_000; // CLEAR: metres that make an overtaking a real one; TOLD: two riders side by side are news only so often
const num = (v: unknown, lo: number, hi: number, or: number) => (typeof v === "number" && Number.isFinite(v) ? Math.max(lo, Math.min(hi, v)) : or);

export function readBeacon(m: Record<string, unknown>): Beacon | null {
    if (typeof m.id !== "string" || !m.id || m.id.length > 40 || (m.mode !== 0 && m.mode !== 1) || !["gather", "ride", "done", "out"].includes(m.phase as string)) return null;
    const w = m.was, was = Array.isArray(w) && typeof w[0] === "string" && w[0].length <= 40 ? [w[0], num(w[1], 0, 3600, 0), num(w[2], 0, 1e9, 0)] as [string, number, number] : undefined;
    return { tag: "alp:heat", id: m.id, mode: m.mode, course: Math.floor(num(m.course, 0, 31, 0)), phase: m.phase as Phase, left: num(m.left, 0, LONGEST, GATHER), here: m.here === true, ready: m.ready === true, z: num(m.z, -200, 1e5, 0), time: num(m.time, 0, 3600, 0), score: num(m.score, 0, 1e9, 0), wins: num(m.wins, 0, 999, 0), was };
}
// the best first: results, then who is furthest down (or has most points), and whoever left comes last
export function standings(mode: HeatMode, riders: Iterable<Rider>): Rider[] {
    const rank = (r: Rider) => (r.phase === "out" ? 2 : mode === 0 && r.phase !== "done" ? 1 : 0);
    return [...riders].sort((a, b) => rank(a) - rank(b) || (mode === 1 ? b.score - a.score : rank(a) === 0 ? a.time - b.time : b.z - a.z) || (a.uid < b.uid ? -1 : 1));
}

export function makeHeats(w: { me(): string; now(): number; say(b: Beacon): void; stamp?(): string }) {
    const heats = new Map<string, Heat>();
    let mine: Heat | null = null, goAt = 0, opened = 0, said = -1e9, wins = 0, was: Beacon["was"], passed = new Map<string, boolean>(), told = new Map<string, number>(), count = 0, alone = true, news: News[] = [];
    const heat = (id: string, mode: HeatMode, course: number) => { let h = heats.get(id); if (!h) { h = { id, mode, course, riders: new Map(), firstDone: 0, settled: false, told: new Set() }; heats.set(id, h); } return h; };
    const own = () => mine?.riders.get(w.me());
    const waiting = (h: Heat) => [...h.riders.values()].filter(r => r.phase === "gather");
    const left = () => Math.max(0, goAt - w.now());
    const fresh = (phase: Phase): Rider => ({ uid: w.me(), name: "You", phase, here: false, ready: false, z: 0, time: 0, score: 0, wins, heard: w.now(), left: 0 });
    // a waiting group with room in it, the one that starts first
    const leftOf = (h: Heat) => Math.min(...waiting(h).map(r => r.left - (w.now() - r.heard)));
    const open = (mode: HeatMode, course: number) => [...heats.values()].filter(h => h !== mine && h.mode === mode && h.course === course && h.riders.size < GROUP && ![...h.riders.values()].some(r => r.phase === "ride" || r.phase === "done") && waiting(h).length && leftOf(h) > LOCK).sort((a, b) => leftOf(a) - leftOf(b) || (a.id < b.id ? -1 : 1))[0];

    function speak(b?: Partial<Beacon>) {
        const r = own(); if (!mine || !r) return;
        said = w.now();
        w.say({ tag: "alp:heat", id: mine.id, mode: mine.mode, course: mine.course, phase: r.phase, left: Math.round(left()), here: r.here, ready: r.ready, z: Math.round(r.z), time: r.time, score: r.score, wins, ...(was ? { was } : {}), ...b });
    }
    function join(h: Heat, r: Rider, to: number) { mine?.riders.delete(w.me()); mine = h; h.riders.set(w.me(), r); goAt = to; opened = w.now(); passed = new Map(); }
    // friends: how many others in the room could still come. With none there is nothing to wait for.
    function enter(mode: HeatMode, friends: number, course = 0) {
        leave(true); alone = friends <= 0;
        const h = open(mode, course);
        if (h) join(h, fresh("gather"), w.now() + leftOf(h));
        else join(heat(`${w.me().slice(0, 24)}.${w.stamp?.() ?? Date.now().toString(36)}.${count++}`, mode, course), fresh("gather"), w.now() + (friends > 0 ? GATHER : 0));
        speak();
    }
    function seated() { const r = own(); if (!r || r.phase !== "gather") return; r.here = true; if (waiting(mine!).length === 1 && (alone || left() < QUICK)) goAt = w.now() + QUICK; speak(); }
    function ready() { const r = own(); if (!r || r.phase !== "gather" || !r.here || r.ready) return; r.ready = true; speak(); }
    function moved(z: number, score: number) { const r = own(); if (r && r.phase === "ride") { r.z = z; r.score = score; } }
    function finish(time: number, score: number) { const r = own(); if (!mine || !r) return; r.phase = "done"; r.time = Math.round(time * 1000) / 1000; r.score = score; mine.firstDone ||= w.now(); was = [mine.id, r.time, score]; speak(); }
    function leave(quiet = false) {
        const r = own(); if (!mine || !r) { mine = null; return; }
        if (r.phase !== "done") { r.phase = "out"; speak(); }
        else if (!quiet) speak(); // the result stands, only the rider goes
        if (r.phase === "out") mine.riders.delete(w.me());
        mine = null;
    }

    // a rider whose messages come and go is announced once in a group, not at every gap
    function once(kind: "gone" | "joined", uid: string, name: string) { if (mine!.told.has(kind + uid)) return; mine!.told.add(kind + uid); news.push({ kind, name }); }
    function hear(uid: string, name: string, b: Beacon) {
        if (uid === w.me()) return;
        const now = w.now();
        if (b.was) { const h = heats.get(b.was[0]), r = h?.riders.get(uid); if (h && r && r.phase !== "done") result(h, r, b.was[1], b.was[2]); }
        for (const h of heats.values()) { // whoever turns up in another group has left this one, unless they finished here
            if (h.id === b.id) continue; const r = h.riders.get(uid); if (!r || r.phase === "done" || r.phase === "out") continue;
            if (r.phase === "gather") h.riders.delete(uid); else r.phase = "out";
            if (h === mine) once("gone", uid, r.name);
        }
        const h = heat(b.id, b.mode, b.course), old = h.riders.get(uid);
        if (old?.phase === "done") { old.heard = now; old.wins = b.wins; return; }
        if (b.phase === "out") {
            if (!old || old.phase === "out") return;
            if (old.phase === "gather") h.riders.delete(uid); else old.phase = "out";
            if (h === mine) once("gone", uid, name); return;
        }
        const r: Rider = { uid, name, phase: b.phase === "done" ? "ride" : b.phase, here: b.here, ready: b.ready, z: b.z, time: 0, score: b.score, wins: b.wins, heard: now, left: b.left };
        h.riders.set(uid, r);
        if (h === mine && !old) once("joined", uid, name);
        if (b.phase === "done") result(h, r, b.time, b.score);
        if (h === mine) follow(r);
        else merge(h);
    }
    function result(h: Heat, r: Rider, time: number, score: number) { r.phase = "done"; r.time = time; r.score = score; h.firstDone ||= w.now(); if (h === mine) news.push({ kind: "finished", name: r.name, time, score }); }
    const lead = () => waiting(mine!).map(r => r.uid).sort()[0];
    function follow(r: Rider) {
        const me = own(); if (!me || me.phase !== "gather") return;
        if (r.phase === "ride") { // they are off already
            if (me.here) goAt = Math.min(goAt, w.now()); else enter(mine!.mode, 1, mine!.course);
            return;
        }
        if (r.uid === lead() && Math.abs(w.now() + r.left - goAt) > 200) goAt = w.now() + r.left;
    }
    // two groups opened in the same moment become one: the one with the higher id moves over, if all of it fits
    function merge(h: Heat) {
        const me = own(); if (!mine || !me || me.phase !== "gather" || h.mode !== mine.mode || h.course !== mine.course || h.id > mine.id || left() < LOCK) return;
        if (!waiting(h).length || [...h.riders.values()].some(r => r.phase !== "gather") || leftOf(h) < LOCK || h.riders.size + waiting(mine).length > GROUP) return;
        join(h, me, w.now() + leftOf(h)); speak();
    }

    function tick(): News[] {
        const now = w.now();
        for (const h of heats.values()) {
            for (const r of h.riders.values()) if (r.uid !== w.me() && r.phase !== "done" && r.phase !== "out" && now - r.heard > SILENT) { if (r.phase === "gather") h.riders.delete(r.uid); else r.phase = "out"; if (h === mine) once("gone", r.uid, r.name); }
            settle(h, now);
            if (h !== mine && (!h.riders.size || [...h.riders.values()].every(r => now - r.heard > WAIT_FOR_LAST * 2))) heats.delete(h.id);
        }
        const me = own();
        if (mine && me) {
            me.heard = now; me.wins = wins;
            if (me.phase === "gather") {
                const all = waiting(mine), ids = all.map(r => r.uid).sort();
                if (ids.indexOf(w.me()) >= GROUP) { mine.riders.delete(w.me()); const h = heat(`${w.me().slice(0, 24)}.${w.stamp?.() ?? now.toString(36)}.${count++}`, mine.mode, mine.course); mine = null; join(h, me, now + GATHER); speak(); } // one too many: the next group
                else if (ids[0] === w.me() && left() > LOCK || !me.here) {
                    const coming = all.some(r => !r.here);
                    if (ids[0] === w.me()) {
                        const to = goAt;
                        if (coming) { if (now - opened < LONGEST) goAt = Math.max(goAt, now + SEATING); }
                        else if (all.every(r => r.ready)) goAt = Math.min(goAt, now + QUICK);
                        else if (all.length === GROUP) goAt = Math.min(goAt, now + FULL);
                        if (Math.abs(goAt - to) > 1000) speak();
                    }
                }
                if (me.here && now >= goAt && own()?.phase === "gather") { me.phase = "ride"; me.time = 0; news.push({ kind: "go" }); speak(); }
            } else if (me.phase === "ride") for (const r of mine.riders.values()) {
                if (r === me || r.phase !== "ride") continue;
                const gap = mine.mode === 0 ? me.z - r.z : 0, was = passed.get(r.uid);
                if (Math.abs(gap) < CLEAR) continue;
                if (was !== undefined && was !== gap > 0 && now - (told.get(r.uid) ?? -1e9) > TOLD) { told.set(r.uid, now); news.push({ kind: gap > 0 ? "ahead" : "behind", name: r.name }); }
                passed.set(r.uid, gap > 0);
            }
            if (now - said >= SAY) speak();
        }
        const out = news; news = []; return out;
    }
    // a run counts as decided when everyone is down or gone, or a minute after the first
    function settle(h: Heat, now: number) {
        if (h.settled || !h.firstDone) return;
        const all = [...h.riders.values()]; if (all.some(r => r.phase === "ride" || r.phase === "gather") && now - h.firstDone < WAIT_FOR_LAST) return;
        h.settled = true; const order = standings(h.mode, all.filter(r => r.phase === "done")), place = order.findIndex(r => r.uid === w.me());
        if (place < 0 || order.length < 2) return;
        if (place === 0) wins++;
        news.push({ kind: "final", place: place + 1, of: order.length, winner: order[0].name, mode: h.mode });
    }
    return {
        enter, seated, ready, moved, finish, leave, hear, tick, left,
        on: () => mine !== null,
        wins: () => wins,
        // everyone in my group, best first; while waiting, everyone who has come
        group: (): Rider[] => (!mine ? [] : own()?.phase === "gather" ? waiting(mine).sort((a, b) => (a.uid < b.uid ? -1 : 1)) : standings(mine.mode, mine.riders.values())),
        place() { const all = this.group(); return { place: all.findIndex(r => r.uid === w.me()) + 1, of: all.length }; },
        // how far down the hill the first rider is in front of me
        behind() { const me = own(); if (!mine || !me || me.phase !== "ride") return 0; return Math.max(0, ...[...mine.riders.values()].filter(r => r.phase === "ride").map(r => r.z - me.z)); },
        // groups still waiting that someone in the hut could join
        calling: () => ([0, 1] as HeatMode[]).flatMap(mode => [...new Set([...heats.values()].map(h => h.course))].sort((a, b) => a - b).flatMap(course => { const h = open(mode, course); return h ? [{ mode, course, riders: waiting(h).length, left: leftOf(h), name: waiting(h)[0].name }] : []; })),
    };
}
export type Heats = ReturnType<typeof makeHeats>;
