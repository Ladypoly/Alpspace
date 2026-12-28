// Ground the snow has left: rock at the lava, the decks of the ship, glass roofs, spring meadows. It brakes a board and strikes sparks from it.
// Where it lies comes out of tools/slopes/bare.py, in straight metres. No app calls in here.
import { SLOTS, type P } from "./run.ts";

export interface BareFile { cell: number; boxes: number[][] } // [z, x, how many z, how many x, kind, height], in cells; kind 1 grass and earth, 2 stone, 3 planks, glass and bone
export const GROUND = "alp:ground"; // [slot, what is under that board]: so every screen shows the same sparks
export const SNOW = 0, GRASS = 1, LAKE = 2, STONE = 3, PLANKS = 4; // the graph's words for it (Soft); deep snow, 1.6, is hazard.ts
const WORD = [SNOW, GRASS, STONE, PLANKS], LOW = 1, HIGH = 3.2; // a rider is reported at the hip: so far below and above the ground still counts, a bridge over it does not

export function makeBare(file?: BareFile): (at: P) => number {
    const cells = new Map<number, number[]>(); const key = (z: number, x: number) => z * 4096 + x + 2048;
    for (const b of file?.boxes ?? []) for (let z = b[0]; z < b[0] + b[2]; z++) for (let x = b[1]; x < b[1] + b[3]; x++) cells.set(key(z, x), b);
    return at => {
        const b = file && cells.get(key(Math.floor(at.z / file.cell), Math.floor(at.x / file.cell)));
        return !b || (b[5] !== undefined && (at.y < b[5] - LOW || at.y > b[5] + HIGH)) ? SNOW : WORD[b[4]];
    };
}
// a report is a tenth of a second old when it comes and the answer takes as long again: look as far ahead as the last one lies behind
export const ahead = (at: P, was: P | null): P => {
    if (!was) return at; const d = { x: at.x - was.x, y: at.y - was.y, z: at.z - was.z }; return Math.hypot(d.x, d.y, d.z) > 9 ? at : { x: at.x + d.x, y: at.y + d.y, z: at.z + d.z };
};
export function readGround(m: Record<string, unknown>): { slot: number; under: number } | null {
    const { slot, under } = m; return Number.isInteger(slot) && (slot as number) >= 0 && (slot as number) < SLOTS && typeof under === "number" && under >= 0 && under <= 4 ? { slot: slot as number, under } : null;
}
