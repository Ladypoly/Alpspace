// The mountains are modelled straight and bent along a winding line. The page keeps to straight metres, down the hill and across it, so
// that "further down" is always a bigger z; only what goes to the scene or comes from it is bent. The same sums as tools/bend.py, which explains them.
import type { P } from "./run.ts";

export interface Bend { at(p: P): P; back(p: P): P; yaw(p: P): number } // yaw: which way down the hill is there, in degrees
export const STRAIGHT: Bend = { at: p => p, back: p => p, yaw: () => 0 };
const CORE = 18, CALM = 2.6, BANK = 24, SIDE = 30, FADE = 45, LO = -200, HI = 3200, STEPS = 24, K = .7979;
const clamp = (v: number, a: number, b: number) => Math.max(a, Math.min(b, v));

export function makeBend(f: { turns: number[][]; hold?: number[][] }): Bend {
    const turns = f.turns.map(([c, w, a]) => [c, w, a * Math.PI / 180]), hold = f.hold ?? [];
    const head = (z: number, off: number) => turns.reduce((o, [c, w, a]) => o + a * (.5 + .5 * Math.tanh(K * (z - c) / Math.hypot(w, CALM * off))), 0);
    const curve = (z: number) => turns.reduce((o, [c, w, a]) => o + a / w * .39895 / Math.cosh(clamp(K * (z - c) / w, -40, 40)) ** 2, 0);
    const core = (z: number) => hold.reduce((o, [a, b, w, fade = FADE]) => { const t = clamp(Math.max(a - z, z - b) / fade, 0, 1); return Math.max(o, CORE + (w - CORE) * (1 - t * t * (3 - 2 * t))); }, CORE);
    const lift = (x: number, z: number) => -BANK * curve(z) * SIDE * Math.tanh(x / SIDE);
    const cx = new Float64Array(HI - LO + 1), cz = new Float64Array(HI - LO + 1);
    for (let i = 1, a = head(LO, 0); i < cx.length; i++) { const b = head(LO + i, 0); cx[i] = cx[i - 1] + (Math.sin(a) + Math.sin(b)) / 2; cz[i] = cz[i - 1] + (Math.cos(a) + Math.cos(b)) / 2; a = b; }
    const x0 = cx[-LO], z0 = cz[-LO]; for (let i = 0; i < cx.length; i++) { cx[i] -= x0; cz[i] -= z0; }
    function ground(x: number, z: number): [number, number] {
        const q = clamp(z, LO, HI), over = z - q, i = Math.min(Math.floor(q - LO), cx.length - 2), t = q - LO - i, h = head(z, 0), e = over ? head(q, 0) : 0, w = core(z), c = clamp(x, -w, w), far = Math.abs(x - c), s = Math.sign(x);
        let px = cx[i] + (cx[i + 1] - cx[i]) * t + (over && Math.sin(e) * over) + Math.cos(h) * c, pz = cz[i] + (cz[i + 1] - cz[i]) * t + (over && Math.cos(e) * over) - Math.sin(h) * c;
        if (far > 0) for (let k = 0; k < STEPS; k++) { const a = far * (k / STEPS) ** 2, b = far * ((k + 1) / STEPS) ** 2, g = head(z, (a + b) / 2); px += Math.cos(g) * s * (b - a); pz -= Math.sin(g) * s * (b - a); }
        return [px, pz];
    }
    const headAt = (x: number, z: number) => head(z, Math.max(0, Math.abs(x) - core(z)));
    return {
        at(p) { const [x, z] = ground(p.x, p.z); return { x, y: p.y + lift(p.x, p.z), z }; },
        yaw: p => headAt(p.x, p.z) * 180 / Math.PI,
        back(p) {
            let near = 0, best = Infinity; for (let i = 0; i < cx.length; i++) { const d = (cx[i] - p.x) ** 2 + (cz[i] - p.z) ** 2; if (d < best) { best = d; near = i; } }
            let z = LO + near, h = head(z, 0), x = (p.x - cx[near]) * Math.cos(h) - (p.z - cz[near]) * Math.sin(h);
            for (let n = 0; n < 12; n++) {
                const [ax, az] = ground(x, z), [bx, bz] = ground(x, z + .5), ex = p.x - ax, ez = p.z - az; if (Math.abs(ex) + Math.abs(ez) < 1e-4) break; h = headAt(x, z);
                const jx = Math.cos(h), jz = -Math.sin(h), kx = (bx - ax) / .5, kz = (bz - az) / .5, d = jx * kz - jz * kx; if (Math.abs(d) < .05) break; // so far out that nothing is certain: near enough
                x += (ex * kz - ez * kx) / d; z += (jx * ez - jz * ex) / d;
            }
            return { x, y: p.y - lift(x, z), z };
        },
    };
}
