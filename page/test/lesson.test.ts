import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { test } from "node:test";
import { ARMS, BODY, lesson, steering, view } from "../src/lesson.ts";
import { button } from "../src/start.ts";
import { airName, grabName, POSES, SPECIALS, toyFor, type Stick } from "../src/tricks.ts";
import { CONTROLLER, KEYS } from "../src/words.ts";

const read = (path: string) => readFileSync(new URL(`../../${path}`, import.meta.url), "utf8");
const places = JSON.parse(read("Assets/Alpspace/Hub/lesson.json")), keys = JSON.parse(read("Assets/Alpspace/Hub/table.json")), build = read("tools/RideBuild.cs");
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
const sizeOf = (what: string) => { const m = new RegExp(`Lesson\\("${what}"[^;]*?, (\\.\\d+)f`).exec(build); assert.ok(m, `${what} in tools/RideBuild.cs`); return Number(m[1]); };
const columns = (() => { const m = /i < 2 \? (\.\d+)f : (\.\d+)f/.exec(build); assert.ok(m, "the size of the lessons in tools/RideBuild.cs"); return [Number(m[1]), Number(m[1]), Number(m[2])]; })();
function fits(text: string, size: number, box: { w: number; h: number }, what: string) {
    const { lines, high } = laid(text, size, box.w); assert.ok(high <= box.h, `${what}: ${high.toFixed(3)} m high, ${box.h} m there`);
    for (const pieces of lines) pieces.forEach(([, to, words], i) => { const most = pieces[i + 1]?.[0] ?? box.w; assert.ok(to <= most - (pieces[i + 1] ? .008 : 0), `${what}: "${words}" ends at ${to.toFixed(3)} m, ${most.toFixed(3)} m there`); });
}
const plain = (t: string) => t.replace(/<[^>]*>/g, " ");

for (const [name, words] of [["controllers", CONTROLLER], ["keys", KEYS]] as const) {
    test(`every trick of the game is on the board, with ${name}`, () => {
        const all = plain(lesson(words).join("\n")), ways: Stick[] = ["none", "up", "right", "down", "left"];
        for (const s of SPECIALS) { assert.ok(all.includes(s.name), s.name); assert.ok(all.includes(s.line), s.line); }
        for (const w of ways) for (const t of [grabName("board", w), grabName("skis", w), toyFor(w, false).name, toyFor(w, true).name]) assert.ok(all.includes(t), t);
        for (const [id, p] of Object.entries(POSES)) { assert.ok(all.includes(p.name), p.name); assert.ok(ARMS[Number(id)], `how to do ${p.name}`); }
        for (const [spin, flip, roll] of [[360, 0, 0], [-360, 0, 0], [0, 360, 0], [0, -360, 0], [0, 0, 360], [360, 360, 0], [360, -360, 0], [720, 360, 0], [720, -360, 0]]) assert.ok(all.includes(airName(spin, flip, [], undefined, roll)));
        for (const w of [...(words.keys ? Object.values(words.way) : [words.stick]), words.jump, words.boost, words.grip, words.leave]) assert.ok(all.includes(w), w); assert.doesNotMatch(all, /undefined|NaN/);
    });
    test(`the words fit the board, with ${name}, and can be read from two and a half metres`, () => {
        lesson(words).forEach((t, i) => fits(t, columns[i], places[`text${i}`], `column ${i}`));
        for (const flat of [false, true]) for (let b = 0; b < BODY.length; b++) fits(steering(words, b, flat), sizeOf("AL_LessonHow"), places.how, `how ${b}`);
        for (const on of [true, false]) fits(view(on), sizeOf("AL_LessonView"), places.view, "view");
        const seen = Math.atan(CAP * EM * columns[2] * .84 / 2.5) * 180 / Math.PI; assert.ok(seen > .4, `the smallest capitals are ${seen.toFixed(2)} degrees high`);
    });
}
test("the keys on the board can be hit from two and a half metres, and the line over RIDE fits", () => {
    for (const k of ["body0", "body1", "body2", "steady"]) assert.ok(Math.atan(Math.min(places[k].w, places[k].h) / 2.5) * 180 / Math.PI > 3);
    const named = (text: string, size: number, box: { w: number; h: number }) => { assert.ok(build.includes(JSON.stringify(text)), text); fits(text, size, box, text); };
    for (const [i, text] of ["RACE", "TRICKS", "JUST\nRIDE"].entries()) named(text, .62, keys[`mode${i}`]); named("RIDE", 1.5, keys.ride); for (const [i, text] of [...BODY, "STEADY\nVIEW"].entries()) named(text, .62, i < 3 ? places[`body${i}`] : places.steady); named("STEER\nWITH", .62, places.steer);
    const own = { mode: 0, course: 0 }; for (const line of ["Stand in front of the table", "All boards are out. One is back soon", plain(button({ dock: null, held: null, line: false, aboard: false, away: true, mine: own })).trim()]) assert.ok(laid(line, .225, keys.call.w).lines[0][0][1] <= keys.call.w, line);
});
