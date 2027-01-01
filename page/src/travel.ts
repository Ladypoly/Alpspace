// The cable car. Whoever has to wait for the hut or a slope waits in its cabin, where the board shows how far the download is.
// What is here already, or a moment later, is reached without it, unless a group boarded at the hut: that one always rides, in a cabin of its own.
import layout from "../../Assets/Alpspace/Hub/hub_layout.json" with { type: "json" };
import type { Maps, Place } from "./maps.ts";
import type { P } from "./run.ts";
import { type Clock, covered, sure, ways } from "./sure.ts";

export const SEAT: P = { x: 0, y: 1940.05, z: 1250.25 }; // the cabin's floor, seen from the hut
const TO_DOOR = 180; // whoever is set down in a car looks at its door, with the board over it
// on the platform in front of the gondola, looking at the hut: for whoever finds it full. Friends stand side by side
export const OFF_YAW = -138; const DOCK = layout.cableCar;
export const getOff = (i: number): P => ({ x: DOCK.position[0] + .5 - (i % 3) * .7, y: DOCK.position[1] + .05, z: DOCK.position[2] + (Math.floor(i / 3) % 3 - 1) * .7 });
// Places in a cabin. The first twelve stand in four rows of three, the middle one a step further back, so that nobody is closer than three quarters of a metre;
// whoever comes after that squeezes in between: the hut's
// (it looks along +x) and the travelling one, of which every group has its own
const GAPS = [...[.7, -.1, -.9, -1.7, 1.5].flatMap(along => [{ side: -.65, along }, { side: .65, along }]), ...[1.1, .3, -.5, -1.3, 1.5].map(along => ({ side: 0, along })), ...Array.from({ length: 24 }, (_, k) => ({ side: k % 2 ? .325 : -.325, along: 1.55 - .29 * (k >> 1) }))];
const APART_BY = 200, CARS = 30, inside_ = (i: number) => (i < 12 ? { side: [-.65, .65, 0][i % 3], along: 1.1 - .8 * Math.floor(i / 3) - (i % 3 === 2 ? .4 : 0) } : GAPS[(i - 12) % GAPS.length]);
export const boardAt = (i: number): P => { const s = inside_(i); return { x: DOCK.gondola[0] + s.along, y: DOCK.gondola[1] + .05, z: DOCK.gondola[2] - s.side }; }, BOARD_YAW = 90, BOARD_DOOR = BOARD_YAW + 180;
// A gondola standing in a station. Every ride begins and ends in one: a snowstorm comes down on the car, and while it covers every window the same car around the player is another one.
// Whoever is in it keeps their place, height and heading (the ropeway's graph, tools/TripBuild.cs), so nothing has to cover their eyes. The hut has its own (Dock), the other (Station) stands at the start of the chosen mountain
export interface Stop { name: "Dock" | "Station"; yaw: number; seat(i: number): P; put?: P }
export const DOCK_STOP: Stop = { name: "Dock", yaw: BOARD_DOOR, seat: i => boardAt(i) };
export const stationAt = (at: P): Stop => ({ name: "Station", yaw: 0, put: at, seat: i => { const s = inside_(i); return { x: at.x - s.side, y: at.y + .05, z: at.z - s.along }; } }); // its doors look down the course (+z)
export interface Cab { no: number; place: number; line: string; hold?(): string /* what the board says while others still load; nothing once all are there */ } // which cabin, where in it, and what its board says first
export const cabOf = (group: string, place: number, line: string): Cab => { let h = 7; for (const c of group) h = (h * 31 + c.charCodeAt(0)) >>> 0; return { no: 1 + h % CARS, place, line }; };
export const cabinAt = (no: number): P => ({ x: no * APART_BY, y: SEAT.y - .05, z: 1250 });
const seatIn = (c: Cab): P => { const s = inside_(c.place), at = cabinAt(c.no); return { x: at.x + s.side, y: SEAT.y, z: at.z + s.along }; };
// where the board of the so-and-so-manieth rider waits: right where they step down from the platform, five side by side. It rolls to the line from there by itself, each row as far behind the first as it stood
export const gateAt = (station: readonly number[], first: readonly number[], place: number) => { const k = place % 5, row = Math.floor(place / 5), z = station[2] + 4.9 + row * 1.9, down = Math.min(1, (z - station[2]) / Math.max(1, first[2] - station[2])); return { x: station[0] + (k % 2 ? 1 : -1) * Math.ceil(k / 2) * 1.3 + 0, y: station[1] + (first[1] - station[1]) * down, z, row: 0 - row * 1.9 }; };
export const GOLDEN = 0, SPRING = 2; // the light: round the cabin, and round the hut
const INTO = 1050, CLEAR = 1500, OPEN = 700; // until the storm covers the car, until it has blown by, doors
const SOON = 1200, STAY = 2600, TOGETHER = 4500, LOOK = 200, TIP = 5500, AGAIN = 4000;
const PEAK = 90_000, HUT_PART = .4; // how long the car stays shut for the mountain once the hut stands, and the hut's part of both downloads (106 of 270 MB)
const STILL = 60_000, UNPACKS = 120_000, STEPS = 30_000; // how long a wait may stand still before it is no wait any more (waits): a download without a byte, one that is here and being unpacked, anything else
const NAMES = { hut: "SKI HUT", village: "VILLAGE RUN", ember: "EMBER BOWL", thaw: "FIRST THAW", city: "WHITEOUT CITY", rails: "RUNAWAY EXPRESS", wave: "FROZEN WAVE", abyss: "BLACK ABYSS", fair: "MIDNIGHT FAIR", dragon: "DRAGON'S REST", moon: "MOON DROP" } as const;
// one mountain in memory at a time, and the hut stands at the top of the big free one
const ALL = Object.keys(NAMES) as (keyof typeof NAMES)[], NEAR = (w: string) => w === "hut" || w === "thaw";
const APART = Object.fromEntries(ALL.map(w => [w, ALL.filter(o => o !== w && !(NEAR(w) && NEAR(o)))])) as Record<keyof typeof NAMES, (keyof typeof NAMES)[]>;
export type Car = "Dock" | "Cabin" | "Station";
export interface TravelWiring {
    maps: Maps;
    say(name: string, text: string): void;
    tell(message: string, value: number): unknown; // to the board's own graph
    teleport(at: P, yaw: number): Promise<unknown>;
    carry(move: () => Promise<void>): Promise<unknown>; // eyes shut, moved, eyes open
    swap?(from: Car, to: Car): Promise<boolean>; // from one car into the same place in another, within a frame. False: it did not work, and they are where they were
    station?(at: P): unknown; // puts the gondola of the mountains there
    distant(on: boolean): unknown; // the parts of the mountain below the hut that nobody can see from there
    cabin?(at: P): unknown; // moves this player's own cabin
    wait(ms: number): Promise<void>;
    warn?(text: string): void;
    tips: readonly string[]; // filled anew when the player changes to other controls
}
export type Where = keyof typeof NAMES;

export function makeTravel(w: TravelWiring, aboard = true) {
    const clock: Clock = { wait: w.wait, warn: text => (w.warn ?? console.warn)(`Gondola: ${text}`) }, way = ways();
    // what is waited for just now, and the download it is about; spot: where this player has to be meanwhile, where that is not where the app's Respawn leads; thrown: it took them off their way before there was such a place
    let waitsFor = "", going: { place: Place; where: Where } | null = null, friends = false, spot: { at: P; yaw: number } | null = null, thrown = false;
    const ask = <T, O = undefined>(what: string, job: () => T | Promise<T>, or?: O, ms?: number) => { waitsFor = what; return way.on(sure(clock, what, job, or as O, ms)); };
    const pause = (ms: number) => way.on(w.wait(ms));
    const put = async (at: P, yaw: number, keeps = true) => { spot = keeps ? { at, yaw } : null; thrown = false; await ask("putting the player there", () => w.teleport(at, yaw)); };
    const behind = (what: string, move: () => Promise<void>) => { waitsFor = what; return way.on(covered(clock, what, w.carry, move)); };
    const clear = (where: Where) => { for (const other of APART[where]) w.maps[other].drop(); };
    let moved = false; const back = () => { if (moved) { moved = false; void w.cabin?.(cabinAt(0)); } }; // where the app's Respawn leads
    let up = true; // at the hut, where they stay off
    // Nobody gets out in front of the hut before the mountain it stands on is there, or the view would be empty. Whoever is off already is left alone
    const early = () => !w.maps.thaw.ready() && (inside || !up);
    // one after the other, so that a slow line gives each its whole width; a mountain that fails or takes too long follows later, as nobody is locked in for it
    const both = (): Place => { const { hut, thaw } = w.maps; let let_ = false; return {
        ready: () => hut.ready() && (let_ || thaw.ready()), drop() { /* each on its own */ }, progress: () => HUT_PART * hut.progress() + (1 - HUT_PART) * thaw.progress(),
        async load() { if (!await hut.load()) return false; if (!thaw.ready()) await Promise.race([thaw.load().catch(() => false), w.wait(PEAK)]); return let_ = true; } }; };
    let trips = 0, inside = aboard, tip = Math.floor(Math.random() * w.tips.length);
    // the board, until the place stands or has failed
    async function ride(place: Place, where: Where, name: string, cab?: Cab) {
        let over = false, shown = -1, stayed = 0, ok = false;
        void w.tell("Cabin:goal", where === "hut" ? 0 : 1);
        going = { place, where }; friends = false; waitsFor = name;
        const load = place.load().then(done => { ok = done; }, e => { clock.warn(`${name} did not load: ${e}`); }).then(() => { over = true; });
        const show = (to: number) => { if (to === shown) return; shown = to; w.say("Trip", `${name}   ${to}%`); void w.tell("Cabin:go", to / 100); void w.tell("Cabin:pace", .35 + .65 * to / 100); }; // the nearer the place, the faster the car
        for (;;) {
            if (cab && !stayed) w.say("Tip", cab.line); else if (stayed % TIP < LOOK) w.say("Tip", w.tips[tip++ % w.tips.length]);
            if (over && (!ok || stayed >= (cab ? TOGETHER : STAY))) break;
            show(Math.max(shown, over ? 100 : Math.min(98, Math.floor(place.progress() * 100)))); // the last bit is unpacking
            await pause(LOOK); stayed += LOOK;
        }
        await way.on(load); if (ok) show(100);
        for (let said = ""; ok && cab?.hold; stayed += LOOK) { // nobody gets out before the last one has arrived
            const still = cab.hold(); if (!still) break; if (still !== said) w.say("Trip", said = still); if (stayed % TIP < LOOK) w.say("Tip", w.tips[tip++ % w.tips.length]); friends = true; await pause(LOOK);
        }
        friends = false; going = null; if (ok) await pause(700);
        return ok;
    }
    // into the storm, and while it covers every window from one car into the next; ready: what has to be in place by then
    async function change(from: Car, to: Car, ready: () => Promise<unknown>, at: P, yaw: number) {
        void w.tell("Mist:to", 1); await pause(INTO); await ready();
        const there = await ask(`the change from ${from} to ${to}`, () => w.swap?.(from, to) ?? false, false); if (there && !thrown) spot = { at, yaw }; else { void w.tell("Mist:set", 1); await put(at, yaw); } // still behind the storm: only the place in the car changes
        void w.tell("Mist:to", 0);
    }
    // true once it stands. The player may then still be where they were, or in the cabin: the caller takes them on.
    async function to(where: Where, leave?: () => Promise<void>, name: string = NAMES[where], cab?: Cab): Promise<boolean> {
        if (where !== "hut") { up = false; void w.distant(true); }
        const hold = where === "hut" && early(), place = hold ? both() : w.maps[where]; if (place.ready() && !cab) return true;
        trips++;
        try {
            if (!inside) {
                if (!cab && !hold /* first the other mountain has to go */ && !APART[where].includes("hut") && await way.on(Promise.race([place.load().catch(() => false), w.wait(SOON).then(() => false)]))) return true;
                w.say("Trip", name); void w.tell("Cabin:goal", where === "hut" ? 0 : 1);
                if (cab) await change("Dock", "Cabin", async () => { await ask("leaving the hut", () => leave?.()); moved = true; await ask("the cabin of this group", () => w.cabin?.(cabinAt(cab.no))); await ask("the light", () => w.tell("World:slope", GOLDEN)); }, seatIn(cab), TO_DOOR); // they stand in the hut's car already
                else { await behind("the way into the cabin", async () => { await ask("getting off", () => leave?.()); void w.tell("Mist:set", 1); await put(SEAT, TO_DOOR, false); await ask("the light", () => w.tell("World:slope", GOLDEN)); }); void w.tell("Mist:to", 0); }
                inside = true; clear(where);
            }
            while (!await ride(place, where, name, cab)) {
                w.say("Trip", "HELD UP BY THE STORM"); w.say("Tip", where === "hut" ? "Trying again in a moment" : "No way through. Back to the hut"); await pause(AGAIN);
                if (where !== "hut") return false; // the hut is the way out of here, so that one is tried until it comes
            }
            return true;
        } finally { trips--; going = null; if (!trips) spot = null; }
    }
    async function alight(stop: Stop, turn = 0, light = SPRING, before?: () => Promise<void>) {
        trips++;
        try {
            const stand = async () => { await ask("getting off", () => before?.()); if (stop.put) await ask("the gondola at the start", () => w.station?.(stop.put!)); void w.tell(`${stop.name}:shut`, 1); await ask("the light", () => w.tell("World:slope", light)); };
            if (inside) { w.say("Trip", "ARRIVING"); w.say("Tip", ""); void w.tell("Cabin:pace", .2); await change("Cabin", stop.name, stand, stop.seat(turn), stop.yaw); }
            else { await behind(`the way into the ${stop.name}`, async () => { await stand(); void w.tell("Mist:set", 1); await put(stop.seat(turn), stop.yaw); }); void w.tell("Mist:to", 0); }
            back(); inside = false; void w.tell("Cabin:pace", 0); await pause(CLEAR); void w.tell(`${stop.name}:open`, 1); await pause(OPEN);
        } finally { trips--; if (!trips) spot = null; }
    }
    // step: a place on the podium, where a racer goes on to from the gondola, or where somebody got off in front of the hut
    async function home(turn = 0, leave?: () => Promise<void>, step?: P & { yaw: number; here?: boolean }) {
        trips++;
        try {
            let left = false; const once = async () => { if (!left) { left = true; await ask("getting off", () => leave?.()); } };
            const near = !!step && !inside && w.maps.hut.ready() && !early(); await way.on(to("hut", once)); up = true; void w.distant(false); // near: the hut still stands, so only the few metres to that place
            if (near && step) { const move = async () => { await once(); await put(step, step.yaw); await ask("the light", () => w.tell("World:slope", SPRING)); }; await (step.here ? way.on(move()) /* they stand there already: nothing to hide */ : behind("the few steps to the hut", move)); } else await way.on(alight(DOCK_STOP, turn, SPRING, once)); clear("hut");
            thawed(); // where it was not waited for to the end
            if (step && !near) await behind("the steps out of the gondola", () => put(step, step.yaw));
        } finally { trips--; if (!trips) spot = null; }
    }
    const thawed = () => void w.maps.thaw.load().then(ok => { if (ok && up) void w.distant(false); }, () => {});
    // whatever this player was waiting for: that way ends here, and they stand on the platform in front of the hut. Without a hut to stand at, it is fetched afresh first
    async function rescue(turn = 0) {
        way.stop(); trips = 1; friends = thrown = false; const at = { ...getOff(turn), yaw: BOARD_YAW }, hung = going; going = null;
        try {
            if (hung && hung.where !== "hut" && !w.maps[hung.where].ready()) w.maps[hung.where].drop(); if (!w.maps.hut.ready()) { w.maps.hut.drop(); await way.on(home(turn, undefined, at)); return; }
            up = true; void w.distant(false); await behind("the way out of the gondola", async () => { await put(at, at.yaw); inside = false; back(); await ask("the light", () => w.tell("World:slope", SPRING)); });
            for (const [m, v] of [["Mist:to", 0], ["Cabin:pace", 0], ["Dock:open", 1], ["Station:open", 1]] as const) void w.tell(m, v); clear("hut"); thawed();
        } finally { trips--; spot = null; }
    }
    return {
        to, home, alight, rescue, inside: () => inside, busy: () => trips > 0, out() { inside = false; spot = null; back(); },
        // the app's Respawn led into the cabin, in the middle of a way that goes on somewhere else
        respawned() { if (!trips) return; if (spot) void sure(clock, "back to the place in the car", () => w.teleport(spot!.at, spot!.yaw), undefined); else if (!inside || moved) thrown = true; },
        // what is being waited for. mark: another one means that it goes on; most: so long may it stay the same. Friends who are still loading have an end of their own (LONGEST in heat.ts)
        waits() { if (!trips) return null; const far = going?.place.progress() ?? 0; return { what: going ? `${waitsFor}, ${Math.round(far * 100)}% here` : waitsFor, mark: `${waitsFor}${Math.floor(far * 500)}`, where: going?.where ?? null, most: friends ? Infinity : !going ? STEPS : far > .97 ? UNPACKS : STILL }; },
    };
}
export type Travel = ReturnType<typeof makeTravel>;
