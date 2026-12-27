// What an act sets loose gets in the way: wheels of cheese, lava bombs, an avalanche. Where each one is, second by second, comes out of the same Python data
// as the picture (tools/act_lib.py Danger -> acts.json), in straight metres. Every page judges its own rider and nobody else's, so what they see is what hits them.
// Never unfair: announced where it strikes, never twice in a row, never a full stop, never someone standing still, at the start or before the finish.
import type { P } from "./run.ts";

// a moving round thing. from: the second of the act it starts to count, every: seconds between two places in p; high: how far above its middle it still catches somebody;
// push: how hard, away from its middle, or [across, down the run]; deep: seconds in deep snow; drain: how much boost it costs
export interface Hit { from: number; every: number; r: number; high: number; p: number[][]; push: number | number[]; deep?: number; drain?: number; say: string }
export interface Loose { id: number; since: number; hits: readonly Hit[] } // an act that is under way: seconds since it was set off
export type Met = { kind: "hit"; hit: Hit; x: number; z: number; speed: number } | { kind: "close" };

export const SLOWED = .65, SUNK = .5, CRAWL = 14; // how much of the speed a hit takes for about a second (the graph gives most of it back); one that buries, as the deep snow after it brakes as well; below CRAWL m/s it takes little
export const GRACE = 3, SLACK = 3.5, HARDEST = 9, DEEP = 1.6; // seconds between two hits; metres that make a close call; m/s, below what the graph calls a crash; the graph's word for snow that brakes and still sprays
const STILL = 4, START = 80, END = 100, LATE = .05, SPAN = .13, STEPS = 3; // a report is a little old when it comes, and the next one a tenth of a second away: judged along the way between
const AGAIN = 2; // seconds between two close calls: an avalanche passes in many lumps and is one
const HEAD = 2, KINDER = 1.5; // metres a rider reaches up; seconds after being carried back

export function place(h: Hit, t: number): P | null {
    const k = (t - h.from) / h.every, n = h.p.length - 1; if (!(k >= 0) || k > n) return null;
    const i = Math.min(Math.floor(k), Math.max(n - 1, 0)), a = h.p[i], b = h.p[Math.min(i + 1, n)], f = k - i;
    return { x: a[0] + (b[0] - a[0]) * f, y: a[1] + (b[1] - a[1]) * f, z: a[2] + (b[2] - a[2]) * f };
}
// away from the middle, mostly to the side: nobody gains by being hit from behind
export function pushOf(h: Hit, dx: number, dz: number): { x: number; z: number } {
    let x: number, z: number;
    if (typeof h.push === "number") { const l = Math.hypot(dx, dz) || 1; x = dx / l; z = Math.min(dz / l, .15); if (Math.abs(x) < .45) x = dx < 0 ? -.45 : .45; const m = Math.hypot(x, z); x *= h.push / m; z *= h.push / m; }
    else [x, z] = h.push;
    const l = Math.hypot(x, z), f = l > HARDEST ? HARDEST / l : 1; return { x: x * f, z: z * f };
}

// never off the course: this close to its edge the blow goes back towards the middle. beside: how far outside the course a place is, 0 on it
export const EDGE = 14;
export function inward(push: { x: number; z: number }, at: P, beside: (at: P) => number): { x: number; z: number } {
    const to = beside({ ...at, x: at.x + Math.sign(push.x) * EDGE }), back = beside({ ...at, x: at.x - Math.sign(push.x) * EDGE }); return to > back ? { x: -push.x, z: push.z } : push;
}

export function makeHazards(range: { start: number; finish: number }) {
    let last: { at: P; t: number } | null = null, struck = -Infinity, calm = -Infinity, told = -Infinity; const near = new Map<string, number>();
    return {
        // at: where the rider was reported, now: seconds
        judge(loose: readonly Loose[], at: P, now: number, rider: { speed: number; carried: boolean }): Met | null {
            const was = last; last = { at, t: now }; if (rider.carried) { calm = now + KINDER; near.clear(); return null; }
            const dt = was ? now - was.t : 0, ok = was && dt > .02 && dt < .5, v = ok ? { x: (at.x - was.at.x) / dt, y: (at.y - was.at.y) / dt, z: (at.z - was.at.z) / dt } : { x: 0, y: 0, z: 0 };
            if (Math.hypot(v.x, v.z) > 80 || rider.speed < STILL || at.z < range.start + START || at.z > range.finish - END || now < calm) { near.clear(); return null; }
            let met: Met | null = null; const seen = new Set<string>();
            for (const a of loose) for (let i = 0; i < a.hits.length; i++) {
                const h = a.hits[i], key = `${a.id}:${i}`;
                for (let k = 0; k < STEPS; k++) {
                    const s = SPAN * k / (STEPS - 1), c = place(h, a.since - LATE + s); if (!c) continue;
                    const dx = at.x + v.x * s - c.x, dy = at.y + v.y * s - c.y, dz = at.z + v.z * s - c.z, gap = Math.hypot(dx, dz) - h.r;
                    if (gap > SLACK || dy < -h.r - 5) continue;
                    if (gap <= 0 && dy <= h.high && dy >= -h.r - HEAD) { // what flies over their head by more than that is a sight, not a hit
                        if (now - struck < GRACE) { near.delete(key); continue; } struck = now; near.clear(); return { kind: "hit", hit: h, speed: rider.speed, ...pushOf(h, dx, dz) }; }
                    if (dy > h.high + 12) continue; // far over it is no close call
                    seen.add(key); if (!near.has(key)) near.set(key, now);
                }
            }
            for (const key of near.keys()) if (!seen.has(key)) { near.delete(key); if (now - struck > GRACE && now - told > AGAIN) { told = now; met = { kind: "close" }; } } // it is past, and did nothing
            return met;
        },
        fresh() { last = null; near.clear(); struck = calm = told = -Infinity; },
    };
}
