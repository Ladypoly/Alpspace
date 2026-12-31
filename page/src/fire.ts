// What burns behind a board, for everyone else to see: the flames of a boost, the sparks of a special, the glow of an endless boost. The ride's graph says when it burns; this says it to
// the room, once whenever it changes, and now and then in between for whoever missed it or came later. The board's graph puts out by itself what it hears no more of. No app calls in here.
import { SLOTS } from "./run.ts";

export const FIRE = "alp:fire", AGAIN = 1200, OUT = 350; // OUT: a hop over a bump is no end of a boost
export type Hot = 0 | 1 | 2 | 3 | 4; // 1 a boost, 2 a special, 3 endless and not burning now, 4 endless and burning. What the board's graph is told (RideGraph.Board)
/** Pages from before there were specials to see say only on or off, and hear only that */
export const says = (slot: number, hot: Hot) => ({ tag: FIRE, slot, on: hot !== 0 && hot !== 3, hot });
export function readFire(m: Record<string, unknown>): { slot: number; hot: Hot } | null {
    const { slot, on, hot } = m; if (!Number.isInteger(slot) || (slot as number) < 0 || (slot as number) >= SLOTS || typeof on !== "boolean") return null;
    if (hot === undefined) return { slot: slot as number, hot: on ? 1 : 0 };
    return Number.isInteger(hot) && (hot as number) >= 0 && (hot as number) <= 4 ? { slot: slot as number, hot: hot as Hot } : null;
}
export function makeFire(say: (hot: Hot) => void) {
    let was: Hot = 0, said = 0, seen = -Infinity;
    return (now: number, burning: boolean, special = false, endless = false) => {
        if (burning) seen = now; const burns = now - seen < OUT, hot: Hot = special ? 2 : endless ? (burns ? 4 : 3) : burns ? 1 : 0;
        if (hot !== was || (hot && (burning || hot === 2 || hot === 3) && now - said >= AGAIN)) { was = hot; said = now; say(hot); }
    };
}
