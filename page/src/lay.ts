// The easy way into the free ride: take a board, skis or a sled in the hand, lay it in the snow, click it. The things themselves are copies out of spawners
// (tools/LayBuild.cs); their graph says what was taken, what fell down indoors and what lies where. Here is what of it is this player's. No app calls in here.
import type { P } from "./run.ts";

export const KEEP = 10_000, FALLS = 2_000; // ms: what was let go of and is not touched goes again, counted from when it lies; indoors only the letting go is heard, so a moment to fall comes on top
export const BACK = 20_000; // the app itself takes it away then, should this page say nothing (Back in tools/LayBuild.cs)
export const FLOOR = 2; // so many of them lie about indoors, where they were let go of
export const PADS = 3; // so many of a player's things lie in the snow at once, each with its own place to click
export const EDGE = 29; // the yard ends here and the mountain begins: the run starts when somebody rides over it
export const AREA = { x: 9.5, wide: 14, from: 12.6, to: 150 } as const; // the snow a ride may begin on, in the hut's metres; past the edge it is wider
const RISE = .94; // a board's middle above the snow (RideGraph.Hip and a little)
// what stands in the yard, x from and to, z from and to: snow walls, the bell's frame, the snowman, the notice board. Measured in Play mode with the hut loaded
const STANDS: readonly (readonly [number, number, number, number])[] = [[-9.2, -8.3, 13.8, 16.2], [-3.2, -.8, 13.8, 16.2], [8.8, 14, 11.8, 14.7], [-8.7, -7.8, 17.3, 18.2], [-6.7, -4.8, 17.2, 17.8]], CLEAR = .9;
const SNOW: readonly (readonly [number, number])[] = [[12, -.09], [23, -.64], [28, -.7], [32, -1.3], [36, -2.5], [40, -3.9], [46, -6.3], [52, -9], [60, -12.8], [70, -17.7], [150, -56]]; // how high it lies, level from side to side
function snow(z: number) { const i = Math.max(1, SNOW.findIndex(([at]) => at >= z)), [a, b] = [SNOW[i - 1], SNOW[i]]; return a[1] + (b[1] - a[1]) * (z - a[0]) / (b[0] - a[0]); }

export type Kind = 0 | 1 | 2; // a board, skis, a sled
export interface Thing { id: number; kind: Kind; design: number }
export interface Laid extends Thing { at: P; since: number }
export type Said = (Thing & { what: "took" }) | (Thing & { what: "fell" }) | (Thing & { what: "lay"; at: P });

const whole = (v: number, lo: number, hi: number) => Number.isInteger(v) && v >= lo && v <= hi;
// took:<id>:<kind>:<design>, fell:..., lay:<id>:<kind>:<design>:<x>:<y>:<z> in millimetres
export function readLay(text: string, designs: number): Said | null {
    const [what, ...rest] = text.replace(/"/g, "").split(":"), [id, kind, design, x, y, z] = rest.map(Number);
    if (!whole(id, 1, 1e6) || !whole(kind, 0, 2) || !whole(design, 0, designs - 1)) return null; const thing = { id, kind: kind as Kind, design };
    if (what === "took" || what === "fell") return { what, ...thing };
    return what === "lay" && [x, y, z].every(Number.isFinite) ? { what, ...thing, at: { x: x / 1000, y: y / 1000, z: z / 1000 } } : null;
}

// where the ride starts from what lies at a place: there, or just in front of what stands in the way
export function startOf(at: P): { at: P; moved: boolean } {
    const wide = at.z > EDGE ? AREA.wide : AREA.x, x = Math.max(-wide, Math.min(wide, at.x)); let z = Math.max(AREA.from, Math.min(AREA.to, at.z));
    for (const [a, b, near, far] of STANDS) if (x > a - CLEAR && x < b + CLEAR && z > near - CLEAR && z < far + CLEAR) z = far + CLEAR;
    const line = snow(z), moved = Math.hypot(x - at.x, z - at.z) > .3 || Math.abs(at.y - line) > (z > EDGE ? 2 : .25);
    return { at: { x, y: (moved ? line : at.y) + RISE, z }, moved };
}

// what is thrown into the snow lies there for ten seconds, to be ridden or taken up again. "Lay:gone": away at once, for it turns into what is ridden or there are too many; "Lay:sink": softly, for everybody
export function makeLay(w: { now(): number; tell(message: string, value: number): void; sign(pad: number, at: P | null, kind: Kind): void }) {
    const hands = new Map<number, Thing>(), pads: (Laid | null)[] = Array(PADS).fill(null); let floor: { id: number; since: number }[] = [], out = false; // out: this player is off riding, nothing there can be clicked
    const gone = (id: number) => w.tell("Lay:gone", id);
    const lift = (id: number) => { const i = pads.findIndex(p => p?.id === id); if (i >= 0) { pads[i] = null; w.sign(i, null, 0); } return i; };
    return {
        hear(s: Said) {
            const { id, kind, design } = s, was = lift(id); floor = floor.filter(f => f.id !== id);
            if (s.what === "took") { if (out) gone(id); else hands.set(id, { id, kind, design }); return; }
            hands.delete(id); if (s.what === "fell") { floor.push({ id, since: w.now() + FALLS }); if (floor.length > FLOOR) gone(floor.shift()!.id); return; }
            let i = was >= 0 ? was : pads.indexOf(null);
            if (i < 0) { const old = pads.reduce((a, b) => (b!.since < a!.since ? b : a))!; gone(old.id); i = lift(old.id); }
            pads[i] = { id, kind, design, at: s.at, since: w.now() }; if (!out) w.sign(i, s.at, kind);
        },
        lying: (pad: number): Laid | null => pads[pad] ?? null,
        held: (): Thing | null => [...hands.values()].at(-1) ?? null,
        // this one turns into what is ridden
        ridden(id: number) { gone(id); lift(id); },
        // off somewhere, and back: what is in the hand goes, what lies in the snow stays
        away(on: boolean) { if (on === out) return; out = on; if (on) { for (const id of hands.keys()) gone(id); hands.clear(); } pads.forEach((p, i) => p && w.sign(i, on ? null : p.at, p.kind)); },
        tick() {
            const old = (p: { since: number } | null) => p !== null && w.now() - p.since > KEEP, sink = (id: number) => w.tell("Lay:sink", id);
            for (const p of pads) if (p && old(p)) { sink(p.id); lift(p.id); }
            if (floor.some(old)) { for (const f of floor) if (old(f)) sink(f.id); floor = floor.filter(f => !old(f)); }
        },
    };
}
