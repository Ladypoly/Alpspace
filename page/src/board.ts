// The hut's leaderboard: five best per mode, in the space's state. Every page puts its own best back if a write was lost.
import type { Store } from "altspacevr-kit/sdk";
import { big, clock } from "./tricks.ts";

export interface Entry { uid: string; name: string; best: number }
export type Kind = "race" | "trick";
export const ROWS = 5;
const better = (kind: Kind) => (a: Entry, b: Entry) => (kind === "race" ? a.best - b.best : b.best - a.best);

export function readEntries(raw: unknown): Entry[] {
    if (!Array.isArray(raw)) return [];
    return raw.filter((e): e is Entry => Boolean(e) && typeof e.uid === "string" && typeof e.name === "string" && Number.isFinite(e.best) && e.best > 0)
        .slice(0, ROWS).map(e => ({ uid: e.uid, name: e.name.replace(/[<>]/g, "").slice(0, 18), best: e.best }));
}
// the list with this result in it, or null when it changes nothing
export function merged(kind: Kind, list: readonly Entry[], mine: Entry): Entry[] | null {
    const own = list.find(e => e.uid === mine.uid);
    if (own && better(kind)(own, mine) <= 0) return null;
    const next = [...list.filter(e => e.uid !== mine.uid), mine].sort(better(kind)).slice(0, ROWS);
    return next.some(e => e.uid === mine.uid) ? next : null;
}
export async function wireBoard(store: Store, me: () => Entry | null, best: (kind: Kind) => number, show: (text: string) => void, slope = "", title = "", free = false, off = 0) { // off: seconds the gates of this track take off, see GATE_BONUS in run.ts
    const lists: Record<Kind, Entry[]> = { race: [], trick: [] };
    const draw = () => {
        const rows = (kind: Kind, form: (n: number) => string) => lists[kind].length ? lists[kind].map((e, i) => `${i + 1}  ${e.name}  <color=#FFD640>${form(e.best)}</color>`).join("\n") : "Nobody yet. Be the first!";
        // as large as the board can hold: twelve lines at 100 %
        if (free) { const lines = 2 + Math.max(1, lists.trick.length); show(`<size=${Math.min(170, Math.floor(1200 / lines))}%><b>${title}</b>\n<color=#FFC21A>MOST TRICK POINTS ON THE WAY DOWN</color>\n${rows("trick", big)}</size>`); return; }
        const lines = 2 + (title ? 1 : 0) + Math.max(1, lists.race.length) + Math.max(1, lists.trick.length);
        show(`<size=${Math.min(170, Math.floor(1200 / lines))}%>${title ? `<b>${title}</b>\n` : ""}<color=#FF5A4A>RACE</color>\n${rows("race", n => clock(n - off))}\n<color=#FFC21A>TRICKS</color>\n${rows("trick", big)}</size>`);
    };
    const offer = (kind: Kind) => {
        const who = me(), score = best(kind);
        if (!who || !score) return;
        const next = merged(kind, lists[kind], { ...who, best: score });
        if (!next) return;
        lists[kind] = next; draw();
        void store.share(`alp.best.${slope}${kind}`, next, "Leaderboard");
    };
    for (const kind of free ? ["trick"] as const : ["race", "trick"] as const) {
        lists[kind] = readEntries(await store.read(`alp.best.${slope}${kind}`, "Leaderboard"));
        store.watch(`alp.best.${slope}${kind}`, raw => { lists[kind] = readEntries(raw); draw(); setTimeout(() => offer(kind), 1500 + Math.random() * 2500); });
        offer(kind);
    }
    draw();
    return { offer, draw };
}
