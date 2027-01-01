// The start line: everybody who rides in a group glides from where they got on to a place on it, side by side, and leaves at the same moment.
// How wide it may be was measured on each mountain's snow and on what stands beside the first 30 m after it: flat to 15 m and more on both sides everywhere,
// less where posts, an arch or the basalt by Signal Hill stand close to the run.
import type { P } from "./run.ts";

export const LINE = 27, GAP = 2, TIGHT = 1.3, BEHIND = 2.4; // z of the line, one metre before the clock's; m between two riders, never less than TIGHT; a second row stands so far behind the first
/** m: how far out a rider may stand, left and right of the middle */
export const WIDE: Record<string, readonly [number, number]> = { village: [-9, 9], ember: [-9, 9], city: [-12, 12], rails: [-4.7, 11.7], wave: [-12, 12], abyss: [-11, 12], fair: [-12, 12], dragon: [-12, 12], moon: [-8, 8] };
const wideOf = (slope: string) => WIDE[slope] ?? [-8, 8] as const;
/** how many fit beside each other */
export const room = (slope: string, gap = TIGHT) => { const [lo, hi] = wideOf(slope); return Math.floor((hi - lo) / gap + 1e-6) + 1; };

export interface Spot { x: number; back: number } // back: m behind the line
/** place i of n. One row as long as it fits, closer together the more there are, then a second; whoever comes on top stands at its end */
export function spot(slope: string, i: number, n: number): Spot {
    const [lo, hi] = wideOf(slope), cap = room(slope), all = Math.max(n, i + 1), row = Math.floor(i / cap), k = i % cap, many = Math.min(cap, all - row * cap);
    const gap = many > 1 ? Math.min(GAP, (hi - lo) / (many - 1)) : GAP, half = (many - 1) * gap / 2, mid = Math.max(lo + half, Math.min(hi - half, 0));
    return { x: Math.round((mid - half + k * gap) * 100) / 100, back: row * BEHIND };
}
/** who stands where: nobody crosses another's way. Those furthest behind go outermost, and into the second row where one is needed */
export function order(slope: string, all: readonly { id: string; x: number; z: number }[]): string[] {
    const cap = room(slope), by = (a: { id: string }, b: { id: string }) => (a.id < b.id ? -1 : 1), front = [...all].sort((a, b) => b.z - a.z || Math.abs(a.x) - Math.abs(b.x) || by(a, b)), last = Math.min(0, ...all.map(r => -r.z)), out: string[] = [];
    for (let from = 0; from < front.length; from += cap) {
        const row = front.slice(from, from + cap); let turn = 0; const side = new Map(row.map(r => [r.id, Math.abs(r.x) > .3 ? Math.sign(r.x) : turn++ ? (turn % 2 ? 1 : -1) : 0]));
        out.push(...row.map(r => ({ id: r.id, at: r.x + side.get(r.id)! * (-last - r.z) * .1 })).sort((a, b) => a.at - b.at || by(a, b)).map(r => r.id));
    }
    return out;
}
/** s a rider of the second row gets back at the finish: the way they had to ride more, at the speed they come in with */
export const credit = (back: number, speed: number) => back / Math.max(8, speed);
/** m the way to the first gate is longer from there than straight ahead */
export function detour(from: P, gate: P, half: number) { const out = Math.max(0, Math.abs(from.x - gate.x) - half), far = gate.z - from.z; return Math.hypot(out, far) - far; }
