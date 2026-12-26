// The cable car. Whoever has to wait for the hut or a slope waits in its cabin, where the board shows how far the download is.
// What is here already, or a moment later, is reached without it.
import type { Maps, Place } from "./maps.ts";
import type { P } from "./run.ts";

export const SEAT: P = { x: 0, y: 1940.05, z: 1249.65 }; // the cabin's floor, seen from the hut
export const HOME: P = { x: 0, y: .05, z: 4.5 }, ARRIVAL: P = { x: 0, y: .05, z: -12.2 };
const SOON = 1200, STAY = 2600, LOOK = 200, TIP = 5500, AGAIN = 4000;
const NAMES = { hut: "SKI HUT", village: "VILLAGE RUN", ember: "EMBER BOWL", thaw: "FIRST THAW", city: "WHITEOUT CITY", rails: "RUNAWAY EXPRESS", wave: "FROZEN WAVE", abyss: "BLACK ABYSS", fair: "MIDNIGHT FAIR", dragon: "DRAGON'S REST", moon: "MOON DROP" } as const;
// one mountain in memory at a time, and the hut belongs to the first one
const ALL = Object.keys(NAMES) as (keyof typeof NAMES)[], NEAR = (w: string) => w === "hut" || w === "village";
const APART = Object.fromEntries(ALL.map(w => [w, ALL.filter(o => o !== w && !(NEAR(w) && NEAR(o)))])) as Record<keyof typeof NAMES, (keyof typeof NAMES)[]>;
export interface TravelWiring {
    maps: Maps;
    say(name: string, text: string): void;
    tell(message: string, value: number): unknown; // to the board's own graph
    teleport(at: P, yaw: number): Promise<unknown>;
    carry(move: () => Promise<void>): Promise<unknown>; // eyes shut, moved, eyes open
    distant(on: boolean): unknown; // the parts of the first mountain that nobody can see from the hut
    wait(ms: number): Promise<void>;
    tips: readonly string[];
}
export type Where = keyof typeof NAMES;

export function makeTravel(w: TravelWiring, aboard = true) {
    const clear = (where: Where) => { for (const other of APART[where]) w.maps[other].drop(); };
    let up = true; // at the hut, where they stay off
    let trips = 0, inside = aboard, tip = Math.floor(Math.random() * w.tips.length);
    // the board, until the place stands or has failed
    async function ride(place: Place, where: Where, name: string) {
        let over = false, shown = -1, stayed = 0, ok = false;
        void w.tell("Cabin:goal", where === "hut" ? 0 : 1);
        const load = place.load().then(done => { ok = done; over = true; });
        const show = (to: number) => { if (to === shown) return; shown = to; w.say("Trip", `${name}   ${to}%`); void w.tell("Cabin:go", to / 100); };
        for (;;) {
            if (stayed % TIP < LOOK) w.say("Tip", w.tips[tip++ % w.tips.length]);
            if (over && (!ok || stayed >= STAY)) break;
            show(Math.max(shown, over ? 100 : Math.min(98, Math.floor(place.progress() * 100)))); // the last bit is unpacking
            await w.wait(LOOK); stayed += LOOK;
        }
        await load; if (ok) { show(100); await w.wait(700); }
        return ok;
    }
    // true once it stands. The player may then still be where they were, or in the cabin: the caller takes them on.
    async function to(where: Where, leave?: () => Promise<void>, name: string = NAMES[where]): Promise<boolean> {
        if (where !== "hut") { up = false; void w.distant(true); }
        const place = w.maps[where]; if (place.ready()) return true;
        trips++;
        try {
            if (!inside) {
                if (!APART[where].includes("hut") && await Promise.race([place.load(), w.wait(SOON).then(() => false)])) return true;
                w.say("Trip", name); void w.tell("Cabin:goal", where === "hut" ? 0 : 1);
                await w.carry(async () => { await leave?.(); await w.teleport(SEAT, 0); await w.tell("World:slope", 0); }); inside = true; clear(where);
            }
            while (!await ride(place, where, name)) {
                w.say("Trip", "HELD UP BY THE STORM"); w.say("Tip", where === "hut" ? "Trying again in a moment" : "No way through. Back to the hut"); await w.wait(AGAIN);
                if (where !== "hut") return false; // the hut is the way out of here, so that one is tried until it comes
            }
            return true;
        } finally { trips--; }
    }
    async function home(at: P = HOME, leave?: () => Promise<void>, yaw = 0) {
        trips++;
        try {
            let left = false; const once = async () => { if (!left) { left = true; await leave?.(); } };
            await to("hut", once); await w.carry(async () => { await once(); await w.teleport(at, yaw); await w.tell("World:slope", 0); }); inside = false; up = true; clear("hut"); void w.distant(false);
            void w.maps.village.load().then(ok => { if (ok && up) void w.distant(false); }); // the view from the terrace, and the slope most will ride next
        } finally { trips--; }
    }
    return { to, home, busy: () => trips > 0, out() { inside = false; } };
}
export type Travel = ReturnType<typeof makeTravel>;
