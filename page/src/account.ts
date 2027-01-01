// Progress on the player's SideQuest account, so it follows them to every headset. The device keeps its own copy, and the game never depends on the server (alpspace-server/).
// Two copies are joined, never chosen between: every design from both, the best of each record. So it doesn't matter which one is newer.
import { type ScoreServer, scoreServer } from "altspacevr-kit/features";
import { type Best, freshTracks, LATER, type Progress, readProgress } from "./tricks.ts";

const SERVER = "https://alpspace-saves.bonto.page", SLOT = "progress";
export const SAVE = "alpspace.progress.v1", OWNER = "alpspace.progress.owner", OTHERS = "alpspace.progress.of."; // on the device: the progress in use, whose it is, and that of the others who play on it
export const RETRIES = [2000, 5000, 15e3, 6e4], AFTER = 3000; // ms: a sleeping server needs a while to wake up; and how long finds are gathered before they are sent
// asking again changes nothing: Unity's Play mode has no accounts
const FINAL = new Set(["play-mode", "token-wrong-world", "origin-unset"]);

const union = <T>(a: readonly T[], b: readonly T[]) => [...new Set([...a, ...b])];
const either = (a: readonly number[], b: readonly number[]) => Array.from({ length: Math.max(a.length, b.length) }, (_, i) => (a[i] ?? 0) | (b[i] ?? 0)); // every check mark of both
const quicker = (a: number, b: number) => (a && b ? Math.min(a, b) : a || b); // 0 is none yet
const best = (a: Best, b: Best): Best => ({ race: quicker(a.race, b.race), trick: Math.max(a.trick, b.trick), bells: union(a.bells, b.bells) });
/** Both must have been through freshTracks, so that their records are of the same tracks. What only one can be (the mountain last looked at, the gear worn) is mine. */
export function joined(mine: Progress, other: Progress): Progress {
    const past = { ...other.past };
    for (const [id, p] of Object.entries(mine.past)) past[id] = past[id] ? { race: quicker(p.race, past[id].race), bells: union(p.bells, past[id].bells) } : p;
    const mountains = Object.fromEntries(LATER.map(id => [id, best(mine[id], other[id])])) as Pick<Progress, typeof LATER[number]>;
    return { ...mine, ...best(mine, other), ...mountains, career: Math.max(mine.career, other.career), feats: union(mine.feats, other.feats), skins: union(mine.skins, other.skins), learned: union(mine.learned, other.learned), past, landed: either(mine.landed, other.landed) };
}
/** Whoever has never ridden on this device: then the gear worn elsewhere comes along too. */
export const untouched = (p: Progress) => p.career === 0 && p.skins.length < 2 && p.gear === 0;
const more = (a: Progress, b: Progress) => a.career > b.career || a.skins.length > b.skins.length || a.feats.length > b.feats.length;
const same = (a: unknown, b: unknown): boolean => {
    if (typeof a !== "object" || typeof b !== "object" || !a || !b) return a === b;
    const ka = Object.keys(a), kb = Object.keys(b); return ka.length === kb.length && ka.every(k => same((a as Record<string, unknown>)[k], (b as Record<string, unknown>)[k]));
};

export type Link = Pick<ScoreServer, "loadSave" | "save" | "flushSaves">;
/** Only the published world has accounts: not Unity's Play mode, not the tests. */
export const linkOf = (scene: BS.Scene): Link => typeof scene.GetRoleToken !== "function" || ["localhost", "127.0.0.1"].includes(globalThis.location?.hostname)
    ? { loadSave: async () => ({ ok: false, reason: "play-mode", message: "" }), save() {}, flushSaves: async () => {} } : scoreServer(scene, { url: SERVER, saveAfterMs: 60e3, tell: message => console.warn(`Alpspace: ${message}`) });

export interface AccountWiring {
    link: Link;
    storage: { read(key: string): unknown; write(key: string, value: unknown): unknown };
    uid(): string | undefined;
    playing(): Progress;
    /** Hands the game what it goes on with, once its rider stands at the hut. It is asked for then, so nothing earned in between is lost. news: there is something in it this device did not know */
    take(next: (now: Progress) => Progress, news: boolean): void;
    finishes: Readonly<Record<string, number>>;
    wait?(ms: number): Promise<void>;
    day?(): number;
}
export function makeAccount(w: AccountWiring) {
    const wait = w.wait ?? (ms => new Promise<void>(done => setTimeout(done, ms))), read = (raw: unknown) => freshTracks(readProgress(raw), w.finishes);
    let open = false, busy = false, again = false, timer: ReturnType<typeof setTimeout> | undefined;
    type Raw = Record<string, unknown>;
    async function load(): Promise<{ raw: Raw | null } | "never" | "later"> {
        const answer = await w.link.loadSave(SLOT).catch(() => ({ ok: false as const, reason: "crashed" }));
        if (!answer.ok) return FINAL.has(answer.reason) ? "never" : "later";
        const { data, savedAt } = answer.value;
        if (data === null) return savedAt === null ? { raw: null } : "never"; // there is a save, but nobody can read it: left alone
        return typeof data === "object" && !Array.isArray(data) ? { raw: data as Raw } : "never";
    }
    /** What goes up. A newer page may have put things there that this one doesn't know: they stay. */
    function parcel(p: Progress, raw: Raw | null): Raw {
        const kept = (key: "skins" | "feats") => union<unknown>(p[key], Array.isArray(raw?.[key]) ? raw[key] : []);
        return JSON.parse(JSON.stringify({ ...raw, ...p, skins: kept("skins"), feats: kept("feats") })) as Raw;
    }
    /** Read, join, write: what another device has put there meanwhile is never written over. */
    async function push() {
        if (busy) { again = true; return; }
        busy = true;
        try {
            do {
                again = false;
                const got = await load(); if (typeof got === "string") return; // it goes up with the next change, or on the next visit
                const now = w.playing(), theirs = got.raw && read(got.raw), next = theirs ? joined(now, theirs) : now;
                if (theirs && more(next, now)) w.take(p => joined(p, theirs), true);
                const up = parcel(next, got.raw); if (got.raw && same(up, got.raw)) continue;
                w.link.save(SLOT, up); await w.link.flushSaves();
            } while (again);
        } finally { busy = false; }
    }
    async function start() {
        for (let tries = 0; ; tries++) {
            const got = await load();
            if (typeof got === "object") {
                const uid = w.uid(), owner = w.storage.read(OWNER), theirs = got.raw && read(got.raw), stranger = Boolean(uid && typeof owner === "string" && owner !== uid);
                if (got.raw) w.link.save(`day${w.day?.() ?? new Date().getUTCDay()}`, got.raw); // seven copies, one for each day of the week, in case a save ever goes wrong
                const mineOf = (now: Progress) => { const own = stranger ? read(w.storage.read(OTHERS + uid)) : now; return theirs ? { ...joined(own, theirs), gear: untouched(own) ? theirs.gear : own.gear } : own; };
                // all of it at the moment the game takes it: before that nothing is written, or somebody else's boards would go up to this account
                w.take(now => {
                    const mine = mineOf(now);
                    if (stranger) w.storage.write(OTHERS + String(owner), now); // somebody else played here last: theirs is put aside for them
                    if (uid) w.storage.write(OWNER, uid);
                    open = true; changed(); return mine;
                }, stranger ? !untouched(mineOf(w.playing())) : more(mineOf(w.playing()), w.playing()));
                return true;
            }
            if (got === "never" || tries >= RETRIES.length) return false;
            await wait(RETRIES[tries]);
        }
    }
    /** Something was earned or chosen. Nothing goes up before the account's own save was read. */
    function changed() { if (!open) return; clearTimeout(timer); timer = setTimeout(() => void push().catch(e => console.error("Alpspace: the account could not be told", e)), AFTER); }
    return { start, changed, push };
}
