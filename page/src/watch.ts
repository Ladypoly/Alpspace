// The lift chairs under a cat balloon that fly behind riders (tools/WatchBuild.cs): for whoever is down while friends still ride, and for whoever stands in the hut and looks on at a race they are not in.
// Each one picks for themselves whom they watch, out of everybody under way on that mountain. What the others have to know is one small message: in which chair somebody sits and behind
// whom it flies. Spectators are in no group: they are never in heat.ts's lists unless they have ridden themselves, so no start waits for them and no place counts them.
// Nobody hosts, and there are no app calls in here, so the tests can play it with lost messages.
// Whoever just rides down a track on their own is in no group either: they say where they are themselves (solo), so they can be watched like everybody else.
import type { HeatMode, Rider } from "./heat.ts";

export const TAG = "alp:watch", CARS = 8, SEATS = 4;
export const SAY = 2_000, SILENT = 7_000, LOOK = 6_000, CLOSE = 500; // CLOSE: who rides alone says where they are so often while somebody flies behind them. // LOOK: so long one sees the result before the chair comes
export const STUCK = 45_000, ON = 15; // whoever gets no further than so many metres in that time is waited for no longer, until they ride on
export const LINGER = 2_500; // so long one still sees who has just finished
export const CHEERS = 1; // 0 the bell
export interface Seat { tag: typeof TAG; course: number; on: number; seat: number; who: string } // on: the chair, -1 up from it. Every mountain has its own eight
export interface Cheer { tag: typeof TAG; course: number; cheer: number; on: number; seat: number }
export interface Solo { tag: typeof TAG; course: number; z: number; rides: boolean }
export interface Race { id: string; mode: HeatMode; course: number; riders: Rider[] } // best first, as heat.ts has them (under)
export interface Car { car: number; who: string; row: number; seats: (string | null)[] } // row: the how many-th chair behind the same rider
export interface Line { uid: string; name: string; place: number; of: number; mode: HeatMode; left: number; mine: boolean; watched: boolean }
export type News =
    | { kind: "sit"; car: number; seat: number } // over to another place because somebody was quicker
    | { kind: "watch"; uid: string; car: number; seat: number; why: "next" } // the one before is down: behind the next
    | { kind: "over" }; // nobody rides any more
const whole = (v: unknown, lo: number, hi: number): v is number => typeof v === "number" && Number.isInteger(v) && v >= lo && v <= hi;

export function readWatch(m: Record<string, unknown>): Seat | Cheer | Solo | null {
    const { course, on, seat, cheer, who, rides, z } = m; if (!whole(course, 0, 31)) return null;
    if (typeof rides === "boolean") return typeof z === "number" && Number.isFinite(z) ? { tag: TAG, course, rides, z: Math.max(-200, Math.min(1e5, z)) } : null; if (!whole(seat, 0, SEATS - 1)) return null;
    if (cheer !== undefined) return whole(cheer, 0, CHEERS - 1) && whole(on, 0, CARS - 1) ? { tag: TAG, course, cheer, on, seat } : null;
    return whole(on, -1, CARS - 1) && typeof who === "string" && who.length <= 80 ? { tag: TAG, course, on, seat, who } : null;
}
export interface Wiring {
    me(): string; now(): number;
    say(m: Seat | Cheer | Solo): void;
    name?(uid: string): string;
    races(): Race[]; // every group under way, on any mountain
    finish(course: number): number; // how far down the finish is
    present?(uid: string): boolean; // still in the room
}
export function makeWatch(w: Wiring) {
    type Heard = Seat & { heard: number };
    const others = new Map<string, Heard>(), last = new Map<string, { z: number; at: number }>(), solos = new Map<string, { m: Solo; heard: number }>();
    let mine: Seat | null = null, order: string[] = [], said = -Infinity, bound: Race | null = null, ended = false, down: { uid: string; at: number } | null = null, own: Solo | null = null, ownSaid = -Infinity, scope: string | null = null; // scope: the group whose end ends it, for one who rode in it; null for guests
    const live = (uid: string, o: Heard) => o.on >= 0 && w.now() - o.heard < SILENT && w.present?.(uid) !== false;
    const taken = (course: number, car: number) => [...others].filter(([uid, o]) => o.course === course && o.on === car && live(uid, o));
    const say = () => { if (mine) { said = w.now(); w.say({ ...mine }); } };
    // every group, and whoever rides down a track on their own as one more on that mountain
    function races(): Race[] {
        const all = new Map<number, Rider[]>(); for (const [uid, { m, heard }] of solos) if (w.now() - heard < SILENT && w.present?.(uid) !== false) all.set(m.course, [...all.get(m.course) ?? [], { uid, name: w.name?.(uid) ?? "A rider", phase: m.rides ? "ride" : "done", here: true, ready: true, z: m.z, time: 0, score: 0, wins: 0, heard, left: 0, most: 0 }]);
        return [...w.races(), ...[...all].map(([course, riders]): Race => ({ id: `solo.${course}`, mode: 2, course, riders: riders.sort((a, b) => b.z - a.z || (a.uid < b.uid ? -1 : 1)) }))];
    }
    // where somebody is now. A race they finished minutes ago is still known: who rides again is not at its finish any more
    const now_ = (uid: string) => { const all = races().flatMap(q => q.riders).filter(r => r.uid === uid && r.phase !== "out"); return all.find(r => r.phase === "ride") ?? all[0]; };
    // does this one still ride, and get on. Put back up the hill is moving, too
    function rides(r: Rider): boolean {
        if (r.phase === "done" && mine?.who === r.uid && now_(r.uid)?.phase === "done" && w.present?.(r.uid) !== false) { if (down?.uid !== r.uid) down = { uid: r.uid, at: w.now() }; return w.now() - down.at < LINGER; } // across the line: a last look
        if (r.uid === w.me() || r.phase !== "ride" || w.present?.(r.uid) === false) return false;
        const o = last.get(r.uid), now = w.now(); if (!o || Math.abs(r.z - o.z) >= ON) { last.set(r.uid, { z: r.z, at: now }); return true; }
        return now - o.at < STUCK;
    }
    const under = (course: number) => races().filter(q => q.course === course).flatMap(q => q.riders.filter(rides).map(r => ({ r, q })));
    // whom one can go to, in an order that stays as it is while one chooses: as they lay when the looking began, whoever comes later at the end
    function choice(course: number): { r: Rider; q: Race }[] {
        const all = under(course), first = (a: { r: Rider; q: Race }, b: { r: Rider; q: Race }) => Number(b.q.id === scope) - Number(a.q.id === scope) || b.r.z - a.r.z || (a.r.uid < b.r.uid ? -1 : 1);
        order = [...order.filter(u => all.some(({ r }) => r.uid === u)), ...all.filter(({ r }) => !order.includes(r.uid)).sort(first).map(({ r }) => r.uid)];
        return order.map(u => all.find(({ r }) => r.uid === u)!);
    }
    // a place behind that rider: in the fullest chair there already, else in an empty one, else none
    function free(course: number, who: string): { on: number; seat: number } | null {
        const all = Array.from({ length: CARS }, (_, on) => ({ on, in: taken(course, on) })).filter(c => c.in.length < SEATS && c.in.every(([, o]) => o.who === who));
        const c = all.sort((a, b) => b.in.length - a.in.length || a.on - b.on)[0]; if (!c) return null;
        return { on: c.on, seat: [1, 2, 0, 3].find(s => !c.in.some(([, o]) => o.seat === s))! }; // the middle first
    }
    function go(course: number, who: string): boolean { const at = free(course, who); if (!at) return false; ended = false; down = null; mine = { tag: TAG, course, ...at, who }; say(); return true; }
    // behind the one most of those in the chairs look at, if that is one of mine; else the first
    function start(course: number, among: string[]): boolean {
        const at = (u: string) => [...others].filter(([uid, o]) => o.course === course && o.who === u && live(uid, o)).length; return [...among].sort((a, b) => at(b) - at(a)).some(u => go(course, u));
    }
    function stop() { if (mine) { mine = { ...mine, on: -1 }; say(); } mine = null; order = []; scope = null; bound = null; ended = false; down = null; }
    return {
        /** ten times a second while this player rides down a track on their own, with how far they are; null for everything else */
        solo(course: number | null, z = 0) {
            const now = w.now(); if (course === null) { if (own) { w.say({ ...own, rides: false }); own = null; } return; }
            const first = own?.course !== course; own = { tag: TAG, course, z: Math.round(z), rides: true }; if (first || now - ownSaid >= (Array.from({ length: CARS }, (_, i) => i).some(i => taken(course, i).some(([, o]) => o.who === w.me())) ? CLOSE : SAY)) { ownSaid = now; w.say(own); }
        },
        rides: (uid: string) => { const r = races().flatMap(q => q.riders).find(r => r.uid === uid && r.phase === "ride"); return !!r && (uid === w.me() || rides(r)); }, // who stands still for long holds up nothing (heat.ts, counts)
        z: (uid: string) => (uid === w.me() && own ? own.z : now_(uid)?.z ?? 0), // how far down they are
        over: () => ended, // sitting there still, and nobody rides any more
        on: () => mine, guest: () => mine !== null && scope === null,
        // --- down before the others: their own group still rides ---
        may: (id: string) => races().some(q => q.id === id && q.riders.some(rides)),
        board(id: string): boolean { const q = races().find(q => q.id === id); if (mine || !q) return false; scope = id; order = []; const ok = start(q.course, choice(q.course).filter(c => c.q.id === id).map(c => c.r.uid)); if (!ok) scope = null; return ok; },
        // --- from the hut ---
        races: (): Race[] => races().filter(q => q.riders.some(rides)).sort((a, b) => (a.id < b.id ? -1 : 1)), // what the table shows. Empty: greyed, NOBODY IS RIDING
        aim(id: string): number | null { const q = races().find(q => q.id === id && q.riders.some(rides)); if (mine || !q) return null; bound = q; return q.course; }, // the mountain to load
        aimed: () => bound,
        // once the mountain stands. late: that race is over, another: one on the same mountain was there instead; next: one elsewhere to offer, if there is any
        arrive(): { on: true; another: boolean } | { on: false; why: "late" | "full"; next: Race | null } {
            const q = bound; bound = null; order = []; scope = null; if (!q) return { on: false, why: "late", next: null };
            const all = choice(q.course), same = all.filter(c => c.q.id === q.id).map(c => c.r.uid), rest = all.map(c => c.r.uid).filter(u => !same.includes(u)); order = [...same, ...rest]; // the race they came for first
            if (start(q.course, same)) return { on: true, another: false }; if (start(q.course, rest)) return { on: true, another: !same.length };
            return { on: false, why: all.length ? "full" : "late", next: this.races().find(r => r.course !== q.course) ?? null };
        },
        // --- in the chair ---
        // the next one on the list or the one before; whoever's chairs are all full is passed over
        next(step: 1 | -1): boolean {
            if (!mine || ended) return false; const all = choice(mine.course).map(c => c.r.uid), i = all.indexOf(mine.who), c = mine.course;
            for (let k = 1; k < all.length; k++) if (go(c, all[(Math.max(0, i) + step * k + all.length * k) % all.length])) return true; return false;
        },
        cheer(n: number): boolean { if (!mine) return false; w.say({ tag: TAG, course: mine.course, cheer: n, on: mine.on, seat: mine.seat }); return true; },
        leave: stop,
        // the small list beside the seats
        list(): Line[] { if (!mine || ended) return []; const at = mine; return choice(at.course).map(({ r, q }) => ({ uid: r.uid, name: r.name, place: q.riders.indexOf(r) + 1, of: q.riders.filter(a => a.phase !== "out").length, mode: q.mode, left: Math.max(0, Math.round(w.finish(at.course) - r.z)), mine: q.id === scope, watched: r.uid === at.who })); },
        // --- for everyone on that mountain ---
        hear(uid: string, m: Seat | Cheer | Solo): Cheer | null { // a cheer to be seen and heard at once
            if (uid === w.me()) return null; if ("rides" in m) { if (m.rides || solos.get(uid)?.m.rides) solos.set(uid, { m, heard: w.now() }); return null; }
            if ("cheer" in m) { const o = others.get(uid); return o && live(uid, o) && o.course === m.course && o.on === m.on && o.seat === m.seat ? m : null; }
            others.set(uid, { ...m, heard: w.now() }); return null;
        },
        // the chairs there are to see on this mountain
        cars(course: number): Car[] {
            const row = new Map<string, number>();
            return Array.from({ length: CARS }, (_, car) => {
                const in_ = taken(course, car).sort(([a], [b]) => (a < b ? -1 : 1)), seats: (string | null)[] = Array(SEATS).fill(null), me = mine?.course === course && mine.on === car ? mine : null;
                for (const [uid, o] of in_.reverse()) seats[o.seat] = uid; if (me) seats[me.seat] = w.me(); return { car, who: me?.who ?? in_.at(-1)?.[1].who ?? "", row: 0, seats };
            }).filter(c => c.seats.some(s => s !== null)).map(c => { const r = row.get(c.who) ?? 0; row.set(c.who, r + 1); return { ...c, row: r }; });
        },
        tick(): News[] {
            const out: News[] = [], now = w.now(); for (const [uid, o] of others) if (now - o.heard > SILENT * 3) others.delete(uid); for (const [uid, o] of solos) if (now - o.heard > SILENT) solos.delete(uid);
            for (const q of races()) q.riders.forEach(rides); // who stands still is known before anybody asks
            if (!mine) return out; if (ended) { if (now - said >= SAY) say(); return out; } /* the others still see who sits there */ const c = mine.course, all = choice(c);
            if (!(scope ? all.some(a => a.q.id === scope) : all.length)) { ended = true; return [{ kind: "over" }]; } // one's own group is down: all meet at the finish, whoever else rides
            if (!all.some(a => a.r.uid === mine!.who)) {
                const mates = all.filter(a => a.q.id === scope), to = [...mates, ...all.filter(a => a.q.id !== scope)]; if (!to.some(a => go(c, a.r.uid))) { if (now - said >= SAY) say(); return out; } // every chair is taken: where one is, until there is a place
                out.push({ kind: "watch", uid: mine.who, car: mine.on, seat: mine.seat, why: "next" });
            } else if (taken(c, mine.on).some(([uid, o]) => uid < w.me() && (o.who !== mine!.who || o.seat === mine!.seat)) && go(c, mine.who)) out.push({ kind: "sit", car: mine.on, seat: mine.seat }); // two in one place, or one chair for two riders: the lower id keeps it
            if (now - said >= SAY) say(); return out;
        },
    };
}
export type Watch = ReturnType<typeof makeWatch>;
