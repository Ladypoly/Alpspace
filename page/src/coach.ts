// Teaches one thing at a time while riding, at the moment it can be tried, until it has been done once. Never twice at once, never for ever.
import type { P } from "./run.ts";
import { FULL } from "./uber.ts";
import type { Words } from "./words.ts";

export const SKILLS = ["steer", "jump", "spin", "boost", "flip", "grab", "toy", "special"] as const;
export type Skill = (typeof SKILLS)[number];
export interface Moment { t: number; grounded: boolean; at: P; speed: number; boost: number; crouched: boolean }
const GAP = 13, SHOWN = 4, REACH = 45; // seconds between tips; then it is let go; how far to the side a jump still counts as ahead

export function makeCoach(lips: readonly P[], w: Words, learned: readonly string[], save: (all: string[]) => void) {
    const known = new Set(learned.filter(s => (SKILLS as readonly string[]).includes(s))), shown = new Map<Skill, number>();
    let last = -99, begun = -1, cued = -1;
    const words: Record<Skill, [string, string]> = {
        steer: [`${w.stick.toUpperCase()}: STEER`, w.keys ? "W is faster, S brakes" : "Forward is faster, back brakes"],
        jump: [`HOLD ${w.jump.toUpperCase()} NOW`, "Let go at the edge"],
        spin: ["NEXT JUMP: SPIN", w.keys ? "In the air hold A or D, then let go" : `In the air push the ${w.low} sideways, then let go`],
        boost: [`${w.boost.toUpperCase()}: BOOST`, "Hold it to go faster"],
        flip: ["NEXT JUMP: FLIP", w.keys ? "In the air hold W or S, then let go" : `In the air hold ${w.grip} and push the ${w.low} back`],
        grab: ["NEXT JUMP: GRAB", `In the air hold ${w.grip} and leave the ${w.low} alone`],
        toy: ["NEXT JUMP: LET THE BOARD GO", `In the air tap ${w.boost}, the ${w.low} pick${w.keys ? "" : "s"} the trick`],
        special: ["NEXT JUMP: SPECIAL", `In the air hold ${w.grip}, tap ${w.boost}`],
    };
    const learn = (s: Skill) => { known.add(s); save([...known]); };
    // seconds to the next edge worth jumping off
    function edge(m: Moment) {
        const z = lips.filter(l => l.z > m.at.z && Math.abs(l.x - m.at.x) < REACH).reduce((a, l) => Math.min(a, l.z), Infinity);
        return m.speed > 4 ? (z - m.at.z) / m.speed : Infinity;
    }
    return {
        tip(m: Moment): { line: string; sub: string; seconds: number } | null {
            if (begun < 0) begun = m.t;
            if (!m.grounded || m.t - begun < 1) return null;
            const to = edge(m);
            if (!known.has("jump") && known.has("steer") && m.crouched && to < .3 && m.t - cued > 2) { cued = m.t; return { line: "LET GO!", sub: "", seconds: .7 }; }
            if (m.t - last < GAP) return null;
            const fits = (s: Skill) => (s === "steer" ? true : s === "boost" ? m.boost > .25 : s === "jump" ? to > .7 && to < 2 : to > 1 && to < 4 && (s !== "special" || m.boost >= FULL));
            const next = SKILLS.filter(s => !known.has(s)).slice(0, known.has("steer") ? 3 : 1).find(fits);
            if (!next) return null;
            last = m.t; const n = (shown.get(next) ?? 0) + 1; shown.set(next, n); if (n >= SHOWN) learn(next); // it has been said often enough
            return { line: words[next][0], sub: words[next][1], seconds: next === "jump" ? 1.8 : 3.2 };
        },
        // true when it was the first time, and a tip had asked for it
        did(s: Skill) { if (known.has(s)) return false; learn(s); return shown.has(s); },
        fresh() { begun = -1; last = -99; },
        done: () => SKILLS.every(s => known.has(s)),
    };
}
export type Coach = ReturnType<typeof makeCoach>;
