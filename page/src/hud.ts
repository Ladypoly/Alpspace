// What floats in front of a rider: one line at the top, one short message, and the countdown.
// How much boost there is shines on the board and the skis (the ride's graph); the page only says when it is full. Messages take turns, the more important one first.
import { clock } from "./tricks.ts";
import type { World } from "./scene.ts";
import { FULL } from "./uber.ts";

const BAR = 30; // strokes
const small = (text: string) => `  <size=65%><color=#FFD640>${text}</color></size>`;
export function makeHud(world: World, special: () => string = () => "grip + trigger") {
    let over = false; const now_ = ["", ""], line = (i: 0 | 1, text: string) => { now_[i] = text; if (!over) world.say(i ? "HudSub" : "HudTrick", text); }; // over: the bar stands there, and what else is said waits behind it
    let until = 0, weight = 0, full = false, base = ["", ""];
    const clear = () => { line(0, base[0]); line(1, base[1]); weight = 0; };
    return {
        pop(top: string, sub: string, seconds: number, importance = 1, now = performance.now()) {
            if (now < until && importance < weight) return; // a held line gives way
            line(0, top); line(1, sub);
            until = now + seconds * 1000; weight = importance;
        },
        rest(top: string, sub: string) { base = [top, sub]; if (!weight) clear(); }, // what is there whenever nothing else is, like the result of a run
        hold(top: string, sub: string) { line(0, top); line(1, sub); until = 0; weight = 9; }, // stays until the next pop, wipe or free()
        free() { if (weight === 9) clear(); }, // only a held line
        /** a bar that fills while a button is held, from 0 to 1, with what it is for; null takes it away again */
        bar(text: string | null, full = 0, left = 0) {
            if (text === null) { if (over) { over = false; world.say("HudTrick", now_[0]); world.say("HudSub", now_[1]); } return; }
            over = true; const n = Math.round(Math.max(0, Math.min(1, full)) * BAR); world.say("HudTrick", text); world.say("HudSub", `<color=#FFD640>${"|".repeat(n)}</color><color=#FFFFFF40>${"|".repeat(BAR - n)}</color>  ${left}`);
        },
        tick(now = performance.now()) { if (weight && weight < 9 && now > until) clear(); },
        top(text: string, extra = "") { world.say("HudTop", text + (extra ? small(extra) : "")); },
        time(s: number, extra = "") { this.top(clock(Math.max(0, s)).slice(0, -1), extra); },
        count(text: string) { world.say("HudCount", text); },
        boost(level: number) { if (level >= FULL && !full) { full = true; this.pop("BOOST FULL", `special: ${special()} in the air`, 2.2, 1); return true; } if (level < .8) full = false; return false; }, // said once each time it fills up
        wipe() { base = ["", ""]; clear(); until = 0; for (const n of ["HudTop", "HudCount"]) world.say(n, ""); full = false; },
    };
}
export type Hud = ReturnType<typeof makeHud>;
