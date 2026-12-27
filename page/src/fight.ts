// The snowball fight on the hut's terrace. Take a ball from a heap, with a hand in it or by pointing at it, and throw: in VR swing and let go, or pull the trigger;
// with a mouse click. The thrower's graph (AL_Snow, tools/SnowBuild.cs) says from where and how fast, and every machine lets the same ball fly.
// What it hits is judged where it matters: each player's own machine knows whether they were hit; cans and hats answer on every machine alike.
export interface FightPlan { heaps: number[][]; targets: { name: string; at: number[]; r: number }[] }
export const TAG = "alp:snow", BALLS = 10, REST = 3.5, PAUSE = .3, FASTEST = 24, WIDE = 30;
const READY = .3, SPLAT = 1.2, STEP = 1000, MIDDLE = 50_000; // seconds after taking it in which a click is still the one that took it; millimetres
export interface FightWiring {
    plan: FightPlan;
    tell(message: string, value: number | string): unknown;
    shout(message: object): void;
    me(): string;
    name(uid: string): string;
    now(): number;
    free(): boolean; // in the hut and on foot
    on(): boolean; // wants to be thrown at
    say(text: string): void;
    buzz(amp: number, seconds: number, side?: number): void;
    took(): void;
}
// seven numbers for the graph, each six digits wide
export const pack = (ball: number, v: readonly number[]) => `${ball}${v.map(n => String(Math.round(n) + MIDDLE).padStart(6, "0")).join("")}`;
export function readThrow(m: Record<string, unknown>, heaps: readonly number[][]): number[] | null {
    const v = m.v; if (!Array.isArray(v) || v.length !== 6 || !v.every(n => typeof n === "number" && Number.isFinite(n) && Math.abs(n) < MIDDLE)) return null;
    return Math.hypot(v[3], v[4], v[5]) <= FASTEST * STEP && heaps.some(h => Math.hypot(h[0] - v[0] / STEP, h[2] - v[2] / STEP) < WIDE) ? v as number[] : null;
}
export function makeFight(w: FightWiring) {
    let held: { side: number; grip: boolean; at: number } | null = null, next = 0, struck = -Infinity, sent = false;
    const owner: string[] = [], last = new Map<string, number>(), knocked = w.plan.targets.map(() => -Infinity), hits = new Map<string, number>();
    const HINT = "SNOWBALL FIGHT\n<size=70%>Take one from the heap</size>";
    function board() { const top = [...hits].sort((a, b) => b[1] - a[1]).slice(0, 4); w.say(top.length ? `SNOWBALL FIGHT\n<size=80%>${top.map(([uid, n]) => `${w.name(uid)}  ${n}`).join("\n")}</size>` : HINT); }
    const count = (uid: string) => { hits.set(uid, (hits.get(uid) ?? 0) + 1); board(); };
    function take(side: number, grip: boolean) { if (!w.free() || held) return; held = { side, grip, at: w.now() }; sent = false; w.took(); void w.tell("Fight:hold", side + 1); w.buzz(.3, .06, side); }
    function drop() { if (!held) return; held = null; void w.tell("Fight:hold", 0); }
    function fly(uid: string, v: readonly number[]) { const n = next++ % BALLS; owner[n] = uid; void w.tell("Fight:fly", pack(n, v)); }
    function let_go(how: 1 | 2) { if (!held || sent) return; sent = true; void w.tell("Fight:throw", how); }
    board();
    return {
        heap(side = 1) { take(side, false); },
        trigger(side: number, down: boolean) { if (down && held && w.now() - held.at > READY && (held.side === side || !held.grip)) let_go(1); },
        grip(side: number, down: boolean) { if (down) { if (!held && w.free()) void w.tell("Fight:grab", side); } else if (held?.grip && held.side === side) let_go(2); },
        hear(text: string) {
            const [what, ...rest] = text.replace(/"/g, "").split(":"), n = rest.map(Number); if (n.some(v => !Number.isFinite(v))) return;
            if (what === "scoop") take(n[0], true);
            else if (what === "go" && held && n.length === 6) { const side = held.side; held = null; void w.tell("Fight:hold", 0); if (w.now() - (last.get(w.me()) ?? -Infinity) < PAUSE) return; last.set(w.me(), w.now()); w.buzz(.35, .05, side); w.shout({ tag: TAG, do: "throw", v: n }); fly(w.me(), n); }
            else if (what === "hit") {
                const uid = owner[n[0]]; if (!uid) return; let k = -1, best = .2;
                w.plan.targets.forEach((t, i) => { const d = Math.hypot(t.at[0] - n[1] / STEP, t.at[1] - n[2] / STEP, t.at[2] - n[3] / STEP) - t.r; if (d < best) { best = d; k = i; } });
                if (k >= 0 && w.now() - knocked[k] > REST) { knocked[k] = w.now(); void w.tell("Fight:knock", k); count(uid); if (uid === w.me()) w.buzz(.4, .1); }
            } else if (what === "me") {
                const uid = owner[n[0]]; if (!uid || uid === w.me() || !w.on() || !w.free() || w.now() - struck < SPLAT) return;
                struck = w.now(); void w.tell("Snow:face", 1); w.buzz(1, .2); count(uid); w.shout({ tag: TAG, do: "splat", by: uid });
            }
        },
        heard(uid: string, m: Record<string, unknown>) {
            if (m.do === "splat") { if (typeof m.by === "string" && m.by !== uid && [...owner].includes(m.by) && w.now() - (last.get(`${uid} hit`) ?? -Infinity) > SPLAT * .8) { last.set(`${uid} hit`, w.now()); count(m.by); if (m.by === w.me()) w.buzz(.7, .15); } return; }
            const v = m.do === "throw" ? readThrow(m, w.plan.heaps) : null; if (!v || w.now() - (last.get(uid) ?? -Infinity) < PAUSE * .6) return; last.set(uid, w.now()); fly(uid, v);
        },
        tick() { if (held && !w.free()) drop(); if (sent && held && w.now() - held.at > 60) drop(); },
        drop, holding: () => held !== null,
    };
}
