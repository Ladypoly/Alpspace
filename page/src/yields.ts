// Things that give way and soft things beside the runs: fences, signs and crates cost a third of the speed, branches, heaps and bushes a little. Rocks, trunks and houses are colliders of
// the mountain itself. Where they stand comes out of the shown mountains, in straight metres, a small file of its own for each mountain (yields-<mountain>.json, beside index.html), loaded
// with the ride. Without it everything rides as before. Every page judges its own rider only, so fifty riders cost no more than one.
import type { P } from "./run.ts";

export type Yield = 1 | 2; // 1 gives way, 2 soft
export interface YieldFile { gives: string; soft: string }
export const TAKES: Record<Yield, number> = { 1: .32, 2: .15 }; // how much of the speed, over a third of a second (the graph gives most of it back a second later)
export const REST = 1.4, SLOW = 8, KIND = 1.5; // seconds between two; m/s below which nothing is taken, so nobody is ever held; seconds of peace after being carried
const DOWN = .8, UP = .6, FAR = 9, STEP = .5; // a rider is reported at the hip: how far below and above that they reach; metres between two reports that are a ride and no carry; how fine the way between is looked at
const A = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-_", GO_ON = 63, LOW = .55, HIGH = 1.1;

type Columns = Map<number, [low: number, high: number][]>;
const key = (z: number, x: number) => z * 4096 + x + 2048;
/** the text of one kind; cell: how wide its columns are, wide: letters for the place across the hill, line: the race line, whose height the low edges are counted from */
export function readYields(text: string, cell: number, wide: 1 | 2, line: readonly number[][]): Columns {
    const out: Columns = new Map(), n = (i: number) => A.indexOf(text[i]); let z = 0, k = 0;
    for (let i = 0; i < text.length;) {
        const d = n(i++); z += d; if (d === GO_ON) continue;
        const x = wide === 2 ? n(i) * 64 + n(i + 1) - 2048 : n(i) - 32; i += wide; const size = n(i), low = n(i + 1) * 64 + n(i + 2) - 2048; i += 3;
        while (k + 2 < line.length && line[k + 1][2] <= z * cell) k++;
        const a = line[k], b = line[k + 1], t = Math.min(1, Math.max(0, (z * cell - a[2]) / (b[2] - a[2]))), y = a[1] + (b[1] - a[1]) * t + low * LOW;
        for (let q = 0; q <= size >> 3; q++) { const at = key(z, x + q), was = out.get(at), one: [number, number] = [y, y + ((size & 7) + 1) * HIGH]; if (was) was.push(one); else out.set(at, [one]); }
    }
    return out;
}

const files = new Map<string, Promise<YieldFile | null>>();
/** never fails: a mountain whose file does not come has nothing that brakes; the next ride asks again */
export function yieldsOf(slope: string, get: (url: string) => Promise<{ ok: boolean; json(): Promise<unknown> }> = url => fetch(url)): Promise<YieldFile | null> {
    const was = files.get(slope); if (was) return was;
    const load = async () => {
        try { const got = await get(`yields-${slope}.json`), f = got.ok ? await got.json() as Partial<YieldFile> | null : null; if (typeof f?.gives === "string" && typeof f.soft === "string") return f as YieldFile; } catch { /* as if there were none */ }
        files.delete(slope); return null;
    };
    const now = Promise.resolve().then(load); files.set(slope, now); return now;
}

export function makeYields(line: readonly number[][]) {
    let gives: Columns = new Map(), soft: Columns = new Map(), last: P | null = null, calm = -Infinity;
    const at = (all: Columns, cell: number, x: number, y: number, z: number) => (all.get(key(Math.round(z / cell), Math.round(x / cell))) ?? []).some(([low, high]) => y - DOWN < high && y + UP > low);
    return {
        fill(f: YieldFile | null) { if (f) { gives = readYields(f.gives, 1, 2, line); soft = readYields(f.soft, 2, 1, line); } },
        // p: where the rider was reported, now: seconds
        met(p: P, now: number, speed: number, carried: boolean): Yield | 0 {
            const was = last; last = p; if (carried) { calm = now + KIND; return 0; }
            if (!was || now < calm || speed < SLOW) return 0;
            const far = Math.hypot(p.x - was.x, p.z - was.z); if (far > FAR) return 0;
            let got: Yield | 0 = 0; const n = Math.max(1, Math.ceil(far / STEP));
            for (let i = 1; i <= n && got !== 1; i++) { const t = i / n, x = was.x + (p.x - was.x) * t, y = was.y + (p.y - was.y) * t, z = was.z + (p.z - was.z) * t; if (at(gives, 1, x, y, z)) got = 1; else if (at(soft, 2, x, y, z)) got = 2; }
            if (got) calm = now + REST; return got;
        },
    };
}
