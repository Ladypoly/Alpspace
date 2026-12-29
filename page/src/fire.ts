// Who is boosting, for everyone else to see: the flames behind a friend's board. The ride's graph says when it burns; this says it to the room, once when it lights, once when it
// goes out, and now and then in between for whoever missed it. The board's graph puts out by itself what it hears no more of. No app calls in here.
import { SLOTS } from "./run.ts";

export const FIRE = "alp:fire", AGAIN = 1200, OUT = 350; // OUT: a hop over a bump is no end of a boost
export function readFire(m: Record<string, unknown>): { slot: number; on: boolean } | null {
    const { slot, on } = m; return Number.isInteger(slot) && (slot as number) >= 0 && (slot as number) < SLOTS && typeof on === "boolean" ? { slot: slot as number, on } : null;
}
export function makeFire(say: (on: boolean) => void) {
    let on = false, said = 0, seen = 0;
    return (now: number, burning: boolean) => {
        if (burning) { seen = now; if (!on || now - said >= AGAIN) { on = true; said = now; say(true); } }
        else if (on && now - seen >= OUT) { on = false; say(false); }
    };
}
