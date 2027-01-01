// The fifty boards. In the scene all are switched off, and a board nobody rides costs nothing: it is neither drawn nor sent round the room. Every page switches
// on those with a rider. The heavy part, riding, is there once (AL_Ride, tools/RideGraph.cs) and is told which board it is on, so what the page and the kit's
// mounts say to "Ride7:…" is turned here into what the scene listens for.
//   const boards = makeBoards({ tell, now, rider, own });   main.ts does it
//   boards.tell("Ride7:ride", 1)                            to this player's own ride, or to how a friend's board looks here
//   boards.tick()                                           often
import { SLOTS } from "./run.ts";

export const LINGER = 3000; // a board stays this long after its rider has got off, so that it isn't gone under somebody who gets on again
const HERS = /^Ride(\d+):(\w+)$/, LOOKS = new Set(["gear", "soft", "fire", "uber"]), CHOOSES = new Set(["ride", "guest", "home", "claim", "where"]);
export interface BoardWiring {
    tell(message: string, value: number): unknown;
    now(): number;
    rider(slot: number): string | null; // who the room says rides it
    sat?(slot: number): boolean; // a friend sits behind on it, whoever steers
    own(): number; // the board this player is on or about to get on; -1 without one
}
export function makeBoards(w: BoardWiring) {
    const free = Array<number>(SLOTS).fill(-Infinity), on = Array<boolean>(SLOTS).fill(false);
    let at = -1, riding = false, behind = false, many = 0;
    const light = (i: number) => { free[i] = w.now(); if (!on[i]) { on[i] = true; void w.tell("Boards:on", i); count(); } };
    function count() { const n = Math.max(1, on.lastIndexOf(true) + 1); if (n !== many) { many = n; void w.tell("Boards:many", n); void w.tell("Snow:many", n); } }
    // this player's ride moves over to that board. Not while they sit on another one
    function take(i: number) { light(i); if (at === i) return true; if (riding || behind) return false; at = i; void w.tell("Ride:board", i); return true; }
    function tell(message: string, value: number): unknown {
        const m = HERS.exec(message); if (!m) return w.tell(message, value);
        const i = Number(m[1]), what = m[2]; if (i >= SLOTS) return undefined;
        if (what === "ride" && !value) { if (at !== i && at !== -1) return undefined; riding = false; return w.tell("Ride:ride", 0); } // a page loaded again in the middle of a ride does not know its board yet
        if (what === "guest" && !value) { if (at !== i) return undefined; behind = false; return w.tell("Ride:guest", 0); }
        if (LOOKS.has(what)) { if (value >= 0) light(i); if (on[i]) void w.tell(`Board:${what}`, i * 100 + (value < 0 ? 99 : value)); if (i !== at || w.own() !== i) return undefined; }
        else if (CHOOSES.has(what) ? !take(i) : at !== i) return undefined;
        if (what === "ride") riding = true; if (what === "guest") behind = true; // 1 on the bench, 2 at the back
        return w.tell(`Ride:${what}`, value);
    }
    return {
        tell,
        // what the kit's mounts say. It also sends boards home that nobody rides: those are off
        kit: (message: string, value: number) => (/^Ride\d+:home$/.test(message) ? undefined : tell(message, value)),
        lit: (i: number) => on[i],
        tick() {
            const now = w.now();
            for (let i = 0; i < SLOTS; i++) {
                if (w.rider(i) !== null || w.sat?.(i) || w.own() === i || (at === i && (riding || behind))) light(i);
                else if (on[i] && now - free[i] > LINGER) { on[i] = false; void w.tell("Boards:off", i); count(); }
            }
        },
    };
}
export type Boards = ReturnType<typeof makeBoards>;
