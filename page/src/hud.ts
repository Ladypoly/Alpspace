// What floats in front of a rider. Lines that pop up take turns, the more important one first.
import { big, clock, WORD } from "./tricks.ts";
import type { World } from "./scene.ts";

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
        time(s: number | null) { world.say("HudTime", s === null ? "" : clock(Math.max(0, s)).slice(0, -1)); },
        exact(s: number) { world.say("HudTime", clock(s)); },
        place(text: string) { world.say("HudPlace", text); },
        score(n: number | null) { world.say("HudScore", n === null ? "" : big(n)); },
        combo(pot: number, mult: number) { world.say("HudCombo", mult ? `${big(pot)} x${mult}` : ""); },
        line(text: string) { world.say("HudCombo", text); },
        speed(kmh: number) { world.say("HudSpeed", `${Math.round(kmh)}`); },
        count(text: string) { world.say("HudCount", text); },
        word(letters: number) { world.say("HudWord", letters ? `<color=#FFD640>${WORD.slice(0, letters)}</color><color=#FFFFFF55>${WORD.slice(letters)}</color>` : ""); },
        wipe() { clear(); until = 0; for (const n of ["HudTime", "HudPlace", "HudScore", "HudCombo", "HudSpeed", "HudCount", "HudWord"]) world.say(n, ""); },
    };
}
export type Hud = ReturnType<typeof makeHud>;
