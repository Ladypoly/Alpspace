import type { P } from "./run.ts";

// The ice tunnel under the terrace belongs to the trick ramp and takes only its riders up. Whoever rides into it on the free ride would end in its lowest bend,
// deep in the mountain: the page brings them back out onto the snow. Its middle from just inside the mouth on, in the hut's metres (Assets/Alpspace/Practice/places.json, way).
export const CAVE: readonly (readonly [number, number, number])[] = [[-31.4, -24.8, 49.8], [-31.8, -31.2, 59.9], [-29.4, -37.1, 70], [-23.1, -42.2, 78.8], [-13.6, -46.3, 84.8], [-2.2, -49.2, 86.8], [9.3, -50.9, 84.2], [19.1, -51.2, 77.4], [25.9, -50.4, 67.5]];
const ROUND = 7;

export const inCave = (p: P): boolean => CAVE.slice(1).some(([bx, by, bz], i) => {
    const [ax, ay, az] = CAVE[i], x = bx - ax, y = by - ay, z = bz - az, t = Math.max(0, Math.min(1, ((p.x - ax) * x + (p.y - ay) * y + (p.z - az) * z) / (x * x + y * y + z * z)));
    return Math.hypot(ax + x * t - p.x, ay + y * t - p.y, az + z * t - p.z) < ROUND;
});
