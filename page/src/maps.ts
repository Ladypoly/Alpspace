// The hut and each slope are bundles of their own, with their baked light inside. They are loaded when a player needs them and
// gone from memory when not: the slope stays while its rider is on the mountain, the hut goes once the crest hides it.
import files from "../../Assets/Alpspace/bundles.json" with { type: "json" };

export interface Place { load(): Promise<boolean>; drop(): void; ready(): boolean }
type Files = { host: string; hut: string; slope: string };
interface Tag { setAttribute(name: string, value: string): void; getAttribute(name: string): string | null; remove(): void }
export interface Yard { make(): Tag; add(tag: Tag): void; there(marker: string): Promise<boolean>; ended(tag: Tag): boolean; wait(ms: number): Promise<void>; warn(text: string): void }

const TRIES = 3, STEP = 100, PATIENCE = 240_000, GRACE = 5_000; // the slope is 100 MB: four minutes lets a 4 Mbit/s line finish
const page: Yard = {
    make: () => document.createElement("bs-snippet"),
    add: tag => void document.body.appendChild(tag as unknown as Node),
    there: async marker => !!await (BS.Scene.GetInstance() as { Find(name: string): Promise<unknown> }).Find(marker),
    ended: tag => {
        const { objects } = BS.Scene.GetInstance() as unknown as { objects: Record<string, { meta?: { el?: unknown }; components: Record<string, { componentType: unknown; isLoaded?: boolean }> }> };
        const own = Object.values(objects).find(o => o.meta?.el === tag), kind = (BS as unknown as { CT: { KitItem: unknown } }).CT.KitItem;
        return !!own && Object.values(own.components).some(c => c.componentType === kind && c.isLoaded);
    },
    wait: ms => new Promise(done => setTimeout(done, ms)),
    warn: text => console.warn(text),
};

// In the editor tools/bundle_server.py hands the files out; players get them from the host the world names.
export const addressOf = (file: string, host: string, local: string | null) => (file ? (local ?? host) + file : "");

// marker: an object inside the bundle. The SDK says "mounted" as soon as the download starts, and its item says "loaded" for a file
// that failed too: so once the item has ended, the marker decides.
export function place(name: string, asset: string, marker: string, yard: Yard = page): Place {
    let tag: Tag | null = null, loading: Promise<boolean> | null = null, up = !asset; // no file named: it stands in the scene already
    const mount = async () => {
        for (let i = 0; i < TRIES; i++) {
            const mine = yard.make(); tag = mine;
            for (const [k, v] of [["name", name], ["title", name], ["asset", asset], ["position", "0 0 0"]]) mine.setAttribute(k, v);
            yard.add(mine); let late = 0, slow = true;
            for (let t = 0; t < PATIENCE; t += STEP) {
                await yard.wait(STEP);
                if (tag !== mine) return false; // dropped while it was on its way
                const state = mine.getAttribute("data-bs-state");
                if (state === "mounted" && yard.ended(mine)) { if (await yard.there(marker)) { if (tag !== mine) return false; up = true; return true; } if ((late += STEP) > GRACE) { slow = false; break; } }
                if (state === "failed") { slow = false; break; }
            }
            mine.remove(); tag = null; yard.warn(`${name} did not load, try ${i + 1} of ${TRIES}`);
            if (slow) return false; // starting a slow download over would only make it longer
            await yard.wait(800 * (i + 1));
        }
        return false;
    };
    return {
        ready: () => up,
        load() { if (up) return Promise.resolve(true); return loading ??= mount().finally(() => { loading = null; }); },
        drop() { if (!asset || !tag) return; tag.remove(); tag = null; up = false; },
    };
}
export function makeMaps() {
    const { host, hut, slope } = files as Files;
    const local = location.hostname === "localhost" ? "http://localhost:42170/" : null;
    return { hut: place("alpspace-hut", addressOf(hut, host, local), "AL_HutHere"), slope: place("alpspace-village", addressOf(slope, host, local), "AL_SlopeHere") };
}
export type Maps = ReturnType<typeof makeMaps>;
