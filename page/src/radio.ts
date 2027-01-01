// The mountain radio: everybody on one mountain hears each other, however far apart. Each mountain has a box the app takes for a megaphone stage (tools/RadioBuild.cs), switched off in the scene.
// This player's app goes by the boxes on this machine alone: only while the box is on here are far riders heard here and is the own voice carried to them. So it is on for riders and for whoever
// watches them, and never at the hut. A moderator's "off", mutes, blocks and the app's own megaphone button stand above it: nothing here asks for them or changes them, and where the world keeps
// the megaphone to moderators a box does nothing at all.
export const SAVED = "alpspace.radio.v1", TELL = "Radio:on", NONE = -1, LABEL = "Radio on or off";
export const ON = ["RADIO ON", "Riders on this mountain hear you.  Off: your radial menu"] as const;
export const OFF = ["RADIO OFF", "You hear only who is near, and only they hear you"] as const;
export const LATER = ["RADIO ON", "From your next run, riders on your mountain hear you"] as const;

/** seated at the start until back at the hut. On the way from one board to the next (boarding) it stays as it was; on the trick ramp, beside the hut, there is none */
export const spotOf = (phase: string, slope: number, ramp: boolean, was: number | null): number | null =>
    ramp || phase === "hut" ? null : phase === "boarding" ? was : slope;

export interface Wiring {
    tell(message: string, value: number): unknown; // to the scene's graph: which box is on, -1 none
    storage: { read(key: string): unknown; write(key: string, value: unknown): unknown };
    say(title: string, line: string): void;
    warn(text: string): void;
}
export function makeRadio(w: Wiring) {
    const saved = w.storage.read(SAVED) as { on?: unknown } | null; let wanted = saved?.on !== false;
    let ride: number | null = null, watching: number | null = null, sent: number | null = null /* not said yet */, busy = false;
    const where = () => ride ?? watching, box = () => (wanted ? where() ?? NONE : NONE);
    // the last word counts: what changes while one is on its way is sent after it, and one that fails is sent again with the next tick
    async function send() {
        if (busy || box() === sent) return; busy = true; const to = box();
        try { await w.tell(TELL, to); sent = to; } catch (e) { w.warn(`The radio did not hear ${to}: ${e instanceof Error ? e.message : String(e)}`); } finally { busy = false; }
    }
    function moved(was: number | null) { void send(); const at = where(); if (wanted && at !== null && at !== was) w.say(...ON); }
    return {
        /** many times a second: on which mountain this player rides (spotOf), null for none */
        tick(slope: number | null) { const was = where(); ride = slope; moved(was); },
        /** for whoever watches from elsewhere: on(slope) to listen, off() afterwards. Their own ride comes first */
        watch: { on(slope: number) { const was = where(); watching = slope; moved(was); }, off() { const was = where(); watching = null; moved(was); } },
        /** the player's own switch, kept on their device */
        set(on: boolean) {
            if (on === wanted) return; wanted = on; w.storage.write(SAVED, { on }); void send();
            const [title, line] = !on ? OFF : where() === null ? LATER : ON; w.say(title, line);
        },
        wanted: () => wanted,
        /** it carries this player's voice now */
        live: () => box() !== NONE,
    };
}
export type Radio = ReturnType<typeof makeRadio>;
