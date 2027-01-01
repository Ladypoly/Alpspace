import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { test } from "node:test";
import { button } from "../src/start.ts";

const read = (path: string) => readFileSync(new URL(`../../${path}`, import.meta.url), "utf8");
const keys = JSON.parse(read("Assets/Alpspace/Hub/table.json")), build = read("tools/RideBuild.cs");
// the letters as they are drawn: how far each one goes, of 72, from the font's own file
const font = read("Assets/Alpspace/Fonts/Anton SDF.asset"), wide = new Map<number, number>(), letters = new Map<string, number>();
for (const m of font.matchAll(/- m_Index: (\d+)\n\s+m_Metrics:[^]*?m_HorizontalAdvance: ([\d.]+)/g)) wide.set(Number(m[1]), Number(m[2]));
for (const m of font.matchAll(/m_Unicode: (\d+)\n\s+m_GlyphIndex: (\d+)/g)) letters.set(String.fromCodePoint(Number(m[1])), wide.get(Number(m[2]))!);
const LINE = 105.64453, UP = 81.94922, DOWN = 23.695312, CAP = 56, EM = .1 / 72; // metres for a size of 1
/** every line as pieces from where to where, and how high all of it is, in metres */
function laid(text: string, size: number, box: number) {
    let scale = 1, gap = LINE; const lines = text.split("\n").map(line => {
        const pieces: [number, number, string][] = []; let x = 0, from = 0, words = "";
        const end = () => { if (words.trim()) pieces.push([from, x, words]); words = ""; };
        for (const [, tag, letter] of line.matchAll(/<([^>]+)>|([^<])/g)) {
            if (letter) { const w = letters.get(letter); assert.ok(w !== undefined, `the font has no ${letter}`); x += w * EM * size * scale; words += letter; continue; }
            const v = Number(/=([\d.]+)%/.exec(tag)?.[1]) / 100;
            if (tag.startsWith("size")) scale = v; else if (tag === "/size") scale = 1; else if (tag.startsWith("line-height")) gap = LINE * v; else if (tag.startsWith("pos")) { end(); x = from = box * v; } else assert.match(tag, /^\/?color/);
        }
        end(); return pieces;
    });
    return { lines, high: (UP * Number(/^(?:<line-height[^>]*>)?<size=([\d.]+)%>/.exec(text)?.[1] ?? 100) / 100 + DOWN + gap * (lines.length - 1)) * EM * size };
}
function fits(text: string, size: number, box: { w: number; h: number }, what: string) {
    const { lines, high } = laid(text, size, box.w); assert.ok(high <= box.h, `${what}: ${high.toFixed(3)} m high, ${box.h} m there`);
    for (const pieces of lines) pieces.forEach(([, to, words], i) => { const most = pieces[i + 1]?.[0] ?? box.w; assert.ok(to <= most - (pieces[i + 1] ? .008 : 0), `${what}: "${words}" ends at ${to.toFixed(3)} m, ${most.toFixed(3)} m there`); });
}
const plain = (t: string) => t.replace(/<[^>]*>/g, " ");

test("the words on the table's keys and the line over RIDE fit", () => {
    const named = (text: string, size: number, box: { w: number; h: number }) => { assert.ok(build.includes(JSON.stringify(text)), text); fits(text, size, box, text); };
    for (const [i, text] of ["RACE", "TRICKS", "JUST\nRIDE"].entries()) named(text, .62, keys[`mode${i}`]); named("RIDE", 1.5, keys.ride);
    const own = { mode: 0, course: 0 }; for (const line of ["Stand in front of the table", "All boards are out. One is back soon", plain(button({ dock: null, held: null, line: false, aboard: false, away: true, mine: own })).trim()]) assert.ok(laid(line, .225, keys.call.w).lines[0][0][1] <= keys.call.w, line);
});
