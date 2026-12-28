// The winners' podium on the terrace: where to stand, name boards, and confetti that everyone sees.
//   const podium = makePodium(world, link);               once; main.ts does it and can hand it to the game
//   podium.spot(2)                                        where the second lands: { x, y, z, yaw }, seen from the hut, for world.teleport(at, yaw); null from the seventh on, there are six steps
//   podium.show(["Anna", "Ben"])                          names from first to sixth, with confetti, for the whole room; one page is enough, and the same names twice do no harm
//   podium.show([])                                       takes them down again (it also happens by itself)
import type { Store } from "altspacevr-kit/sdk";
import layout from "../../Assets/Alpspace/Hub/hub_layout.json" with { type: "json" };
import type { World } from "./scene.ts";

export const PLACES = 6, STAYS = 75_000, PARTY = 9000;
const PATH = "alp.podium", BLANK = ["1ST", "2ND", "3RD", "", "", ""];
export interface Spot { x: number; y: number; z: number; yaw: number }
export interface PodiumLink {
    store: Pick<Store, "share" | "watch" | "read">;
    tell(message: string, value: number): unknown; // to the graphs
    isHost(): boolean;
    known(): string[]; // names of the players in the room: only those are ever shown, so nobody can send words of their own
}
export const tidy = (name: string) => name.replace(/[<>]/g, "").trim().slice(0, 16);
export function readNames(raw: unknown): { names: string[]; n: number } | null {
    const r = raw as { names?: unknown; n?: unknown } | null; if (!r || typeof r !== "object" || !Number.isInteger(r.n)) return null;
    const list = typeof r.names === "string" && r.names ? r.names.split("\n") : []; return { names: list.slice(0, PLACES).map(tidy), n: r.n as number };
}
const places: Spot[] = layout.podium.map(p => ({ x: p.position[0], y: p.position[1] + .03, z: p.position[2], yaw: Math.round(Math.atan2(p.forward[0], p.forward[2]) * 180 / Math.PI) }));

export function makePodium(world: Pick<World, "say">, link?: PodiumLink) {
    let n = 0, standing = "", down: ReturnType<typeof setTimeout> | undefined, calm: typeof down;
    function draw(names: readonly string[], cheer: boolean) {
        for (let i = 0; i < PLACES; i++) world.say(`PodiumName${i + 1}`, names[i] || (names.length ? "" : BLANK[i]));
        if (cheer && names.length) { void link?.tell("Podium:cheer", 1); clearTimeout(calm); calm = setTimeout(() => void link?.tell("Podium:cheer", 0), PARTY); }
    }
    function take(raw: unknown, live: boolean) {
        const r = readNames(raw); if (!r || r.n === n) return;
        const same = r.names.join("\n") === standing; n = r.n; standing = r.names.join("\n"); const here = new Set(link?.known().map(tidy)); draw(r.names.map(q => (!q ? "" : here.has(q) ? q : "A rider")), live && !same);
        clearTimeout(down); if (r.names.length) down = setTimeout(() => { if (!link || link.isHost()) show([]); else { standing = ""; draw([], false); } }, STAYS);
    }
    function show(names: readonly string[]) {
        const list = names.slice(0, PLACES).map(tidy); while (list.length && !list[list.length - 1]) list.pop();
        if (list.length && list.join("\n") === standing) return;
        const record = { names: list.join("\n"), n: n + 1 + Math.floor(Math.random() * 1000) }; // never the same number twice in a row
        take(record, true); void link?.store.share(PATH, record, "Podium");
    }
    draw([], false);
    if (link) { link.store.watch(PATH, take); void link.store.read(PATH, "Podium").then(raw => take(raw, false)); }
    return {
        spot(place: number): Spot | null { const p = places[Math.round(place) - 1]; return p ? { ...p } : null; },
        show,
    };
}
export type Podium = ReturnType<typeof makePodium>;
