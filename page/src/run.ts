// Where a rider is on the course: gates, checkpoints, cowbells and the finish. No app calls in here.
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
    slow?: { x: number; z: number; cell: number; rows: string[] }; // squares of bare ground, "1", from this corner on
    lake?: number; // how high its water stands
}
export type Pass = { kind: "gate"; index: number; hit: boolean; carried: boolean } | { kind: "bell"; index: number } | { kind: "finish" };
export const GATE_PENALTY = 2;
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

// One rider ran into another. Whoever saw it first says so, and the other one's own machine moves them: which board, how hard, which way (m/s).
export interface Shove { tag: "alp:shove"; to: number; by: number; x: number; z: number }
export function readShove(m: Record<string, unknown>): Shove | null {
    const slot = (v: unknown) => typeof v === "number" && Number.isInteger(v) && v >= 0 && v < 8, push = (v: unknown) => typeof v === "number" && Math.abs(v) <= 15; // false for NaN too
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

export class Run {
    gate = 0;
    missed = 0;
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
            if (!hit && !carried) this.missed++; // being carried back costs time enough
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
    // what is under the board where the snow has gone: 1 grass, 2 the lake, which carries whoever comes with speed
    soft(at: P): 0 | 1 | 2 {
        const { slow, lake } = this.course; if (!slow) return 0;
        if (lake !== undefined && at.y < lake + .9 && at.z > this.course.finish - 40) return 2;
        return slow.rows[Math.floor((at.z - slow.z) / slow.cell)]?.[Math.floor((at.x - slow.x) / slow.cell)] === "1" ? 1 : 0;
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
    // past the finish the snow ends soon: sliding on over its edge, or through it
    over(at: P): boolean { return at.z > this.course.line.at(-1)![2] + (this.course.lake === undefined ? -25 : 600) || this.lost(at); } // a lake carries on
    // the middle of the finish area, where a finished rider can stand
    home(): { position: P; yaw: number } {
        const { line, finish } = this.course, [x, y, z] = line.find(p => p[2] >= finish + 20) ?? line.at(-1)!;
        return { position: { x, y, z }, yaw: 0 };
    }
    // the race line a little further down, on snow that carries on: beside where the rider was, never back uphill.
    // Whoever needs it again right away (again: how often) is put past the spot, not in front of it once more.
    rescue(again = 0): { position: P; yaw: number } {
        const z = this.last?.z ?? 0, { line } = this.course;
        for (let i = line.findIndex(p => p[2] > z + 15 + 35 * Math.min(again, 3)); i >= 0 && i + 6 < line.length; i++) {
            const [x, y, at] = line[i], [x2, y2, to] = line[i + 6];
            if (this.within(this.course.cracks, { x, y, z: at })) continue; // past the gap, never into it again
            if (y - y2 > 0 && y - y2 < (to - at) * 1.1) return { position: { x, y, z: at }, yaw: Math.atan2(x2 - x, to - at) * 180 / Math.PI };
        }
        return this.course.checkpoints.find(c => c.position.z > z + 5) ?? this.course.checkpoints.at(-1)!;
    }
}
