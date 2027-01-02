// Groups of any size: whoever is in the gondola rides. A group meets in the gondola by the hut ("dock"): whoever boards first sets its mountain and mode, each one who boards gives the
// others a few seconds more, and it stays in the car until everyone has loaded the mountain, then the doors open for all at once, and at the top ("gather") the start waits until all stand on a board. A rematch gathers at the top at once. No app calls in here, so the tests can play fifty riders against each other.
// Every rider says twice a second how things stand with them. Nobody hosts: the rider with the lowest id in a waiting group keeps its
// countdown, and when that one leaves the next takes over with the same time. A lost message is made good by the next one.
// The start: once all stand on a board, that same rider says at what moment of the room's clock it is GO, and who stands where on the line. Everyone counts down to that moment by themselves.
import { order } from "./line.ts";
import { CYCLE, type Together } from "./together.ts";
import { isGear } from "./tricks.ts";
export type HeatMode = 0 | 1 | 2; // race, tricks, just riding: that group shares the gondola and parts at the top
type Phase = "dock" | "gather" | "ride" | "done" | "out";
export interface Beacon { tag: "alp:heat"; id: string; mode: HeatMode; course: number; phase: Phase; left: number; most: number; here: boolean; ready: boolean; z: number; time: number; score: number; wins: number; load?: number; /* how much of the mountain is here, in percent */ gear?: number; /* what they ride: it stands in the gondola's rack until they are on it */ was?: [string, number, number]; at?: number; /* the room's clock at GO (together.ts) */ n?: number; /* the how manieth message of this rider */ line?: string[]; /* who stands where on the start line, from the left */ spot?: [number, number] /* where they got on, in decimetres */ }
export interface Rider { uid: string; name: string; phase: Phase; here: boolean; ready: boolean; z: number; time: number; score: number; wins: number; heard: number; left: number; most: number; load?: number; gear?: number; spot?: [number, number] }
interface Heat { id: string; mode: HeatMode; course: number; riders: Map<string, Rider>; firstDone: number; settled: boolean; told: Set<string> }
export type News =
    | { kind: "go" } | { kind: "depart" } /* mine */ | { kind: "away" } /* somebody else's */ | { kind: "full" } | { kind: "joined"; name: string } | { kind: "gone"; name: string } | { kind: "ahead"; name: string } | { kind: "behind"; name: string }
    | { kind: "finished"; name: string; time: number; score: number } | { kind: "final"; place: number; of: number; winner: string; mode: HeatMode };

export const GROUP = 50; // no limit in play: a room holds no more than this
export const BOARDING = 5_000, BOARDING_MOST = 45_000; // the gondola leaves so long after the last one got in, and never later than that after the first
export const GATHER = 20_000, FULL = 6_000, QUICK = 7_500 /* the glide to the line, and a second for the word to get round */, ROLL = 6_500 /* alone there is nobody to tell */, SEATING = QUICK, LONGEST = 240_000 /* as long as maps.ts gives a download */, LOCK = QUICK + 500 /* from here on nobody joins any more: the places on the line are given */, FIRM = 1_500, STALE = 2_000; // STALE: a message overtaken by a later one of the same rider is not believed, unless nothing came for so long; FIRM: so shortly before GO nothing holds the start up any more
export const SILENT = 6_000, LOADING = 60_000; // an app that unpacks a mountain can stand still for many seconds and say nothing
const SAY = 500, EACH = 20 /* many riders speak a little less often: fifty of them once a second each */, WAIT_FOR_LAST = 600_000, KEPT = 360_000 /* a group nobody has said anything of for so long is forgotten */, CLEAR = 8, TOLD = 8_000; // WAIT_FOR_LAST: the others look on from the lift chairs meanwhile (watch.ts), and whoever stands still for long is not waited for; CLEAR: metres that make an overtaking a real one; TOLD: two riders side by side are news only so often
const num = (v: unknown, lo: number, hi: number, or: number) => (typeof v === "number" && Number.isFinite(v) ? Math.max(lo, Math.min(hi, v)) : or);

export function readBeacon(m: Record<string, unknown>): Beacon | null {
    if (typeof m.id !== "string" || !m.id || m.id.length > 40 || (m.mode !== 0 && m.mode !== 1 && m.mode !== 2) || !["dock", "gather", "ride", "done", "out"].includes(m.phase as string)) return null;
    const w = m.was, sp = m.spot, was = Array.isArray(w) && typeof w[0] === "string" && w[0].length <= 40 ? [w[0], num(w[1], 0, 3600, 0), num(w[2], 0, 1e9, 0)] as [string, number, number] : undefined;
    return { tag: "alp:heat", id: m.id, mode: m.mode, course: Math.floor(num(m.course, 0, 31, 0)), phase: m.phase as Phase, left: num(m.left, 0, LONGEST, GATHER), most: num(m.most, 0, BOARDING_MOST, 0), here: m.here === true, ready: m.ready === true, z: num(m.z, -200, 1e5, 0), time: num(m.time, 0, 3600, 0), score: num(m.score, 0, 1e9, 0), wins: num(m.wins, 0, 999, 0), load: num(m.load, 0, 100, 0), ...(typeof m.gear === "number" ? { gear: isGear(Number(m.gear)) ? Number(m.gear) : 0 } : {}), was, ...(typeof m.at === "number" && m.at >= 0 && m.at < CYCLE ? { at: Math.floor(m.at) } : {}), ...(typeof m.n === "number" ? { n: num(m.n, 0, 1e9, 0) } : {}), ...(Array.isArray(m.line) && m.line.length <= GROUP && m.line.every(k => typeof k === "string" && k.length <= 8) ? { line: m.line as string[] } : {}), ...(Array.isArray(sp) ? { spot: [num(sp[0], -1e5, 1e5, 0), num(sp[1], -1e5, 1e5, 0)] as [number, number] } : {}) };
}
// the best first: results, then who is furthest down (or has most points), and whoever left comes last
export function standings(mode: HeatMode, riders: Iterable<Rider>): Rider[] {
    const rank = (r: Rider) => (r.phase === "out" ? 2 : mode === 0 && r.phase !== "done" ? 1 : 0);
    return [...riders].sort((a, b) => rank(a) - rank(b) || (mode === 1 ? b.score - a.score : rank(a) === 0 ? a.time - b.time : b.z - a.z) || (a.uid < b.uid ? -1 : 1));
}

// who is on the table after a run, by place: everyone up to eight, else the first three and those round `me`; -1 is a gap
export function shortlist(n: number, me: number, most = 8): number[] {
    if (n <= most) return Array.from({ length: n }, (_, i) => i);
    const rest = most - 4, from = Math.max(3, Math.min(n - rest, me - (rest >> 1))), near = Array.from({ length: rest }, (_, i) => from + i);
    return [0, 1, 2, ...(from > 3 ? [-1] : []), ...near, ...(from > 3 ? [] : [-1])];
}

const meets = (r: { phase: Phase }) => r.phase === "gather" || r.phase === "dock", byGondola = (h: { id: string }) => h.id.startsWith("g.");
export function makeHeats(w: { me(): string; now(): number; say(b: Beacon): void; stamp?(): string; present?(uid: string): boolean /* still in the room */; counts?(uid: string): boolean /* still gets on down there: the result waits for them */; hold?(aboard: string[]): number /* how long the gondola stands for the one who called it, while they are not in it */; gear?(): number; room?: Pick<Together, "at" | "until">; line?(course: number, all: { id: string; x: number; z: number }[]): string[] }) {
    const heats = new Map<string, Heat>();
    let bye: { b: Beacon; more: number; at: number } | null = null; // given up while others may wait for this one in the gondola: said a few times, as one lost message would hold them for a minute
    let mine: Heat | null = null, goAt = 0, latest = 0, opened = 0, said = -1e9, wins = 0, was: Beacon["was"], passed = new Map<string, boolean>(), told = new Map<string, number>(), count = 0, alone = true, news: News[] = [], at: number | null = null, line: string[] = [], went = 0, serial = 0; const last = new Map<string, [number, number]>();
    // a rider's sign on the line: short, as it is said twice a second. Two with the same one in one group: the second stands at the end of the row
    const sign = (uid: string) => { let h = 2166136261; for (let i = 0; i < uid.length; i++) h = Math.imul(h ^ uid.charCodeAt(i), 16777619); return (h >>> 0).toString(36).slice(-5); };
    const due = () => { const ms = at === null ? null : w.room?.until(at) ?? null; if (ms !== null) goAt = w.now() + ms; };
    const heat = (id: string, mode: HeatMode, course: number) => { let h = heats.get(id); if (!h) { h = { id, mode, course, riders: new Map(), firstDone: 0, settled: false, told: new Set() }; heats.set(id, h); } return h; };
    const own = () => mine?.riders.get(w.me());
    const waiting = (h: Heat) => [...h.riders.values()].filter(r => meets(r));
    const left = () => Math.max(0, goAt - w.now());
    const fresh = (phase: Phase): Rider => ({ uid: w.me(), name: "You", phase, here: false, ready: false, z: 0, time: 0, score: 0, wins, heard: w.now(), left: 0, most: 0 });
    const name = () => `${w.me().slice(0, 24)}.${w.stamp?.() ?? Date.now().toString(36)}.${count++}`;
    // a waiting group with room in it, the one that starts first
    const leftOf = (h: Heat) => Math.min(...waiting(h).map(r => r.left - (w.now() - r.heard)));
    const open = (mode: HeatMode, course: number) => [...heats.values()].filter(h => h !== mine && !byGondola(h) && h.mode === mode && h.course === course && h.riders.size < GROUP && ![...h.riders.values()].some(r => r.phase === "ride" || r.phase === "done") && waiting(h).length && leftOf(h) > LOCK).sort((a, b) => leftOf(a) - leftOf(b) || (a.id < b.id ? -1 : 1))[0];
    // the gondola that stands at the hut, if somebody sits in it: there is one at a time
    const standing = (room = GROUP) => [...heats.values()].filter(h => byGondola(h) && h.riders.size > 0 && h.riders.size <= room && [...h.riders.values()].every(r => r.phase === "dock")).sort((a, b) => (a.id < b.id ? -1 : 1));
    const latestOf = (h: Heat) => Math.max(...waiting(h).map(r => r.most - (w.now() - r.heard)));

    function speak(b?: Partial<Beacon>) {
        const r = own(); if (!mine || !r) return;
        said = w.now(); const out: Beacon = { tag: "alp:heat", id: mine.id, mode: mine.mode, course: mine.course, phase: r.phase, left: Math.round(left()), most: r.phase === "dock" ? Math.round(Math.max(0, latest - w.now())) : 0, here: r.here, ready: r.ready, z: Math.round(r.z), time: r.time, score: r.score, wins, ...(meets(r) && !r.here ? { load: r.load ?? 0, ...(w.gear ? { gear: w.gear() } : {}) } : {}), ...(was ? { was } : {}), n: ++serial, ...(r.phase === "gather" ? { ...(at === null ? {} : { at }), ...(line.length ? { line } : {}), ...(r.spot ? { spot: r.spot } : {}) } : {}), ...b };
        w.say(out); if (out.phase === "out") bye = { b: out, more: 3, at: said };
    }
    function join(h: Heat, r: Rider, to: number) { if (bye?.b.id === h.id) bye = null; mine?.riders.delete(w.me()); mine = h; h.riders.set(w.me(), r); goAt = to; opened = w.now(); passed = new Map(); at = null; line = []; }
    const stay = () => Math.max(BOARDING, w.hold?.([...mine?.riders.keys() ?? []]) ?? 0);
    // into the gondola: with whoever sits there already, wherever they are going
    function dock(mode: HeatMode, course = 0) {
        leave(true); alone = false; const h = standing(GROUP - 1).find(q => q !== mine), now = w.now();
        latest = now + (h ? Math.max(0, latestOf(h)) : BOARDING_MOST); join(h ?? heat(`g.${name()}`, mode, course), fresh("dock"), latest); goAt = Math.min(now + stay(), latest); speak();
    }
    function push() { const r = own(); if (r?.phase !== "dock") return; r.ready = true; goAt = w.now(); speak(); } // "leave now"
    // friends: how many others are asked to ride again. With none there is nothing to wait for.
    function enter(mode: HeatMode, friends: number, course = 0) {
        leave(true); alone = friends <= 0;
        const h = open(mode, course);
        if (h) join(h, fresh("gather"), w.now() + leftOf(h));
        else join(heat(name(), mode, course), fresh("gather"), w.now() + (friends > 0 ? GATHER : 0));
        speak();
    }
    function seated(x = 0, z = 0) { const r = own(); if (!r || r.phase !== "gather") return; r.here = true; r.spot = [Math.round(x * 10), Math.round(z * 10)]; if (waiting(mine!).length === 1 && (alone || left() < ROLL)) goAt = w.now() + ROLL; speak(); }
    // put on the board once more: the others wait again
    function unseated() { const r = own(); if (!r || r.phase !== "gather") return; r.here = r.ready = false; speak(); }
    // how much of the mountain is here: 100 only once it stands. The last one to say so opens the doors for all, so that is said at once
    function loading(percent: number) { const r = own(), to = Math.round(percent); if (!r || r.here || r.load === to) return; r.load = to; if (to >= 100 && r.phase === "gather") speak(); }
    const up = (r: Rider) => r.here || r.phase !== "dock" && (r.load ?? 0) >= 100;
    // whom the group still waits for in the gondola; nobody any more once one of them rides, or after the longest a download may take
    function missing(): Rider[] {
        if (!mine || !own() || own()!.phase !== "gather" || w.now() - opened > LONGEST || [...mine.riders.values()].some(r => r.phase === "ride" || r.phase === "done")) return [];
        return waiting(mine).filter(r => r.uid !== w.me() && !up(r));
    }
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
        const now = w.now(), before = last.get(uid); if (b.n !== undefined) { if (before && b.n <= before[0] && now - before[1] < STALE && b.phase !== "out") return; last.set(uid, [Math.max(b.n, before?.[0] ?? 0), now]); }
        if (b.was) { const h = heats.get(b.was[0]), r = h?.riders.get(uid); if (h && r && r.phase !== "done") result(h, r, b.was[1], b.was[2]); }
        for (const h of heats.values()) { // whoever turns up in another group has left this one, unless they finished here
            if (h.id === b.id || b.phase === "out") continue; /* a goodbye to one group says nothing about the one they are in by now */ const r = h.riders.get(uid); if (!r || r.phase === "done" || r.phase === "out") continue;
            if (meets(r)) h.riders.delete(uid); else r.phase = "out";
            if (h === mine) once("gone", uid, r.name);
        }
        const h = heat(b.id, b.mode, b.course), old = h.riders.get(uid);
        if (old?.phase === "done") { old.heard = now; old.wins = b.wins; return; }
        if (b.phase === "out") {
            if (!old || old.phase === "out") return;
            if (meets(old)) h.riders.delete(uid); else old.phase = "out";
            if (h === mine) once("gone", uid, name); return;
        }
        const r: Rider = { uid, name, phase: b.phase === "done" ? "ride" : b.phase, here: b.here, ready: b.ready, z: b.z, time: 0, score: b.score, wins: b.wins, heard: now, left: b.left, most: b.most, load: b.load, spot: b.spot, gear: b.gear ?? (b.phase === "dock" || b.phase === "gather" ? old?.gear : undefined) };
        if (h !== mine && byGondola(h) && b.phase === "gather" && old?.phase === "dock" && !h.told.has("away")) { h.told.add("away"); news.push({ kind: "away" }); }
        h.riders.set(uid, r);
        if (h === mine && !old) once("joined", uid, name);
        if (b.phase === "done") result(h, r, b.time, b.score);
        if (h === mine) { if (b.phase === "gather" && own()?.phase === "gather" && (uid === lead() || (!line.length && b.line))) told_(b); follow(r, !old); } // the first word of it may come from anybody: a lost message costs nothing then
        else merge(h);
    }
    function result(h: Heat, r: Rider, time: number, score: number) { r.phase = "done"; r.time = time; r.score = score; h.firstDone ||= w.now(); if (h === mine) news.push({ kind: "finished", name: r.name, time, score }); }
    // what the one who keeps the countdown has settled. Said too late to hold anybody back any more, it changes nothing
    function told_(b: Beacon) { if (b.line) line = b.line; if (b.at !== undefined) { at = b.at; due(); } else if (at !== null && left() > FIRM) at = null; }
    const lead = () => waiting(mine!).map(r => r.uid).sort()[0];
    function follow(r: Rider, fresh: boolean) {
        const me = own(); if (!me || !meets(me)) return;
        if (me.phase === "dock") {
            if (r.phase !== "dock" || r.ready) goAt = Math.min(goAt, w.now()); // they are off: along with them
            else if (fresh) goAt = Math.min(w.now() + stay(), latest);
            else if (r.uid === lead()) { if (Math.abs(w.now() + r.left - goAt) > 200) goAt = w.now() + r.left; latest = Math.min(latest, w.now() + r.most); }
            return;
        }
        if (r.phase === "dock") return; // a moment behind
        if (r.phase === "ride") { // they are off already
            if (me.here) goAt = Math.min(goAt, w.now()); else enter(mine!.mode, 0, mine!.course);
            return;
        }
        if (at !== null && w.room?.until(at) != null) return; // the room's clock says it better than a message that was under way for a while
        if (r.uid === lead() && Math.abs(w.now() + r.left - goAt) > 200) goAt = w.now() + r.left;
    }
    // two groups opened in the same moment become one: the one with the higher id moves over, if all of it fits
    function merge(h: Heat) {
        const me = own(); if (mine && me?.phase === "dock") { // two got in at once: one of the two sets where it goes
            if (h.id < mine.id && left() > 300 && standing(GROUP - waiting(mine).length).includes(h)) { latest = w.now() + Math.max(0, latestOf(h)); join(h, me, latest); goAt = Math.min(w.now() + stay(), latest); speak(); }
            return;
        }
        if (!mine || !me || me.phase !== "gather" || byGondola(mine) || byGondola(h) || h.mode !== mine.mode || h.course !== mine.course || h.id > mine.id || left() < LOCK) return;
        if (!waiting(h).length || [...h.riders.values()].some(r => r.phase !== "gather") || leftOf(h) < LOCK || h.riders.size + waiting(mine).length > GROUP) return;
        join(h, me, w.now() + leftOf(h)); speak();
    }

    function tick(): News[] {
        const now = w.now();
        for (const h of heats.values()) {
            const top = [...h.riders.values()].some(r => r.phase === "gather"), quiet = (r: Rider) => now - r.heard > (top && meets(r) && !r.here && w.present?.(r.uid) !== false ? LOADING : SILENT);
            for (const r of h.riders.values()) if (r.uid !== w.me() && r.phase !== "done" && r.phase !== "out" && quiet(r)) { if (meets(r)) h.riders.delete(r.uid); else r.phase = "out"; if (h === mine) once("gone", r.uid, r.name); }
            settle(h, now);
            if (h !== mine && (!h.riders.size || [...h.riders.values()].every(r => now - r.heard > KEPT))) heats.delete(h.id);
        }
        if (bye && now - bye.at >= SAY) { bye.at = now; w.say(bye.b); if (!--bye.more) bye = null; }
        const me = own();
        if (mine && me) {
            me.heard = now; me.wins = wins;
            if (me.phase === "dock") {
                const all = waiting(mine), place = all.map(r => r.uid).sort().indexOf(w.me());
                if (place >= GROUP) { leave(); news.push({ kind: "full" }); }
                else {
                    if (all.length >= GROUP) goAt = Math.min(goAt, now + 1000);
                    if (now >= goAt) { me.phase = "gather"; me.ready = me.here = false; opened = now; goAt = now + SEATING; news.push({ kind: "depart" }); speak(); }
                }
            } else if (me.phase === "gather") {
                const all = waiting(mine), ids = all.map(r => r.uid).sort();
                // everyone holds the start for whoever is not there yet, not only the one who keeps the countdown: that one may be the last to arrive, and says nothing while the app unpacks
                const coming = all.some(r => !r.here) && now - opened < LONGEST && ![...mine.riders.values()].some(r => r.phase === "ride" || r.phase === "done");
                if (ids.indexOf(w.me()) >= GROUP) { mine.riders.delete(w.me()); const h = heat(name(), mine.mode, mine.course); mine = null; join(h, me, now + GATHER); speak(); } // one too many: the next group
                else if (coming) { // the boards that stand on the line already stay there, the others follow
                    const to = goAt; if (at === null) goAt = Math.max(goAt, now + SEATING); else if (ids[0] === w.me() && left() > FIRM) { at = null; goAt = now + SEATING; speak(); } if (ids[0] === w.me() && goAt - to > 1000) speak(); }
                else if (ids[0] === w.me() && left() > LOCK) {
                    {
                        const to = goAt;
                        if (byGondola(mine) || all.every(r => r.ready)) goAt = Math.min(goAt, now + QUICK);
                        else if (all.length === GROUP) goAt = Math.min(goAt, now + FULL);
                        if (Math.abs(goAt - to) > 1000) speak();
                    }
                }
                // everyone is here: the line is drawn. Whoever was in it before keeps their place
                if (mine && ids[0] === w.me() && me.here && !coming && left() <= QUICK && (!line.length || at === null && w.room?.at(0) != null)) {
                    if (all.length > 1 && left() < QUICK - 1000) goAt = now + QUICK; // the word has to reach everybody first
                    if (!line.length) line = (w.line?.(mine.course, all.map(r => ({ id: r.uid, x: (r.spot?.[0] ?? 0) / 10, z: (r.spot?.[1] ?? 0) / 10 }))) ?? order("", all.map(r => ({ id: r.uid, x: 0, z: 0 })))).map(sign);
                    at = w.room?.at(left()) ?? null; speak();
                }
                due();
                if (me.here && !coming && now >= goAt && own()?.phase === "gather") { me.phase = "ride"; me.time = 0; went = goAt; news.push({ kind: "go" }); speak(); }
            } else if (me.phase === "ride") for (const r of mine.riders.values()) {
                if (r === me || r.phase !== "ride") continue;
                const gap = mine.mode === 0 ? me.z - r.z : 0, was = passed.get(r.uid);
                if (Math.abs(gap) < CLEAR) continue;
                if (was !== undefined && was !== gap > 0 && now - (told.get(r.uid) ?? -1e9) > TOLD) { told.set(r.uid, now); news.push({ kind: gap > 0 ? "ahead" : "behind", name: r.name }); }
                passed.set(r.uid, gap > 0);
            }
            if (now - said >= Math.max(SAY, mine?.riders.size ? mine.riders.size * EACH : 0)) speak();
        }
        const out = news; news = []; return out;
    }
    // a run counts as decided when everyone is down or gone, stands still for long (counts), or ten minutes after the first
    function settle(h: Heat, now: number) {
        if (h.settled || !h.firstDone) return;
        const all = [...h.riders.values()]; if (all.some(r => r.phase === "gather" || r.phase === "ride" && w.counts?.(r.uid) !== false) && now - h.firstDone < WAIT_FOR_LAST) return;
        h.settled = true; const order = standings(h.mode, all.filter(r => r.phase === "done")), place = order.findIndex(r => r.uid === w.me());
        if (place < 0 || order.length < 2) return;
        if (place === 0) wins++;
        news.push({ kind: "final", place: place + 1, of: order.length, winner: order[0].name, mode: h.mode });
    }
    return {
        // my place on the start line, once it is settled; at: the room's clock at GO, where there is one. Somebody who came on top stands at the end
        line() { const me = own(); if (!mine || me?.phase !== "gather" || !line.length) return null; const k = line.indexOf(sign(me.uid)), more = k >= 0 ? 0 : waiting(mine).map(r => r.uid).filter(u => !line.includes(sign(u))).sort().indexOf(me.uid); return { place: k >= 0 ? k : line.length + more, of: line.length, at }; },
        went: () => went, // when it was GO, on this page's clock: a page looks only ten times a second
        enter, dock, push, seated, unseated, loading, missing, ready, moved, finish, leave, hear, tick, left,
        on: () => mine !== null,
        aboard: () => own()?.phase === "dock",
        trip: () => (mine ? { id: mine.id, mode: mine.mode, course: mine.course } : null),
        // who sits in the gondola at the hut, where it goes and when
        docked() { const h = own()?.phase === "dock" ? mine! : standing()[0]; return h ? { mode: h.mode, course: h.course, riders: waiting(h).length, names: waiting(h).sort((a, b) => (a.uid < b.uid ? -1 : 1)).map(r => r.name), left: h === mine ? left() : Math.max(0, leftOf(h)) } : null; },
        // whose gear stands in the gondola: everyone's who is not on it yet, in my group or, for who stands outside, in the car at the hut
        racked: (): { uid: string; gear: number }[] => { const h = mine ?? standing()[0]; return !h ? [] : waiting(h).filter(r => !r.here).map(r => ({ uid: r.uid, gear: r.uid === w.me() ? w.gear?.() ?? -1 : r.gear ?? -1 })).filter(r => r.gear >= 0).sort((a, b) => (a.uid < b.uid ? -1 : 1)); },
        // every group somebody of which rides, best first: for who looks on (watch.ts)
        under: () => [...heats.values()].filter(h => [...h.riders.values()].some(r => r.phase === "ride" || r.phase === "done" && w.now() - h.firstDone < WAIT_FOR_LAST)).map(h => ({ id: h.id, mode: h.mode, course: h.course, riders: standings(h.mode, h.riders.values()) })),
        wins: () => wins,
        // everyone in my group, best first; while waiting, everyone who has come
        group: (): Rider[] => (!mine ? [] : own() && meets(own()!) ? waiting(mine).sort((a, b) => (a.uid < b.uid ? -1 : 1)) : standings(mine.mode, mine.riders.values())),
        place() { const all = this.group(); return { place: all.findIndex(r => r.uid === w.me()) + 1, of: all.length }; },
        // how far down the hill the first rider is in front of me
        behind() { const me = own(); if (!mine || !me || me.phase !== "ride") return 0; return Math.max(0, ...[...mine.riders.values()].filter(r => r.phase === "ride").map(r => r.z - me.z)); },
        // rematches still waiting at the top that someone up there could join
        calling: () => ([0, 1] as HeatMode[]).flatMap(mode => [...new Set([...heats.values()].map(h => h.course))].sort((a, b) => a - b).flatMap(course => { const h = open(mode, course); return h ? [{ mode, course, riders: waiting(h).length, left: leftOf(h), name: waiting(h)[0].name }] : []; })),
    };
}
export type Heats = ReturnType<typeof makeHeats>;
