// Wood ends a ride: a board, skis or a sled that comes onto planks takes its rider off, where they are. One rule for the free ride around the hut and for the trick ramp beside
// the terrace. Where the planks lie, in the hut's metres, as tools/hub_wood.py draws them from the hut's own models (their colliders are one sheet with the snow). No app calls in here.
import type { P } from "./run.ts";

type Corner = readonly [number, number]; // x, z
const box = (x0: number, x1: number, z0: number, z1: number): readonly Corner[] => [[x0, z0], [x1, z0], [x1, z1], [x0, z1]];
export const FLOORS: Readonly<Record<string, readonly Corner[]>> = {
    terrace: [[-10, -2.6], [-17.2, -2.6], [-21.6, 1.9], [-21.6, 6.6], [-20.9, 7.4], [-20.9, 10.2], [-18, 10.2], [-17.3, 11], [-10.3, 11]],
    porch: box(-10.7, 8.4, -1.4, .7),
    door: [[-4.2, .7], [-3, 1.6], [-2.2, 2.1], [.6, 2.1], [1.6, 1.6], [2.3, .7]], // the porch reaches further out in front of the door
    podium: box(-8.7, -3.8, 9, 10.5),
    gondola: box(8.8, 14, 11.8, 14.7),
};
const NOSE = .5, LOW = .2, HIGH = 2.4; // the front of a board is there before its rider; how high a rider's middle is while the board lies on planks

function inside(c: readonly Corner[], x: number, z: number) {
    let within = false, near = Infinity;
    c.forEach(([ax, az], i) => {
        const [bx, bz] = c[(i + 1) % c.length], t = Math.max(0, Math.min(1, ((x - ax) * (bx - ax) + (z - az) * (bz - az)) / ((bx - ax) ** 2 + (bz - az) ** 2)));
        near = Math.min(near, Math.hypot(ax + (bx - ax) * t - x, az + (bz - az) * t - z)); if (az > z !== bz > z && x < ax + (bx - ax) * (z - az) / (bz - az)) within = !within;
    });
    return within || near <= NOSE;
}
/** The planks a board at this place lies on, or none. Only for one that is on the ground: flying over them is no touch. */
export const woodAt = (p: P): string => (p.y < LOW || p.y > HIGH ? "" : Object.keys(FLOORS).find(n => inside(FLOORS[n], p.x, p.z)) ?? "");
/** Looking the way one came: from there to here, as a turn. */
export const facing = (from: P | null, to: P, otherwise = 180) => (from && Math.hypot(to.x - from.x, to.z - from.z) > .02 ? Math.atan2(to.x - from.x, to.z - from.z) * 180 / Math.PI : otherwise);
