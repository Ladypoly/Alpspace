// Where a rider is on the course: gates, checkpoints, cowbells and the finish. No app calls in here.
import { LAKE } from "./bare.ts";
export interface P { x: number; y: number; z: number }
export interface Course {
    start: number;
    finish: number;
    gates: { position: P; half: number; yaw: number }[];
    checkpoints: { position: P; yaw: number }[];
    bells: P[];
    line: number[][]; // [x, y, z] down the race line
    lips?: P[]; // edges worth jumping off
    ice?: number[][][]; // each patch as [z, x, half width] points down the hill
    lava?: number[][][]; // the same for lava
    cracks?: number[][][]; // the same for bottomless gaps, with the height of their edge
    open?: { wide: number; low: number }; // a mountain to ride all over: how far from the line, to the side and below, is still on it
    bare?: (at: P) => number; // ground without snow: bare.ts
    lake?: number; // how high its water stands
    sides?: [number, number][]; // from where to where across the hill the course goes, for each point of the line
}
export type Pass = { kind: "gate"; index: number; hit: boolean; carried: boolean } | { kind: "bell"; index: number } | { kind: "finish" };
export const GATE_BONUS = 2; // seconds every gate takes off a race. Saved and shared times count each gate not hit as this much more instead, the same order, so medals and old records stay true: raced() is what people see
export const raced = (seconds: number, gates: number) => seconds - GATE_BONUS * gates;
// A race stays on its course: this many metres beside it are still fine, and so long in seconds may somebody be further out before they are taken back to where they left it.
const AGAIN = 15, RUN_UP = 40; // metres: how much further up each time in a row, and what a rescue leaves before a gap
export const ROOM = 8, ASTRAY = 3, FAR = 45;
// the course from side to side: the floor of the main line and seven strides round every way, whichever reaches further, carried on for twenty metres so a turn of the wall is no trap
export function sidesOf(line: number[][], half?: number[], ways?: Record<string, number[][]>, bells?: number[][], floor?: number[][]): [number, number][] | undefined {
    if (!half || half.length !== line.length) return undefined;
    const all = line.map(([x, , z], i): [number, number] => {
        let lo = x - half[i], hi = x + half[i];
        for (const w of Object.values(ways ?? {})) {
            const k = Math.max(1, Math.min(w.length - 1, w.findIndex(p => p[2] >= z) < 0 ? w.length - 1 : w.findIndex(p => p[2] >= z))), a = w[k - 1], b = w[k];
            const at = a[0] + (b[0] - a[0]) * Math.max(0, Math.min(1, (z - a[2]) / (b[2] - a[2] || 1))); lo = Math.min(lo, at - 14); hi = Math.max(hi, at + 14);
        }
        for (const b of bells ?? []) if (Math.abs(b[2] - z) < 40) { lo = Math.min(lo, b[0] - 4); hi = Math.max(hi, b[0] + 4); } // a cowbell hangs a little off the way: worth a look in a race too
        const f = floor?.[i]; return f ? [Math.min(lo, f[0]), Math.max(hi, f[1])] : [lo, hi]; // and as far as the floor of the run itself reaches (tools/course_floor.py)
    });
    return all.map((_, i) => { const near = all.slice(Math.max(0, i - 4), i + 5); return [Math.min(...near.map(q => q[0])), Math.max(...near.map(q => q[1]))]; });
}
export const BELL_REACH = 4;

const near = (a: P, b: P, q: P) => {
    const d = { x: b.x - a.x, y: b.y - a.y, z: b.z - a.z };
    const l = d.x * d.x + d.y * d.y + d.z * d.z;
    const t = l ? Math.max(0, Math.min(1, ((q.x - a.x) * d.x + (q.y - a.y) * d.y + (q.z - a.z) * d.z) / l)) : 0;
    return Math.hypot(a.x + d.x * t - q.x, a.y + d.y * t - q.y, a.z + d.z * t - q.z);
};

// Wedged under a wave or between rocks a rider still slides to and fro, so speed alone does not tell. Whoever is within
// eight metres of one spot for this long is going nowhere.
export class Spot {
    private at: P = { x: 0, y: 0, z: 0 };
    private since = 0;
    leave(now: number) { this.since = now + 2; this.at = { x: 1e9, y: 0, z: 0 }; } // a start or a rescue takes two seconds to get going
    held(at: P, now: number, still: boolean, patience: number): boolean {
        if (!still && Math.hypot(at.x - this.at.x, at.z - this.at.z) < 8) return now - this.since > patience;
        this.at = at; this.since = Math.max(this.since, now); return false;
    }
}

export const SLOTS = 50; // boards in the scene (RideBuild.Slots): one for everybody a room can hold. Number 0 waits in the middle of the first row, the others to its sides and behind (RideBuild.Stand)

// One rider ran into another. Whoever saw it first says so, and the other one's own machine moves them: which board, how hard, which way (m/s).
export interface Shove { tag: "alp:shove"; to: number; by: number; x: number; z: number }
export function readShove(m: Record<string, unknown>): Shove | null {
    const slot = (v: unknown) => typeof v === "number" && Number.isInteger(v) && v >= 0 && v < SLOTS, push = (v: unknown) => typeof v === "number" && Math.abs(v) <= 15; // false for NaN too
    return slot(m.to) && slot(m.by) && m.to !== m.by && push(m.x) && push(m.z) ? { tag: "alp:shove", to: m.to as number, by: m.by as number, x: m.x as number, z: m.z as number } : null;
}

// Going round in circles, or up a wall: twelve metres further down the hill are the least to make in this long. A big jump
// off a side wall and back is no such thing, so time in full flight does not count.
export class Headway {
    private z = 0;
    private since = 0;
    private last = 0;
    leave(z: number, now: number) { this.z = z; this.since = this.last = now; }
    lost(z: number, now: number, flying: boolean, patience: number): boolean {
        const passed = Math.max(0, now - this.last); this.last = Math.max(this.last, now);
        if (z > this.z + 12) { this.z = z; this.since = now; } else if (flying) this.since += passed;
        return now - this.since > patience;
    }
}

// Who leaves the course and how long ago. A short way out and in again is forgiven, but slowly, so that nobody hops along beside it.
export class Astray {
    private spent = 0;
    private last = 0;
    private inside = 0; // how long they have been back on it
    from: number | null = null; // how far down they left it
    leave(now: number) { this.spent = 0; this.inside = 0; this.from = null; this.last = now; }
    // 0 on the course, 1 beside it, 2 for too long
    out(at: P, metres: number, now: number, flying = false): 0 | 1 | 2 {
        const away = flying && metres <= FAR; // a jump goes straight on where the course bends: only the snow beside it counts, or a fall far beside the mountain
        const passed = away ? 0 : Math.min(.5, Math.max(0, now - this.last)); this.last = Math.max(this.last, now);
        if (away) return this.from === null || metres <= ROOM ? 0 : 1; // over the course again: a jump there is no second way out
        if (metres <= ROOM) { this.inside += passed; this.spent = Math.max(0, this.spent - passed * .5); if (!this.spent) this.from = null; return 0; }
        if (this.from === null || this.inside > 1.5) this.from = at.z; // back to where they left it last, not to a corner long behind them
        this.inside = 0; this.spent += passed; return this.spent > ASTRAY ? 2 : 1;
    }
}

export class Run {
    gate = 0;
    hits = 0;
    done = false;
    last: P | null = null;
    private bells: Set<number>;
    readonly course: Course;
    constructor(course: Course, found: readonly number[] = []) { this.course = course; this.bells = new Set(found); }

    // Positions come ten times a second, metres apart, so everything is judged along the line between two of them.
    move(at: P, carried = false): Pass[] {
        const from = this.last, out: Pass[] = [];
        this.last = at;
        if (!from || this.done) return out;
        while (this.gate < this.course.gates.length) {
            const { position: g, half, yaw } = this.course.gates[this.gate];
            const s = Math.sin(yaw * Math.PI / 180), c = Math.cos(yaw * Math.PI / 180);
            const ahead = (p: P) => (p.x - g.x) * s + (p.z - g.z) * c;
            const a = ahead(from), b = ahead(at);
            if (b < 0) break;
            const t = a < 0 ? a / (a - b) : 0;
            const x = from.x + (at.x - from.x) * t - g.x, z = from.z + (at.z - from.z) * t - g.z;
            const hit = !carried && Math.abs(x * c - z * s) <= half + .6;
            if (hit) this.hits++;
            out.push({ kind: "gate", index: this.gate++, hit, carried });
        }
        if (!carried) for (const [index, b] of this.course.bells.entries())
            if (!this.bells.has(index) && near(from, at, b) < BELL_REACH) { this.bells.add(index); out.push({ kind: "bell", index }); }
        if (at.z >= this.course.finish) { this.done = true; out.push({ kind: "finish" }); }
        return out;
    }
    // on bare ice? Judged by where the rider is, as the snow has no other way to say it
    onIce(at: P): boolean { return this.within(this.course.ice, at); }
    onLava(at: P): boolean { return this.within(this.course.lava, at); }
    // what is under the board where the snow has gone (the words in bare.ts); the lake carries whoever comes with speed
    under(at: P): number {
        const { bare, lake } = this.course;
        return lake !== undefined && at.y < lake + .9 && at.z > this.course.finish - 40 ? LAKE : bare?.(at) ?? 0;
    }
    // seven metres below the edge nobody climbs out again
    private fell(at: P): boolean { return this.within(this.course.cracks, at, 7); }
    // over a crevasse and about to miss its far edge: the wind out of it lends a hand. 1: up and on down the hill, 2: a long one, up and across.
    // The far rim is ragged and stands up to two metres above the line between the edges. Nobody is lifted off the near edge they stand on
    short(at: P, lifted = false): 0 | 1 | 2 {
        for (const c of this.course.cracks ?? []) {
            const long = c.at(-1)![0] - c[0][0] >= 60; const lip = at.z < c[0][0] + 4;
            if (this.within([c], at, lip ? 1.5 : long && !lifted ? .5 : -3)) return long ? 2 : 1;
        }
        return 0;
    }
    private within(patches: number[][][] | undefined, at: P, below?: number): boolean {
        return (patches ?? []).some(patch => patch.some(([z, x, half, edge], i) => {
            const b = patch[i + 1]; if (!b || at.z < z || at.z >= b[0]) return false;
            const t = (at.z - z) / (b[0] - z); return Math.abs(at.x - x - (b[1] - x) * t) < half && (below === undefined || at.y < edge + (b[3] - edge) * t - below);
        }));
    }
    // through the ground or out over the ridge: nothing down there leads back
    lost(at: P): boolean {
        const { line } = this.course;
        const [x, y] = line.reduce((best, p) => (Math.abs(p[2] - at.z) < Math.abs(best[2] - at.z) ? p : best), line[0]);
        const { wide, low } = this.course.open ?? { wide: 320, low: 70 };
        return this.fell(at) || at.y < y - low || Math.abs(at.x - x) > wide || at.z < -120;
    }
    // how many metres outside the course this is, 0 on it
    beside(at: P): number {
        const { line, sides } = this.course; if (!sides || at.z <= line[0][2] || at.z >= this.course.finish) return 0;
        const i = Math.min(line.length - 2, Math.floor((at.z - line[0][2]) / (line[1][2] - line[0][2]))), t = (at.z - line[i][2]) / (line[i + 1][2] - line[i][2]), mix = (k: 0 | 1) => sides[i][k] + (sides[i + 1][k] - sides[i][k]) * t;
        return Math.max(0, mix(0) - at.x, at.x - mix(1));
    }
    // past the finish the snow ends soon: sliding on over its edge, or through it
    over(at: P): boolean { return at.z > this.course.line.at(-1)![2] + (this.course.lake === undefined ? -25 : 600) || this.lost(at); } // a lake carries on
    // the middle of the finish area, where a finished rider can stand
    home(): { position: P; yaw: number } {
        const { line, finish } = this.course, [x, y, z] = line.find(p => p[2] >= finish + 20) ?? line.at(-1)!;
        return { position: { x, y, z }, yaw: 0 };
    }
    // the race line beside where the rider was, never further on: a rescue wins no metre. Whoever needs it again right away (again: how often) gets a longer run-up.
    // Before a gap there is room to get going. Only who fell into the same one three times running is let past it: nobody has to stay up there. past: out of a place that leads nowhere, on down the hill.
    rescue(again = 0, z = this.last?.z ?? 0, past = false): { position: P; yaw: number } {
        const { line, cracks } = this.course, upTo = (v: number) => { const i = line.findIndex(p => p[2] > v); return i < 0 ? line.length - 1 : Math.max(0, i - 1); }, gap = (p: number[] | undefined) => !!p && this.within(cracks, { x: p[0], y: p[1], z: p[2] }), good = (i: number) => {
            if (i < 0 || i + 6 >= line.length) return null; const [x, y, at] = line[i], [x2, y2, to] = line[i + 6];
            return !gap(line[i]) && y - y2 > 0 && y - y2 < (to - at) * 1.1 ? { position: { x, y, z: at }, yaw: Math.atan2(x2 - x, to - at) * 180 / Math.PI } : null;
        };
        const here = upTo(z);
        if (past || (again > 1 && gap(line[here]))) for (let i = past ? here + 1 : here; i < line.length; i++) { const to = good(i); if (to) return to; }
        for (let i = upTo(z - AGAIN * Math.min(again, 3)); i >= 0; i--) { const to = good(i); if (to && !line.some(p => p[2] > to.position.z && p[2] < to.position.z + RUN_UP && gap(p))) return to; }
        const [x, y, at] = line[Math.min(here, line.length - 7)], [x2, , to] = line[Math.min(here, line.length - 7) + 6]; return { position: { x, y, z: at }, yaw: Math.atan2(x2 - x, to - at) * 180 / Math.PI };
    }
}
