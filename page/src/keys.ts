// Keyboard and mouse on the board. The keys everybody knows: WASD or the arrows steer, Space jumps, Shift boosts, the left mouse button takes hold of the board.
// A key is either down or up, so the steering is wound in softly: a tap is a small correction, held down it is a full turn. In the air W and S are flips by themselves;
// only a key pressed after leaving the snow turns the rider over, so whoever still tucks with W on the way over an edge just jumps.
export type Act = "left" | "right" | "up" | "down" | "jump" | "boost" | "grip" | "use" | "leave";
export const BOUND: Record<Act, readonly string[]> = {
    left: ["A", "LeftArrow"], right: ["D", "RightArrow"], up: ["W", "UpArrow"], down: ["S", "DownArrow"],
    jump: ["Space", "Return"], boost: ["LeftShift", "RightShift", "F"], grip: ["Mouse0", "Q"], use: ["E"], leave: ["Backspace"],
};
// Unity's numbers, for an app that does not name them
const CODES: Record<string, number> = { A: 97, D: 100, W: 119, S: 115, F: 102, Q: 113, E: 101, Space: 32, Return: 13, Backspace: 8, LeftShift: 304, RightShift: 303, UpArrow: 273, DownArrow: 274, RightArrow: 275, LeftArrow: 276, Mouse0: 323 };
export const FIRST = .35, WIND = 260, BACK = 110, JUST = 160, ALONE = 120; // how far a tap turns at once; ms to a full turn, and back to the middle; ms before leaving the snow in which a key still counts as pressed in the air; ms round an E in which the app's own grab is that E
export interface KeyIntents { turn: number; moveY: number; jump: boolean; action: boolean; exit: boolean }
export const REST: KeyIntents = { turn: 0, moveY: 0, jump: false, action: false, exit: false };
export interface KeysWiring {
    riding(): boolean; // on a board or a sled: everywhere else the keys belong to the app
    air(): boolean;
    push(i: KeyIntents): void;
    grip(down: boolean): void; // takes hold of the board
    flip(on: boolean): void; // the stick turns the whole body over, without a hand on the board
    use(): void;
    now(): number;
    codes?: Record<string, number>; // BS.KeyCode
}
export function makeKeys(w: KeysWiring) {
    const act = new Map<number, Act>(); for (const [a, names] of Object.entries(BOUND) as [Act, readonly string[]][]) for (const n of names) act.set(w.codes?.[n] ?? CODES[n], a);
    const down = new Map<number, number>(); // key: since when
    let turn = 0, last = w.now(), sent = REST, flips = false, off = -Infinity, was = false, usedAt = -Infinity, spent = -Infinity;
    const held = (a: Act) => { let at = 0; for (const [k, t] of down) if (act.get(k) === a) at = Math.max(at, t || 1); return at; }; // 0: not down
    const flip = (on: boolean) => { if (on !== flips) { flips = on; w.flip(on); } };
    function tick() {
        const t = w.now(), dt = Math.min(200, t - last); last = t; if (!down.size && !turn && sent === REST && !flips && !w.air()) { was = false; return; }
        const air = w.air(); if (air && !was) off = t; was = air;
        const to = (held("right") ? 1 : 0) - (held("left") ? 1 : 0), ahead = (held("up") ? 1 : 0) - (held("down") ? 1 : 0);
        if (air) turn = to; // a spin is wanted whole
        else if (!to) turn = Math.abs(turn) <= dt / BACK ? 0 : turn - Math.sign(turn) * dt / BACK;
        else turn = turn * to < FIRST ? to * FIRST : to * Math.min(1, Math.abs(turn) + dt / WIND * (1 - FIRST));
        flip(air && ahead !== 0 && Math.max(held("up"), held("down")) >= Math.max(off - JUST, spent + 1));
        const next: KeyIntents = { turn: Math.round(turn * 10) / 10, moveY: ahead, jump: held("jump") > 0, action: held("boost") > 0, exit: held("leave") > 0 };
        if ((Object.keys(next) as (keyof KeyIntents)[]).every(k => next[k] === sent[k])) return;
        sent = next.turn || next.moveY || next.jump || next.action || next.exit ? next : REST; w.push(sent);
    }
    function clear() { if (held("grip")) w.grip(false); down.clear(); flip(false); turn = 0; if (sent !== REST) { sent = REST; w.push(REST); } }
    return {
        press(key: number) {
            const a = act.get(key); if (!a || down.has(key)) return; if (a === "use") usedAt = w.now(); if (!w.riding()) return;
            if (a === "use") { w.use(); return; } const first = !held(a); down.set(key, w.now()); if (a === "grip") { if (first) w.grip(true); return; } tick();
        },
        release(key: number) { const a = act.get(key); if (!a || !down.delete(key)) return; if (a === "grip") { if (!held(a)) w.grip(false); return; } tick(); },
        /** twenty times a second */
        tick() { if (!w.riding()) { if (down.size || sent !== REST || turn) clear(); return; } tick(); },
        /** the board has just left the feet: the direction picked that trick and is no flip any more */
        spent() { spent = w.now(); flip(false); },
        /** the app takes E for its grab key as well; here it uses what the rider carries */
        ownGrab: () => w.now() - usedAt < ALONE,
    };
}
export type Keys = ReturnType<typeof makeKeys>;
