import type { P } from "./run.ts";

// The ice tunnel under the terrace belongs to the trick ramp and takes only its riders up. Whoever rides into it on the free ride would end in its lowest bend,
// deep in the mountain: the page brings them back out onto the snow. Its middle from just inside the mouth on, in the hut's metres (Assets/Alpspace/Practice/places.json, way).
export const CAVE: readonly (readonly [number, number, number])[] = [[-28.3, -44.5, 97.2], [-27.2, -49.2, 108.2], [-24.1, -54.1, 118.7], [-18.7, -58.9, 128.3], [-10.9, -63.6, 136.1], [-1.2, -68, 141.6], [9.8, -71.8, 144.5], [21.4, -74.8, 144.1], [32.6, -76.7, 140.5], [42.5, -77.4, 133.8]];
const ROUND = 7;

export const inCave = (p: P): boolean => CAVE.slice(1).some(([bx, by, bz], i) => {
    const [ax, ay, az] = CAVE[i], x = bx - ax, y = by - ay, z = bz - az, t = Math.max(0, Math.min(1, ((p.x - ax) * x + (p.y - ay) * y + (p.z - az) * z) / (x * x + y * y + z * z)));
    return Math.hypot(ax + x * t - p.x, ay + y * t - p.y, az + z * t - p.z) < ROUND;
});
