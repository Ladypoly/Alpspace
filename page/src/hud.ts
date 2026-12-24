// What floats in front of a rider: one line at the top, one short message, the countdown and the boost meter.
// The meter itself is filled by the ride's graph; the page only names it. Messages take turns, the more important one first.
import { clock } from "./tricks.ts";
import type { World } from "./scene.ts";

const small = (text: string) => `  <size=65%><color=#FFD640>${text}</color></size>`;
export function makeHud(world: World, special = "grip + trigger") {
    let until = 0, weight = 0, base = ["", ""];
    const clear = () => { world.say("HudTrick", base[0]); world.say("HudSub", base[1]); weight = 0; };
    return {
        pop(line: string, sub: string, seconds: number, importance = 1, now = performance.now()) {
            if (now < until && importance < weight) return; // a held line gives way
            world.say("HudTrick", line); world.say("HudSub", sub);
            until = now + seconds * 1000; weight = importance;
        },
        rest(line: string, sub: string) { base = [line, sub]; if (!weight) clear(); }, // what is there whenever nothing else is, like the result of a run
        hold(line: string, sub: string) { world.say("HudTrick", line); world.say("HudSub", sub); until = 0; weight = 9; }, // stays until the next pop, wipe or free()
        free() { if (weight === 9) clear(); }, // only a held line

        tick(now = performance.now()) { if (weight && weight < 9 && now > until) clear(); },
        top(text: string, extra = "") { world.say("HudTop", text + (extra ? small(extra) : "")); },
        time(s: number, extra = "") { this.top(clock(Math.max(0, s)).slice(0, -1), extra); },
        count(text: string) { world.say("HudCount", text); },
        boost(ready: boolean) { world.say("HudBoost", ready ? `<color=#FFD640>SPECIAL READY</color>  ${special} in the air` : "BOOST"); },
        wipe() { base = ["", ""]; clear(); until = 0; for (const n of ["HudTop", "HudCount"]) world.say(n, ""); this.boost(false); },
    };
}
export type Hud = ReturnType<typeof makeHud>;
