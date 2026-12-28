// What is chosen at the table with the mountains: mode, mountain and power-ups, one choice for the whole room. Whoever stands in front of the table sets it, everyone's
// table shows it. A trip that has begun keeps its own: a rider sees the newest choice when they are back at the hut. No app calls in here.
import type { DeviceStorage, Store } from "altspacevr-kit/sdk";

export const PATH = "alp.table", OWN = "alpspace.table.v1", ECHO = 1500; // ECHO: how long older news from the room gives way to a key just pressed
export interface Choice { mode: 0 | 1 | 2; course: number; items: boolean }
export interface TableWiring {
    store: Pick<Store, "share" | "watch" | "read">;
    storage: Pick<DeviceStorage, "read" | "write">;
    courses: readonly { free?: boolean }[]; // the free ride is never on the table
    first: Choice; // for whoever has never chosen anything
    isHost(): boolean;
    now?(): number;
}
// any player can write anything there, and so can a page of another version
export function readChoice(raw: unknown, courses: readonly { free?: boolean }[]): Choice | null {
    const { mode, course, items } = (typeof raw === "object" && raw ? raw : {}) as Record<string, unknown>;
    if ((mode !== 0 && mode !== 1 && mode !== 2) || typeof items !== "boolean" || !Number.isInteger(course)) return null;
    const to = courses[course as number]; return to && !to.free ? { mode, course: course as number, items } : null;
}
export const alike = (a: Choice, b: Choice) => a.mode === b.mode && a.course === b.course && a.items === b.items;

export async function wireTable(w: TableWiring) {
    const now = w.now ?? (() => performance.now());
    let shown = readChoice(w.storage.read(OWN), w.courses) ?? w.first, room: Choice | null = null, pressed: { is: Choice; at: number } | null = null;
    const hear = (raw: unknown) => { const c = readChoice(raw, w.courses); if (!c) return; room = c; if (pressed && alike(c, pressed.is)) pressed = null; };
    w.store.watch(PATH, hear); hear(await w.store.read(PATH, "Table")); if (room) shown = room;
    const share = () => void w.store.share(PATH, { ...shown }, "Table");
    return {
        now: () => shown,
        /** a key pressed by this player */
        choose(change: Partial<Choice>) { shown = { ...shown, ...change }; pressed = { is: shown, at: now() }; room = shown; w.storage.write(OWN, shown); share(); },
        /** the room's choice, if it is another one than shown here. free: this player is at the hut and not on the way */
        tick(free: boolean): Choice | null {
            if (!room && w.isHost()) { room = shown; share(); } // nobody has chosen yet: everyone starts with the host's
            if (pressed && now() - pressed.at > ECHO) pressed = null;
            if (!free || !room || pressed || alike(room, shown)) return null;
            return shown = room;
        },
    };
}
export type Table = Awaited<ReturnType<typeof wireTable>>;
