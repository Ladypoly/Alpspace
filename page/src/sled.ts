// Sleds for three on the free ride, any number of them at any place: each is one that somebody took off the hut's wall and laid in the snow (lay.ts). Whoever clicks it
// steers it and stands still until they push forward; whoever clicks it meanwhile gets on: the first on the
// bench behind, the next at the back, standing on the runners. Either may get off alone, and the place is free again. A sled is known by who steers it.
// The one who steers says every second where the sled is and who is on it; nobody hosts. No app calls in here.
// Pages from before there was a third place know only `guest`: they never say `third`, never offer it and never ask for it, so they get the bench or nothing.
import { SLOTS, type P } from "./run.ts";

export const TAG = "alp:sled";
const SAY = 1_000, SILENT = 5_000, ASK = 3_000;
export interface Out { tag: typeof TAG; slot: number; st: 0 | 1 | 2 | 3; at: [number, number, number]; z: number; guest: string; third?: string } // guest: on the bench, third: at the back, "" nobody, not said: there is no such place. st 0: given up, 1: waiting, 2: under way, 3: down. at: where it started
export type Place = 1 | 2; // the bench, the runners: what the ride's graph is told (RideGraph.cs, guest)
export type Word = { ask: string; back: boolean } | { leave: string } | { act: number } | { hop: true } /* back to the start in the dark, everybody on it */; // may I get on your sled (back: I can stand, too), I got off it, what all three do in the air
export type News = { kind: "on"; uid: string; slot: number; place: Place } | { kind: "taken" } | { kind: "off" } | { kind: "down" } | { kind: "slot"; was: number; slot: number };
const whole = (v: unknown, hi: number) => typeof v === "number" && Number.isInteger(v) && v >= 0 && v <= hi, within = (v: unknown, lo: number, hi: number) => typeof v === "number" && v >= lo && v <= hi, name = (v: unknown) => typeof v === "string" && v.length <= 80;
// a place far from the start is nobody's sled
export function readSled(m: Record<string, unknown>, slots = SLOTS): Out | Word | null {
    if (m.ask !== undefined) return name(m.ask) && m.ask ? { ask: m.ask as string, back: m.back === true } : null;
    if (m.leave !== undefined) return name(m.leave) && m.leave ? { leave: m.leave as string } : null;
    if (m.act !== undefined) return whole(m.act, 9) ? { act: m.act as number } : null;
    if (m.hop !== undefined) return m.hop === true ? { hop: true } : null;
    const at = m.at as unknown[]; if (!Array.isArray(at) || at.length !== 3 || !within(at[0], -40, 15) || !within(at[1], -60, 60) || !within(at[2], -100, 152) /* the trick ramp starts up there */) return null;
    if (!whole(m.slot, slots - 1) || !whole(m.st, 3) || typeof m.z !== "number" || !Number.isFinite(m.z) || !name(m.guest) || (m.third !== undefined && (!name(m.third) || (m.third && m.third === m.guest)))) return null;
    return { tag: TAG, slot: m.slot as number, st: m.st as Out["st"], at: at as Out["at"], z: m.z, guest: m.guest as string, ...(m.third === undefined ? {} : { third: m.third as string }) };
}

// spots: how many places to click there are for friends' sleds that wait. spot: one of them is put there, or put away
export function makeSleds(w: { me(): string; now(): number; shout(m: object): void; present?(uid: string): boolean; rides(slot: number): string | null; spots?: number; spot?(i: number, at: P | null): void; act?(n: number): void; hop?(): void }) {
    type Heard = Out & { heard: number };
    const others = new Map<string, Heard>(), sits = new Map<string, { slot: number; until: number }>() /* friends on sleds: where, as last heard */, spots: (string | null)[] = Array(w.spots ?? 0).fill(null);
    let mine: Out | null = null, said = 0, asked: { uid: string; at: number } | null = null, behind: { uid: string; slot: number; place: Place; down: boolean } | null = null;
    const say = () => { if (mine) { said = w.now(); seated(mine); w.shout(mine); } };
    const live = (o: Heard) => w.now() - o.heard < SILENT;
    const ask = (uid: string) => { asked = { uid, at: w.now() }; w.shout({ tag: TAG, ask: uid, back: true }); };
    const placeOf = (o: Out, uid: string): Place | 0 => (o.guest === uid ? 1 : o.third === uid ? 2 : 0), room = (o: Out) => !o.guest || o.third === "";
    const waits = (uid: string, o: Heard) => o.st === 1 && room(o) && live(o) && w.rides(o.slot) === uid;
    const seated = (o: Out) => { for (const uid of [o.guest, o.third]) if (uid) sits.set(uid, { slot: o.slot, until: w.now() + SILENT }); };
    // each waiting sled keeps its spot for as long as it waits
    function point() {
        const there = [...others].filter(([uid, o]) => waits(uid, o)), free = there.filter(([uid]) => !spots.includes(uid));
        spots.forEach((uid, i) => {
            if (uid && there.some(([u]) => u === uid)) return; const next = free.shift(); if (!uid && !next) return;
            spots[i] = next ? next[0] : null; w.spot?.(i, next ? { x: next[1].at[0], y: next[1].at[1], z: next[1].at[2] } : null);
        });
    }
    return {
        // a click on one that waits
        join(i: number): boolean { const uid = spots[i]; if (!uid) return false; ask(uid); return true; },
        drive(at: P, slot: number) { mine = { tag: TAG, slot, st: 1, at: [at.x, at.y, at.z], z: at.z, guest: "", third: "" }; asked = null; say(); },
        /** the same sled waits again at a start, whoever sits on it stays on it: the trick ramp, run after run */
        again(at: P, slot: number) { if (!mine) { this.drive(at, slot); return; } mine = { ...mine, slot, st: 1, at: [at.x, at.y, at.z], z: Math.round(at.z) }; say(); },
        // the page of the one who steers: a new board number after getting on again, under way, down, given up
        now(st: 1 | 2 | 3, z: number, slot: number) { if (!mine) return; const fresh = st !== mine.st || slot !== mine.slot; mine = { ...mine, st, z: Math.round(z), slot }; if (fresh) say(); },
        release() { if (!mine) return; mine = { ...mine, st: 0 }; say(); mine = null; },
        off() { sits.delete(w.me()); if (behind) w.shout({ tag: TAG, leave: behind.uid }); behind = null; asked = null; }, // its driver gives the place away again
        act(n: number) { if (mine && (mine.guest || mine.third)) w.shout({ tag: TAG, act: n }); },
        hop() { if (mine && (mine.guest || mine.third)) w.shout({ tag: TAG, hop: true }); }, /** the sled under this guest stands at a start */ stands: () => !!behind && others.get(behind.uid)?.st === 1,
        steering: () => mine, guests: () => (mine ? [mine.guest, mine.third ?? ""].filter(Boolean) : []), with: () => behind,
        /** somebody sits behind or stands at the back of it, also when the one who steered has just got off */
        sat: (slot: number) => [...sits].some(([uid, s]) => s.slot === slot && s.until > w.now() && w.present?.(uid) !== false),
        z: () => (behind ? others.get(behind.uid)?.z ?? 0 : 0),
        // where a friend has just got on this player's sled, else 0
        hear(uid: string, m: Out | Word): Place | 0 {
            if (uid === w.me()) return 0;
            if ("act" in m) { if (behind?.uid === uid) w.act?.(m.act); return 0; }
            if ("hop" in m) { if (behind?.uid === uid) w.hop?.(); return 0; }
            if ("leave" in m) { sits.delete(uid); if (mine && m.leave === w.me() && placeOf(mine, uid)) { mine = placeOf(mine, uid) === 1 ? { ...mine, guest: "" } : { ...mine, third: "" }; say(); } return 0; }
            if ("ask" in m) {
                if (!mine || m.ask !== w.me()) return 0; const place = mine.st !== 1 || placeOf(mine, uid) ? 0 : !mine.guest ? 1 : !mine.third && m.back ? 2 : 0;
                if (place) mine = place === 1 ? { ...mine, guest: uid } : { ...mine, third: uid }; say(); return place;
            }
            others.set(uid, { ...m, heard: w.now() }); seated(m); return 0;
        },
        tick(): News | null {
            const now = w.now(); if (mine && now - said >= SAY) { if (mine.guest && w.present && !w.present(mine.guest)) mine = { ...mine, guest: "" }; if (mine.third && w.present && !w.present(mine.third)) mine = { ...mine, third: "" }; say(); }
            for (const [uid, o] of others) if (!live(o) || o.st === 0) { if (behind?.uid !== uid) others.delete(uid); }
            point();
            if (behind) {
                const o = others.get(behind.uid);
                if (!o || !live(o) || o.st === 0 || placeOf(o, w.me()) !== behind.place || (w.present && !w.present(behind.uid))) { sits.delete(w.me()); w.shout({ tag: TAG, leave: behind.uid }); behind = null; return { kind: "off" }; }
                if (o.slot !== behind.slot) { const was = behind.slot; behind.slot = o.slot; return { kind: "slot", was, slot: o.slot }; }
                if (o.st === 3 && !behind.down) { behind.down = true; return { kind: "down" }; }
                return null;
            }
            if (!asked) return null;
            const { uid } = asked, o = others.get(uid);
            const place = o ? placeOf(o, w.me()) : 0;
            if (o && place && o.st > 0 && live(o) && o.heard >= asked.at && w.rides(o.slot) === uid) { asked = null; behind = { uid, slot: o.slot, place, down: false }; return { kind: "on", uid, slot: o.slot, place }; }
            if (now - asked.at > ASK) { asked = null; return { kind: "taken" }; }
            return null;
        },
    };
}
export type Sleds = ReturnType<typeof makeSleds>;
