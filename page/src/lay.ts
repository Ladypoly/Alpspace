// The easy way into the free ride: take a board, skis or a sled in the hand, lay it in the snow, click it. The things themselves are copies out of spawners
// (tools/LayBuild.cs); their graph says what was taken, what fell down indoors and what lies where. Here is what of it is this player's. No app calls in here.
import type { P } from "./run.ts";

export const KEEP = 118_000; // the app takes away what nobody holds after 120 seconds: the place to click goes just before
export const AREA = { x: 9, from: 17, to: 19 } as const; // where a free ride starts, in the hut's metres
const RISE = .94; // a board's middle above the snow (RideGraph.Hip and a little)
const PAST = 18.8, LANES: readonly (readonly [number, number])[] = [[-9.4, -1.9]]; // snowman, gong and notice board: whoever would run into one starts in front of it
const snow = (z: number) => -.34 - .05 * (z - AREA.from); // measured on the model, level from side to side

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

// where the ride starts from what lies at a place: there, or at the nearest place that has the way down free
export function startOf(at: P): { at: P; moved: boolean } {
    const x = Math.max(-AREA.x, Math.min(AREA.x, at.x)); let z = Math.max(AREA.from, Math.min(AREA.to, at.z));
    if (z < PAST && LANES.some(([a, b]) => x > a && x < b)) z = AREA.to;
    const line = snow(z), moved = Math.hypot(x - at.x, z - at.z) > .3 || Math.abs(at.y - line) > .25;
    return { at: { x, y: (moved ? line : at.y) + RISE, z }, moved };
}

// one lies there at a time: the next one laid down takes the place of the last
export function makeLay(w: { now(): number; tell(message: string, value: number): void; sign(at: P | null, kind: Kind): void }) {
    const hands = new Map<number, Thing>(); let lying: Laid | null = null;
    const gone = (id: number) => w.tell("Lay:gone", id);
    const lift = () => { if (lying) { lying = null; w.sign(null, 0); } };
    return {
        hear(s: Said) {
            const { id, kind, design } = s;
            if (s.what === "took") { if (lying?.id === id) lift(); hands.set(id, { id, kind, design }); return; }
            hands.delete(id);
            if (s.what === "fell") { if (lying?.id === id) lift(); return; }
            if (lying && lying.id !== id) gone(lying.id);
            lying = { id, kind, design, at: s.at, since: w.now() }; w.sign(s.at, kind);
        },
        lying: () => lying,
        held: (): Thing | null => [...hands.values()].at(-1) ?? null,
        // off to the ride, or somewhere else: nothing of this player's stays behind
        clear() { if (lying) gone(lying.id); lift(); for (const id of hands.keys()) gone(id); hands.clear(); },
        tick() { if (lying && w.now() - lying.since > KEEP) { gone(lying.id); lift(); } },
    };
}
