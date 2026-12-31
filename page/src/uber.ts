// The specials of one run and what three of them bring: a boost that never runs out. In a race it lasts a while and three more bring it back, everywhere else it lasts to the bottom.
// What each special is stands in tricks.ts, how it moves in tools/RideGraph.cs. No app calls in here.
import { SLOTS } from "./run.ts";
import { ALL_SPECIALS, type Special } from "./tricks.ts";

export const NEED = 3, RACE_ENDLESS = 20; // specials in one run; seconds in a race
export const FULL = .95, ENOUGH = .8, WHOLE = .97; // how full the boost has to be; how much of a special must be done on landing for its points and its letter, and for a clean one
export const FRESH_FOR = 180; // ms: the hand that closes this soon after the button was pressed in the air still meant both

export class Specials {
    count = 0; // on the way to the next endless boost: the three dots beside the bolt
    used = new Map<string, number>();
    private until = 0;
    reset() { this.count = this.until = 0; this.used.clear(); }
    endless(now: number) { return now < this.until; }
    left(now: number) { return Number.isFinite(this.until) ? Math.max(0, this.until - now) : 0; } // seconds in a race, 0 where it does not end
    /** one was started: the next without a direction is another one */
    start(name: string) { this.used.set(name, (this.used.get(name) ?? 0) + 1); }
    /** one was landed. True when it was the one that brought the endless boost */
    land(now: number, race: boolean): boolean {
        if (this.endless(now)) return false; // it pays, but nothing is saved up for later
        if (++this.count < NEED) return false;
        this.until = race ? now + RACE_ENDLESS : Infinity; return true;
    }
    /** true once, when the time in a race is over: from here on it counts from nothing */
    over(now: number): boolean { if (!this.until || now < this.until) return false; this.until = this.count = 0; return true; }
}

// Said once a special, so that friends near by can read what it was. Their pages show it only for whoever rides that board
export const UBER = "alp:uber";
export function readUber(m: Record<string, unknown>): { slot: number; move: Special } | null {
    const { slot, move } = m; if (!Number.isInteger(slot) || (slot as number) < 0 || (slot as number) >= SLOTS) return null;
    const is = ALL_SPECIALS.find(s => s.id === move); return is ? { slot: slot as number, move: is } : null;
}
