// The mountains to choose from. Each has its own place, sky, course, medal times and records.
// They stand 3 km apart, so riders on different ones never meet; positions in a course are seen from that mountain's own start.
import { makeBare, type BareFile } from "./bare.ts";
import type { Bend } from "./bend.ts";
import type { Plan } from "./items.ts";
import { sidesOf, type Course, type P } from "./run.ts";

export type SlopeId = "village" | "ember" | "thaw" | "city" | "rails" | "wave" | "abyss" | "fair" | "dragon" | "moon";
export interface Slope {
    id: SlopeId;
    index: number; // what the scene's graphs and the other pages know it by
    name: string;
    at: P; // where it stands, seen from the first one
    course: Course; // in straight metres: down the hill is always +z
    bend: Bend; // how the mountain winds: where those metres are in the scene
    pace: { seconds: number; z: number[] };
    times: readonly [number, number, number]; // bronze, silver, gold
    homes: number[][]; // where each board waits
    station?: number[]; // where the gondola stands that brings the riders
    items?: Plan; // what there is to pick up on the way, and the snowmen
    ghosts: string; // its pace riders' graph
    pull?: number; // how strongly things fall there, in m/s², if not as on earth
    free?: boolean; // no track, no gates, no clock: every gate in the hut leads to a free ride
}
interface CourseFile {
    start: number; finish: number; at?: number[]; line: number[][]; ice?: number[][][]; lava?: number[][][]; cracks?: number[][][]; bells: number[][];
    gates: { position: number[]; half: number; yaw: number }[]; checkpoints: { position: number[]; yaw: number }[]; lips: { position: number[] }[];
    halfWidth?: number[]; floor?: number[][]; ways?: Record<string, number[][]>; open?: { wide: number; low: number }; lake?: number;
}
const point = ([x, y, z]: number[]): P => ({ x, y, z });
export const readCourse = (f: CourseFile, bare?: BareFile): Course => ({
    start: f.start, finish: f.finish, line: f.line, ice: f.ice, lava: f.lava, cracks: f.cracks,
    gates: f.gates.map(g => ({ ...g, position: point(g.position) })), checkpoints: f.checkpoints.map(c => ({ ...c, position: point(c.position) })),
    bells: f.bells.map(point), lips: f.lips.map(l => point(l.position)), open: f.open, bare: bare && makeBare(bare), lake: f.lake, sides: f.open ? undefined : sidesOf(f.line, f.halfWidth, f.ways, f.bells, f.floor),
});
export const placeOf = (f: { at?: number[] }): P => point(f.at ?? [0, 0, 0]);
