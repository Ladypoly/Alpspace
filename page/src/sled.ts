// Sleds for two on the free ride, any number of them at any place: each is one that somebody took off the hut's wall and laid in the snow (lay.ts). Whoever clicks it
// steers it and stands still until they push forward; whoever clicks it meanwhile sits down behind. A sled is known by who steers it.
// The one who steers says every second where the sled is; nobody hosts. No app calls in here.
import { SLOTS, type P } from "./run.ts";

export const TAG = "alp:sled";
const SAY = 1_000, SILENT = 5_000, ASK = 3_000;
export interface Out { tag: typeof TAG; slot: number; st: 0 | 1 | 2 | 3; at: [number, number, number]; z: number; guest: string } // st 0: given up, 1: waiting, 2: under way, 3: down. at: where it started
export type News = { kind: "on"; uid: string; slot: number } | { kind: "taken" } | { kind: "off" } | { kind: "down" } | { kind: "slot"; was: number; slot: number };
const whole = (v: unknown, hi: number) => typeof v === "number" && Number.isInteger(v) && v >= 0 && v <= hi, within = (v: unknown, lo: number, hi: number) => typeof v === "number" && v >= lo && v <= hi, name = (v: unknown) => typeof v === "string" && v.length <= 80;
// a place far from the start is nobody's sled
export function readSled(m: Record<string, unknown>, slots = SLOTS): Out | { ask: string } | null {
    if (m.ask !== undefined) return name(m.ask) && m.ask ? { ask: m.ask as string } : null;
    const at = m.at as unknown[]; if (!Array.isArray(at) || at.length !== 3 || !within(at[0], -15, 15) || !within(at[1], -60, 3) || !within(at[2], 10, 152)) return null;
    if (!whole(m.slot, slots - 1) || !whole(m.st, 3) || typeof m.z !== "number" || !Number.isFinite(m.z) || !name(m.guest)) return null;
    return { tag: TAG, slot: m.slot as number, st: m.st as Out["st"], at: at as Out["at"], z: m.z, guest: m.guest as string };
}

// spots: how many places to click there are for friends' sleds that wait. spot: one of them is put there, or put away
export function makeSleds(w: { me(): string; now(): number; shout(m: object): void; present?(uid: string): boolean; rides(slot: number): string | null; spots?: number; spot?(i: number, at: P | null): void }) {
    type Heard = Out & { heard: number };
    const others = new Map<string, Heard>(), spots: (string | null)[] = Array(w.spots ?? 0).fill(null);
    let mine: Out | null = null, said = 0, asked: { uid: string; at: number } | null = null, behind: { uid: string; slot: number; down: boolean } | null = null;
    const say = () => { if (mine) { said = w.now(); w.shout(mine); } };
    const live = (o: Heard) => w.now() - o.heard < SILENT;
    const ask = (uid: string) => { asked = { uid, at: w.now() }; w.shout({ tag: TAG, ask: uid }); };
    const waits = (uid: string, o: Heard) => o.st === 1 && !o.guest && live(o) && w.rides(o.slot) === uid;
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
        drive(at: P, slot: number) { mine = { tag: TAG, slot, st: 1, at: [at.x, at.y, at.z], z: at.z, guest: "" }; asked = null; say(); },
        // the page of the one who steers: a new board number after getting on again, under way, down, given up
        now(st: 1 | 2 | 3, z: number, slot: number) { if (!mine) return; const fresh = st !== mine.st || slot !== mine.slot; mine = { ...mine, st, z: Math.round(z), slot }; if (fresh) say(); },
        release() { if (!mine) return; mine = { ...mine, st: 0 }; say(); mine = null; },
        off() { behind = null; asked = null; },
        steering: () => mine, guest: () => mine?.guest ?? "", with: () => behind,
        z: () => (behind ? others.get(behind.uid)?.z ?? 0 : 0),
        // true: a friend has just sat down behind this player
        hear(uid: string, m: Out | { ask: string }): boolean {
            if (uid === w.me()) return false;
            if ("ask" in m) { if (!mine || m.ask !== w.me()) return false; if (mine.st !== 1 || (mine.guest && mine.guest !== uid)) { say(); return false; } const fresh = !mine.guest; mine = { ...mine, guest: uid }; say(); return fresh; }
            others.set(uid, { ...m, heard: w.now() }); return false;
        },
        tick(): News | null {
            const now = w.now(); if (mine && now - said >= SAY) { if (mine.guest && w.present && !w.present(mine.guest)) mine = { ...mine, guest: "" }; say(); }
            for (const [uid, o] of others) if (!live(o) || o.st === 0) { if (behind?.uid !== uid) others.delete(uid); }
            point();
            if (behind) {
                const o = others.get(behind.uid);
                if (!o || !live(o) || o.st === 0 || o.guest !== w.me() || (w.present && !w.present(behind.uid))) { behind = null; return { kind: "off" }; }
                if (o.slot !== behind.slot) { const was = behind.slot; behind.slot = o.slot; return { kind: "slot", was, slot: o.slot }; }
                if (o.st === 3 && !behind.down) { behind.down = true; return { kind: "down" }; }
                return null;
            }
            if (!asked) return null;
            const { uid } = asked, o = others.get(uid);
            if (o && o.st > 0 && o.guest === w.me() && live(o) && w.rides(o.slot) === uid) { asked = null; behind = { uid, slot: o.slot, down: false }; return { kind: "on", uid, slot: o.slot }; }
            if (now - asked.at > ASK) { asked = null; return { kind: "taken" }; }
            return null;
        },
    };
}
export type Sleds = ReturnType<typeof makeSleds>;
