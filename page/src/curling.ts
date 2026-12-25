// Bar curling on the long table: the rules, and how a shot runs. No app calls in here; curlplay.ts puts it on the table.
// Every page works a shot out for itself from the same numbers, so only its start has to be sent.
// Positions in metres on the table: x from the thrower's end towards the rings, z across, both from the starting spot.
export const R = .054, HOUSE = 2.43, SIDE = .33 - R, END = 2.95 - R, BACK = -.30; // stone, middle of the rings, rails
export const FRICTION = .30, STONES = 8, WAIT = 20_000; // after this long anyone may throw for the side whose turn it is
export const SLOWEST = .98, FASTEST = 1.42, WIDEST = .13; // m/s, and how far aside a shot can be aimed (across per ahead)
const GAP = .1, STEP = 1 / 240, KNOCK = .92, RAIL = .5;
export type Spot = [x: number, z: number];
export interface Leg { stone: number; t: number; x: number; z: number; vx: number; vz: number; lasts: number } // from t on, slowing down until it lies still
export interface Shot { legs: Leg[]; knocks: { t: number; hard: number }[]; rest: (Spot | null)[]; lasts: number }

// Plus, minus, times, divided and square root only: those give the same digits on every device.
export function run(before: readonly (Spot | null)[], stone: number, vx: number, vz: number): Shot {
    const s = before.map((p, i) => (i === stone ? { x: 0, z: 0, vx, vz } : p && { x: p[0], z: p[1], vx: 0, vz: 0 }));
    const legs: Leg[] = [], knocks: Shot["knocks"] = [];
    const speed = (b: { vx: number; vz: number }) => Math.sqrt(b.vx * b.vx + b.vz * b.vz);
    const leg = (i: number, t: number) => { const b = s[i]!; legs.push({ stone: i, t, x: b.x, z: b.z, vx: b.vx, vz: b.vz, lasts: speed(b) / FRICTION }); };
    // stones that lean on each other nudge every step; one message per stone in this time is enough to draw it
    const told = s.map(() => -1), due = new Set<number>();
    leg(stone, 0); told[stone] = 0;
    let k = 0;
    for (; k < 240 * 12; k++) {
        const t = (k + 1) * STEP, hit = new Set<number>(); let moving = false;
        for (const b of s) if (b) {
            const v = speed(b); if (v === 0) continue;
            const left = v - FRICTION * STEP; if (left <= 0) { b.x += b.vx * STEP * .5; b.z += b.vz * STEP * .5; b.vx = b.vz = 0; continue; }
            b.vx *= left / v; b.vz *= left / v; b.x += b.vx * STEP; b.z += b.vz * STEP; moving = true;
        }
        for (let i = 0; i < s.length; i++) {
            const b = s[i]; if (!b) continue;
            if (Math.abs(b.z) > SIDE && b.z * b.vz > 0) { knocks.push({ t, hard: Math.abs(b.vz) }); b.z = b.z > 0 ? SIDE : -SIDE; b.vz *= -RAIL; hit.add(i); }
            if (b.x > END && b.vx > 0) { knocks.push({ t, hard: b.vx }); b.x = END; b.vx *= -RAIL * .5; hit.add(i); }
            if (b.x < BACK && b.vx < 0) { b.x = BACK; b.vx = 0; hit.add(i); }
            for (let j = i + 1; j < s.length; j++) {
                const c = s[j]; if (!c) continue;
                const dx = c.x - b.x, dz = c.z - b.z, d2 = dx * dx + dz * dz; if (d2 >= 4 * R * R || d2 === 0) continue;
                const d = Math.sqrt(d2), nx = dx / d, nz = dz / d, closing = (b.vx - c.vx) * nx + (b.vz - c.vz) * nz, over = (2 * R - d) / 2;
                b.x -= nx * over; b.z -= nz * over; c.x += nx * over; c.z += nz * over;
                if (closing > 0) { const q = closing * (1 + KNOCK) / 2; b.vx -= q * nx; b.vz -= q * nz; c.vx += q * nx; c.vz += q * nz; if (closing > .04) knocks.push({ t, hard: closing }); }
                hit.add(i); hit.add(j);
            }
        }
        for (const i of hit) due.add(i);
        for (const i of due) if (t - told[i] >= GAP || !moving) { leg(i, t); told[i] = t; due.delete(i); }
        if (!moving && !hit.size) break;
    }
    return { legs, knocks, rest: s.map(b => b && [mm(b.x), mm(b.z)] as Spot), lasts: (k + 1) * STEP };
}
const mm = (v: number) => Math.round(v * 1000) / 1000;
export const aimed = (aim: number, power: number): [number, number] => { const v = SLOWEST + (FASTEST - SLOWEST) * power; return [mm(v), mm(v * WIDEST * aim)]; };

// three rings: 3 points in the middle, 2, and 1 for anything that still touches the outer one
export const pointsAt = (p: Spot | null) => { if (!p) return 0; const d = Math.sqrt((p[0] - HOUSE) ** 2 + p[1] ** 2); return d <= .12 ? 3 : d <= .195 ? 2 : d <= .27 + R ? 1 : 0; };
export const score = (at: readonly (Spot | null)[]): [red: number, blue: number] => [0, 4].map(from => at.slice(from, from + 4).reduce((sum, p) => sum + pointsAt(p), 0)) as [number, number];

export interface Game { n: number; before: (Spot | null)[]; v: [number, number]; red: string[]; blue: string[]; round: number } // n stones thrown; the last one left the spot at v, with the others lying as before
export const empty = (round = 0): Game => ({ n: 0, before: Array(STONES).fill(null), v: [0, 0], red: [], blue: [], round });
export const stoneOf = (n: number) => (n % 2) * 4 + (n >> 1); // red begins, then by turns
export const last = (g: Game): Shot | null => (g.n ? run(g.before, stoneOf(g.n - 1), ...g.v) : null);
export const lying = (g: Game) => last(g)?.rest ?? g.before;
const sideOf = (g: Game, uid: string) => (g.red.includes(uid) ? 0 : g.blue.includes(uid) ? 1 : -1);
// Whose throw is it? Free until both sides have somebody; then that side's, and after a long wait anyone's, so nobody can block the table by leaving.
export function mayThrow(g: Game, uid: string, waited: number): boolean {
    if (g.n >= STONES) return false;
    const turn = g.n % 2, side = sideOf(g, uid), other = turn ? g.red : g.blue, own = turn ? g.blue : g.red;
    return side === turn || side === -1 || !own.length && other.every(u => u === uid) || waited > WAIT;
}
export function thrown(g: Game, uid: string, v: [number, number]): Game {
    const turn = g.n % 2, next: Game = { ...g, n: g.n + 1, before: lying(g), v, red: [...g.red], blue: [...g.blue] };
    if (sideOf(g, uid) === -1) { const team = turn ? next.blue : next.red; if (team.length < 8) team.push(uid); }
    return next;
}

// the shared record: one flat list of numbers and two lists of player ids
export const pack = (g: Game) => ({ n: g.n, round: g.round, v: g.v.map(q => Math.round(q * 1000)), at: g.before.flatMap(p => (p ? [Math.round(p[0] * 1000), Math.round(p[1] * 1000)] : [-9999, 0])), red: g.red.join(" "), blue: g.blue.join(" ") });
export function unpack(raw: unknown): Game | null {
    const r = raw as Record<string, unknown> | null; if (!r || typeof r !== "object") return null;
    const ints = (v: unknown, count: number, most: number) => (Array.isArray(v) && v.length === count && v.every(q => Number.isInteger(q) && Math.abs(q) <= most) ? v as number[] : null);
    const at = ints(r.at, STONES * 2, 9999), v = ints(r.v, 2, 2000), n = Number(r.n), round = Number(r.round), ids = (q: unknown) => String(q ?? "").split(" ").filter(Boolean).slice(0, 8);
    if (!at || !v || !Number.isInteger(n) || n < 0 || n > STONES || !Number.isInteger(round)) return null;
    return { n, round, v: [v[0] / 1000, v[1] / 1000], before: Array.from({ length: STONES }, (_, i) => (at[2 * i] === -9999 ? null : [at[2 * i] / 1000, at[2 * i + 1] / 1000] as Spot)), red: ids(r.red), blue: ids(r.blue) };
}
