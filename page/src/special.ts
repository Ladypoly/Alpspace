// The special boards and skis: shapes and materials of their own, one small file for each (tools/SpecialBuild.cs, bundles.json). A file comes the first time somebody in sight rides
// or picks one; until then, and if it never comes, everyone sees the stand-in the scene has for it (Glacier, tools/SpecialScene.cs) and the ride goes on.
// Where each of them hides on its mountain is here, too. No app calls in here.
import type { Place } from "./maps.ts";
import type { P } from "./run.ts";
import { DESIGNS, designOf, FIRST_SHEETS, LATER_ON, type Progress, secretOut } from "./tricks.ts";

export const PER_PAGE = 12; // places on the wall in the hut
export const PAGES = Math.ceil(DESIGNS.length / PER_PAGE);
export const pageOf = (design: number) => Math.floor(design / PER_PAGE);
export const PICTURE = 100; // "Rack:show" from here on is only the picture of a look: its shape is not here
export const FIND_REACH = 5; // metres from the middle of the board

export interface Hide { design: number; slope: string; at: P; yaw: number }
/** In straight metres of its mountain's course. Looked up in the finished mountains (output/designs/work/places.cs): free air, over ground one can ride. */
export const HIDES: readonly Hide[] = [
    { design: 12, slope: "moon", at: { x: 26, y: -1085, z: 2620 }, yaw: 0 },
    { design: 13, slope: "city", at: { x: 17, y: -404.4, z: 912 }, yaw: 0 },
    { design: 14, slope: "abyss", at: { x: 55.5, y: -1253.5, z: 3850 }, yaw: 0 },
    { design: 15, slope: "village", at: { x: -14, y: -1395, z: 4501 }, yaw: 0 },
];
/** What this rider can find on that mountain now. */
export const hiddenOn = (p: Progress, slope: string): Hide | null => HIDES.find(h => h.slope === slope && secretOut(p, h.design)) ?? null;
/** Did the way from one report to the next lead past it? Riders are metres further on each time. */
export function passed(from: P, to: P, at: P, reach = FIND_REACH): boolean {
    const d = { x: to.x - from.x, y: to.y - from.y, z: to.z - from.z }, long = d.x * d.x + d.y * d.y + d.z * d.z;
    const t = long ? Math.max(0, Math.min(1, ((at.x - from.x) * d.x + (at.y - from.y) * d.y + (at.z - from.z) * d.z) / long)) : 0;
    return Math.hypot(from.x + d.x * t - at.x, from.y + d.y * t - at.y, from.z + d.z * t - at.z) < reach;
}

const HANDOVER = 250; // ms: once its file is here, its own graph gives shape and material to the scene
export const isSpecial = (gear: number) => gear >= LATER_ON;
/** places: the loader of each one, by its key; a key without a file has none */
export function makeSpecials(w: { places: Partial<Record<string, Place>>; tell(message: string, value: number): unknown; wait(ms: number): Promise<void>; warn(text: string): void }) {
    const asked = new Map<number, Promise<boolean>>(), here = new Set<number>();
    async function fetch(design: number) {
        const key = DESIGNS[design]?.special?.key, place = key ? w.places[key] : undefined; if (!place) { w.warn(`Alpspace: the special ${key ?? design} has no file, its stand-in stays`); return false; }
        if (!await place.load()) return false; // the loader has said why, three times
        await w.wait(HANDOVER); here.add(design); void w.tell("Look:new", design - FIRST_SHEETS); return true; // whoever wears it changes over: boards in use, the gondola's racks, what lies in the snow
    }
    return {
        ready: (design: number) => design < FIRST_SHEETS || here.has(design),
        /** Asks for it once, however often it is wanted. */
        want(design: number): Promise<boolean> { if (design < FIRST_SHEETS) return Promise.resolve(true); let it = asked.get(design); if (!it) asked.set(design, it = fetch(design).catch(e => { w.warn(`Alpspace: ${String(e)}`); return false; })); return it; },
        wantGear(gear: number) { if (isSpecial(gear)) void this.want(designOf(gear)); },
    };
}
export type Specials = ReturnType<typeof makeSpecials>;
