// Whether this player has keys or controllers in their hands, for every word that names one (words.ts). The app answers IsVR from the mode it is in at that moment: while it is still
// starting that can be the other one, it changes when a headset is put on or off, and an answer that is no answer reads as "no headset". So it is asked again and again, only a real
// answer counts, and what the player really presses counts more than an old answer. No app calls in here.
export const SOON = 2_000, LATER = 10_000, SURE = 30_000; // ms: how often it is asked at first, and after that; from when on
const TWICE = 10_000; // in a headset one bumped key is no keyboard player: two within this time, and no stick moved meanwhile

/** the app's answer (Android, Windows, VR, slow): null when it is none */
export const readVr = (fields: unknown): boolean | null => (Array.isArray(fields) && (fields[2] === "0" || fields[2] === "1") ? fields[2] === "1" : null);

export function makeDevice(w: { now(): number; ask(): Promise<boolean | null>; changed(keys: boolean): void }) {
    const began = w.now(); let keys = false, says: boolean | null = null, asked = -Infinity, asking = 0, key = -Infinity, stick = -Infinity;
    const set = (to: boolean) => { if (to !== keys) { keys = to; w.changed(to); } };
    async function ask() {
        const nth = ++asking; asked = w.now(); let vr: boolean | null = null; try { vr = await w.ask(); } catch { /* asked again */ }
        if (nth !== asking || vr === null || vr === says) return; says = vr; set(!vr); // only another answer than before counts: what was pressed since stays
    }
    return {
        keys: () => keys, known: () => says !== null, ask,
        tick() { const t = w.now(); if (t - asked >= (says === null || t - began < SURE ? SOON : LATER)) void ask(); },
        /** a key the game knows went down */
        key() { const t = w.now(), again = t - key < TWICE; key = t; if (says !== true || (again && t - stick > TWICE)) set(true); },
        /** a stick moved, or A or B was pressed: a desktop sends neither, unless somebody holds a gamepad */
        stick() { stick = w.now(); set(false); },
    };
}
