// Small things to do in the hut. Bell, gong, fire, kettle and the dog are pressed and answer for everyone; sticks and mugs are carried,
// their graphs do the cooking and pouring, and this page only passes on how far each one is, so that latecomers see it too.
import type { Store } from "altspacevr-kit/sdk";

export const PRESS = ["Bell", "Gong", "Log", "Globe", "Cuckoo", "Dog", "Kettle"] as const, STICKS = 3, MUGS = 3;
export const EATEN = 4, FRESH_AFTER = 2500, FORGOTTEN = 150_000; // a marshmallow is 0 white, 1 golden, 2 brown, 3 burning, 4 eaten
const REST = 700, TAG = "alp:toy";
export interface ToyWiring {
    store: Pick<Store, "share" | "watch" | "read">;
    isHost(): boolean;
    has(name: string): boolean;
    tell(message: string, value: number): unknown;
    shout(message: object): void;
    on(name: string, event: "click" | "browser-message", run: (detail: unknown) => void): void;
    now?(): number;
}
export const MOST = { Stick: EATEN, Mug: 2 } as const; // a mug is 0 empty, 1 full, 2 full with a marshmallow in it
export const readStage = (raw: unknown, kind: keyof typeof MOST) => { const v = Number(raw); return raw !== null && raw !== undefined && Number.isInteger(v) && v >= 0 && v <= MOST[kind] ? v : 0; };

export async function wireToys(w: ToyWiring) {
    const now = w.now ?? (() => performance.now()), rang = PRESS.map(() => -Infinity);
    const ring = (i: number) => { if (now() - rang[i] < REST) return false; rang[i] = now(); void w.tell(`${PRESS[i]}:hit`, 1); return true; };
    PRESS.forEach((name, i) => { if (w.has(name)) w.on(name, "click", () => { if (ring(i)) w.shout({ tag: TAG, i }); }); });
    const all: [keyof typeof MOST, number][] = [...Array.from({ length: STICKS }, (_, i) => ["Stick", i] as [keyof typeof MOST, number]), ...Array.from({ length: MUGS }, (_, i) => ["Mug", i] as [keyof typeof MOST, number])];
    await Promise.all(all.map(async ([kind, i]) => {
        const name = `${kind}${i}`, path = `alp.${kind.toLowerCase()}.${i}`; if (!w.has(name)) return;
        let clean: ReturnType<typeof setTimeout> | undefined;
        const look = (raw: unknown) => {
            const stage = readStage(raw, kind); void w.tell(`${name}:look`, stage); clearTimeout(clean);
            if (stage) clean = setTimeout(() => { if (w.isHost()) void w.store.share(path, 0, "Hut toys"); }, FORGOTTEN); // left lying: fresh again for the next one
        };
        w.store.watch(path, look);
        w.on(name, "browser-message", detail => {
            const [what, raw] = String(detail).split(":"); if (what !== "stage") return;
            const stage = readStage(raw, kind); void w.store.share(path, stage, "Hut toys");
            if (kind === "Stick" && stage === EATEN) setTimeout(() => { look(0); void w.store.share(path, 0, "Hut toys"); }, FRESH_AFTER); // a new one is put on
        });
        look(await w.store.read(path, "Hut toys"));
    }));
    return { hear(message: Record<string, unknown>) { const i = Number(message.i); if (Number.isInteger(i) && i >= 0 && i < PRESS.length) ring(i); }, TAG };
}
