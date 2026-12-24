// What floats in front of a rider: one line at the top, one short message, the countdown and the boost meter.
// The meter itself is filled by the ride's graph; the page only names it. Messages take turns, the more important one first.
import { clock } from "./tricks.ts";
import type { World } from "./scene.ts";

const small = (text: string) => `  <size=65%><color=#FFD640>${text}</color></size>`;
export function makeHud(world: World) {
    let until = 0, weight = 0;
    const clear = () => { world.say("HudTrick", ""); world.say("HudSub", ""); weight = 0; };
    return {
        pop(line: string, sub: string, seconds: number, importance = 1, now = performance.now()) {
            if (now < until && importance < weight) return;
            world.say("HudTrick", line); world.say("HudSub", sub);
            until = now + seconds * 1000; weight = importance;
        },
        tick(now = performance.now()) { if (weight && now > until) clear(); },
        top(text: string, extra = "") { world.say("HudTop", text + (extra ? small(extra) : "")); },
        time(s: number, extra = "") { this.top(clock(Math.max(0, s)).slice(0, -1), extra); },
        count(text: string) { world.say("HudCount", text); },
        boost(ready: boolean) { world.say("HudBoost", ready ? "<color=#FFD640>SPECIAL READY</color>  grip + trigger in the air" : "BOOST"); },
        wipe() { clear(); until = 0; for (const n of ["HudTop", "HudCount"]) world.say(n, ""); this.boost(false); },
    };
}
export type Hud = ReturnType<typeof makeHud>;
