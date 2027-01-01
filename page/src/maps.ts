// The hut and each slope are bundles of their own, with their baked light inside. They are loaded when a player needs them and
// gone from memory when not: the slope stays while its rider is on the mountain, the hut goes once the crest hides it.
import files from "../../Assets/Alpspace/bundles.json" with { type: "json" };
import type { SpecialKey } from "./tricks.ts";

export interface Place { load(): Promise<boolean>; drop(): void; ready(): boolean; progress(): number }
type Files = { host: string; hut: string; slope: string; ember: string; thaw: string; city: string; rails: string; wave: string; abyss: string; fair: string; dragon: string; moon: string } & Partial<Record<SpecialKey, string>>;
interface Tag { setAttribute(name: string, value: string): void; getAttribute(name: string): string | null; remove(): void }
export interface Yard { make(): Tag; add(tag: Tag): void; there(marker: string): Promise<boolean>; forget(names: string[]): void; ended(tag: Tag): boolean; progress(tag: Tag): number; wait(ms: number): Promise<void>; warn(text: string): void }

const TRIES = 3, STEP = 100, PATIENCE = 240_000, GRACE = 5_000, THERE = 4_000 /* an answer of the app */; // the slope is 100 MB: four minutes lets a 4 Mbit/s line finish
type Part = { componentType: unknown; isLoaded?: boolean; On?(event: string, then: (e: { detail?: { progress?: number } }) => void): void };
const partsOf = (tag: Tag) => {
    const { objects } = BS.Scene.GetInstance() as unknown as { objects: Record<string, { meta?: { el?: unknown }; components: Record<string, Part> }> };
    return Object.values(Object.values(objects).find(o => o.meta?.el === tag)?.components ?? {});
};
const kinds = () => (BS as unknown as { CT: { KitItem: unknown; AssetBundle: unknown } }).CT;
const far = new WeakMap<Tag, { part: Part; at: number }>();
const page: Yard = {
    make: () => document.createElement("bs-snippet"),
    add: tag => void document.body.appendChild(tag as unknown as Node),
    there: async marker => !!await (BS.Scene.GetInstance() as { Find(name: string): Promise<unknown> }).Find(marker),
    // the SDK keeps unloaded objects in its list and finds those first when the same bundle comes back
    forget(names) { const { objects } = BS.Scene.GetInstance() as unknown as { objects: Record<string, { name?: string }> }; for (const id of Object.keys(objects)) if (names.includes(objects[id]?.name ?? "")) delete objects[id]; },
    ended: tag => partsOf(tag).some(c => c.componentType === kinds().KitItem && c.isLoaded),
    progress(tag) { // the bundle's own component tells how much has come down
        const part = far.has(tag) ? null : partsOf(tag).find(c => c.componentType === kinds().AssetBundle);
        if (part) { const it = { part, at: 0 }; far.set(tag, it); part.On?.("progress", e => { it.at = Math.max(it.at, Number(e.detail?.progress) || 0); }); }
        return far.get(tag)?.at ?? 0;
    },
    wait: ms => new Promise(done => setTimeout(done, ms)),
    warn: text => console.warn(text),
};

// In the editor tools/bundle_server.py hands the files out; players get them from the host the world names.
export const addressOf = (file: string, host: string, local: string | null) => (file ? (local ?? host) + file : "");

// marker: an object inside the bundle. The SDK says "mounted" as soon as the download starts, and its item says "loaded" for a file
// that failed too: so once the item has ended, the marker decides.
export function place(name: string, asset: string, marker: string, yard: Yard = page, parts: string[] = []): Place {
    let tag: Tag | null = null, loading: Promise<boolean> | null = null, up = !asset, come = 0, turn = 0 /* one more with every drop: what was on its way until then is none of ours any more */; // no file named: it stands in the scene already
    const mount = async () => {
        const my = turn; for (let i = 0; i < TRIES; i++) {
            const mine = yard.make(); tag = mine;
            for (const [k, v] of [["name", name], ["title", name], ["asset", asset], ["position", "0 0 0"]]) mine.setAttribute(k, v);
            yard.add(mine); let late = 0, slow = true;
            for (let t = 0; t < PATIENCE; t += STEP) {
                await yard.wait(STEP);
                if (my !== turn) return false; // dropped while it was on its way
                come = Math.max(come, Math.min(1, yard.progress(mine)));
                const state = mine.getAttribute("data-bs-state");
                if (state === "mounted" && yard.ended(mine)) { const here = await Promise.race([yard.there(marker).catch(() => false), yard.wait(THERE).then(() => null)]); if (my !== turn) return false; if (here) { up = true; return true; } if ((late += here === null ? THERE : STEP) > GRACE) { slow = false; break; } }
                if (state === "failed") { slow = false; break; }
            }
            mine.remove(); tag = null; yard.warn(`${name} did not load, try ${i + 1} of ${TRIES}`);
            if (slow) return false; // starting a slow download over would only make it longer
            await yard.wait(800 * (i + 1)); if (my !== turn) return false;
        }
        return false;
    };
    return {
        ready: () => up,
        progress: () => (up ? 1 : come),
        load() { if (up) return Promise.resolve(true); if (loading) return loading; come = 0; const on: Promise<boolean> = mount().catch(e => { yard.warn(`${name} did not load: ${e}`); return false; }).finally(() => { if (loading === on) loading = null; }); return loading = on; },
        drop() { if (!asset) return; turn++; loading = null; if (!tag) return; tag.remove(); tag = null; up = false; yard.forget([marker, ...parts]); },
    };
}
export function makeMaps() {
    const { host, hut, slope, ember, thaw, city, rails, wave, abyss, fair, dragon, moon } = files as Files;
    const local = location.hostname === "localhost" ? "http://localhost:42170/" : null;
    return { hut: place("alpspace-hut", addressOf(hut, host, local), "AL_HutHere"), village: place("alpspace-village", addressOf(slope, host, local), "AL_SlopeHere"), ember: place("alpspace-ember", addressOf(ember, host, local), "AL_EmberHere"), thaw: place("alpspace-thaw", addressOf(thaw, host, local), "AL_ThawHere", page, ["AL_OutOfSight"]), city: place("alpspace-city", addressOf(city, host, local), "AL_CityHere"), rails: place("alpspace-rails", addressOf(rails, host, local), "AL_RailsHere"), wave: place("alpspace-wave", addressOf(wave, host, local), "AL_WaveHere"), abyss: place("alpspace-abyss", addressOf(abyss, host, local), "AL_AbyssHere"), fair: place("alpspace-fair", addressOf(fair, host, local), "AL_FairHere"), dragon: place("alpspace-dragon", addressOf(dragon, host, local), "AL_DragonHere"), moon: place("alpspace-moon", addressOf(moon, host, local), "AL_MoonHere") };
}
const MARKS: Record<SpecialKey, string> = { galaxy: "AL_GalaxyHere", aurora: "AL_AuroraHere", yeti: "AL_YetiHere", bell: "AL_GreatBellHere" };
/** The special boards, a small file each (special.ts). Without a file there is no entry. */
export function specialPlaces(from: Files = files as Files, local = location.hostname === "localhost" ? "http://localhost:42170/" : null, yard: Yard = page): Partial<Record<string, Place>> {
    return Object.fromEntries((Object.keys(MARKS) as SpecialKey[]).flatMap(k => { const file = from[k]; return file ? [[k, place(`alpspace-${k}`, addressOf(file, from.host, local), MARKS[k], yard)]] : []; }));
}
export type Maps = ReturnType<typeof makeMaps>;
