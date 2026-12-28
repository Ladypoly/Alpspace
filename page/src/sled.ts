// The sleds for two at the start of the free ride. Whoever clicks one first steers it and waits a moment for a friend; whoever clicks it then sits down behind.
// The one who steers says every second where the sled is; nobody hosts. No app calls in here.
import places from "../../Assets/Alpspace/Ride/sleds.json" with { type: "json" };
import type { P } from "./run.ts";

export const TAG = "alp:sled", WAIT = 14_000, SOON = 3_000; // how long it waits for a friend, and how soon it goes once one sits behind
const SAY = 1_000, SILENT = 5_000, ASK = 3_000, NEAR = 60; // NEAR: how far down the parked one is back in its place, for the next two
export const SLEDS: readonly P[] = (places as number[][]).map(([x, y, z]) => ({ x, y, z }));
export interface Out { tag: typeof TAG; k: number; slot: number; st: 0 | 1 | 2 | 3; z: number; guest: string } // st 0: given up, 1: waiting, 2: under way, 3: down
export type News = { kind: "on"; uid: string; slot: number } | { kind: "taken" } | { kind: "off" } | { kind: "down" } | { kind: "slot"; was: number; slot: number };
const whole = (v: unknown, hi: number) => typeof v === "number" && Number.isInteger(v) && v >= 0 && v <= hi;
export function readSled(m: Record<string, unknown>): Out | { ask: number } | null {
    if (m.ask !== undefined) return whole(m.ask, SLEDS.length - 1) ? { ask: m.ask as number } : null;
    if (!whole(m.k, SLEDS.length - 1) || !whole(m.slot, 7) || !whole(m.st, 3) || typeof m.z !== "number" || !Number.isFinite(m.z) || typeof m.guest !== "string" || m.guest.length > 80) return null;
    return { tag: TAG, k: m.k as number, slot: m.slot as number, st: m.st as Out["st"], z: m.z, guest: m.guest };
}

export function makeSleds(w: { me(): string; now(): number; shout(m: object): void; present?(uid: string): boolean; rides(slot: number): string | null; show(k: number, on: boolean): void }) {
    const others = new Map<string, Out & { heard: number }>(), parked = SLEDS.map(() => true);
    let mine: Out | null = null, said = 0, asked: { k: number; at: number } | null = null, behind: { uid: string; slot: number; down: boolean } | null = null;
    const say = () => { if (mine) { said = w.now(); w.shout(mine); } };
    const live = (o: Out & { heard: number }) => w.now() - o.heard < SILENT;
    const waits = (k: number) => [...others].find(([, o]) => o.k === k && o.st === 1 && !o.guest && live(o));
    return {
        // "ask": somebody waits on it, and is asked. "drive": it is this player's
        press(k: number): "ask" | "drive" | "full" {
            const at = waits(k); if (at) { asked = { k, at: w.now() }; w.shout({ tag: TAG, ask: k, to: at[0] }); return "ask"; }
            return [...others.values()].some(o => o.k === k && o.st === 1 && live(o)) ? "full" : "drive";
        },
        drive(k: number, slot: number) { mine = { tag: TAG, k, slot, st: 1, z: SLEDS[k].z, guest: "" }; asked = null; say(); },
        // the page of the one who steers: a new board number after getting on again, under way, down, given up
        now(st: 1 | 2 | 3, z: number, slot: number) { if (!mine) return; const fresh = st !== mine.st || slot !== mine.slot; mine = { ...mine, st, z: Math.round(z), slot }; if (fresh) say(); },
        release() { if (!mine) return; mine = { ...mine, st: 0 }; say(); mine = null; },
        off() { behind = null; asked = null; },
        steering: () => mine, guest: () => mine?.guest ?? "", with: () => behind,
        z: () => (behind ? others.get(behind.uid)?.z ?? 0 : 0),
        // true: a friend has just sat down behind this player
        hear(uid: string, m: Out | { ask: number }): boolean {
            if (uid === w.me()) return false;
            if ("ask" in m) { if (!mine || mine.k !== m.ask || mine.st !== 1 || (mine.guest && mine.guest !== uid)) { if (mine) say(); return false; } const fresh = !mine.guest; mine = { ...mine, guest: uid }; say(); return fresh; }
            others.set(uid, { ...m, heard: w.now() }); return false;
        },
        tick(): News | null {
            const now = w.now(); if (mine && now - said >= SAY) { if (mine.guest && w.present && !w.present(mine.guest)) mine = { ...mine, guest: "" }; say(); }
            for (const [uid, o] of others) if (!live(o) || o.st === 0) { if (behind?.uid !== uid) others.delete(uid); }
            SLEDS.forEach((_, k) => { const on = !(mine?.k === k && mine.z < NEAR) && ![...others.values()].some(o => o.k === k && o.st > 0 && o.z < NEAR && live(o)); if (on !== parked[k]) w.show(k, parked[k] = on); });
            if (behind) {
                const o = others.get(behind.uid);
                if (!o || !live(o) || o.st === 0 || o.guest !== w.me() || (w.present && !w.present(behind.uid))) { behind = null; return { kind: "off" }; }
                if (o.slot !== behind.slot) { const was = behind.slot; behind.slot = o.slot; return { kind: "slot", was, slot: o.slot }; }
                if (o.st === 3 && !behind.down) { behind.down = true; return { kind: "down" }; }
                return null;
            }
            if (!asked) return null;
            const to = [...others].find(([uid, o]) => o.k === asked!.k && o.st > 0 && o.guest === w.me() && live(o) && w.rides(o.slot) === uid);
            if (to) { asked = null; behind = { uid: to[0], slot: to[1].slot, down: false }; return { kind: "on", uid: to[0], slot: to[1].slot }; }
            if (now - asked.at > ASK) { asked = null; return { kind: "taken" }; }
            return null;
        },
    };
}
export type Sleds = ReturnType<typeof makeSleds>;
