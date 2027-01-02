import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { test } from "node:test";
import { joined, makeAccount } from "../src/account.ts";
import { ALL_LESSONS, LESSONS } from "../src/practice.ts";
import { ALL, CARDS, cardIcons, CLIPS, GROUPS, hasLanded, ICONS, labels, LANDABLE, landedIn, look, makeSchool, type Me, nextFor, ONLY_KEYS, ONLY_VR, PAGES, pagesFor, plan, rampLesson, REST, setOf, signFor, sizeFor, stand, width, withLanded } from "../src/school.ts";
import { airName, FRESH, grabName, POSES, type Progress, readProgress, SLED_SPECIALS, SPECIALS, STUNTS, toyFor, type Stick } from "../src/tricks.ts";
import { CONTROLLER, KEYS, type Words } from "../src/words.ts";

const font = readFileSync(new URL("../../Assets/Alpspace/Fonts/Anton SDF.asset", import.meta.url), "utf8"), wide = new Map<number, number>(), letters = new Map<string, number>();
for (const m of font.matchAll(/- m_Index: (\d+)\r?\n\s+m_Metrics:[^]*?m_HorizontalAdvance: ([\d.]+)/g)) wide.set(Number(m[1]), Number(m[2]));
for (const m of font.matchAll(/m_Unicode: (\d+)\r?\n\s+m_GlyphIndex: (\d+)/g)) letters.set(String.fromCodePoint(Number(m[1])), wide.get(Number(m[2]))!);
const EM = .1 / 72, P = plan(), DEVICES = [["controllers", CONTROLLER], ["keys", KEYS]] as const, plain = (t: string) => t.replace(/<[^>]*>/g, " ");
const everything = withLanded([], LANDABLE), me = (part: Partial<Me> = {}): Me => ({ career: 143200, landed: [], body: 0, steady: true, radio: true, ...part });
const PLAYERS = [me({ career: 0 }), me(), me({ career: 1 }), me({ career: 99999 }), me({ career: 1e9, landed: everything }), me({ body: 1 }), me({ body: 2 })];
/** the pieces of a line, from where to where, by the font's own file */
function pieces(text: string, size: number, box: number) {
    const out: { from: number; to: number; words: string }[] = []; let x = 0, scale = 1, now: typeof out[number] | null = null;
    for (const [, tag, letter] of text.matchAll(/<([^>]+)>|([^<])/g)) {
        if (tag) { const v = Number(/=(-?[\d.]+)%/.exec(tag)?.[1]) / 100; if (tag.startsWith("pos")) { now = null; x = v * box; } else if (tag.startsWith("size")) scale = v; else if (tag === "/size") scale = 1; continue; }
        const w = letters.get(letter); assert.ok(w !== undefined, `the font has no ${letter}`); now ??= (out.push({ from: x, to: x, words: "" }), out.at(-1)!); x += w * EM * size * scale; now.to = x; now.words += letter;
    }
    return out;
}
function* views(w: Words) { for (const who of PLAYERS) { yield { at: { page: 0, pick: 0 }, who }; for (const p of pagesFor(w)) for (let i = 0; i < p.tricks.length; i++) yield { at: { page: PAGES.indexOf(p) + 1, pick: i }, who }; } }

test("the widths the board reckons with are the font's own", () => { for (let c = 32; c <= 90; c++) { const l = String.fromCharCode(c), w = letters.get(l); if (w !== undefined) assert.ok(Math.abs(width(l, 1) - w * EM) < 1e-5, l); } });
test("every trick of the game is on the board, under its own name and with its own points", () => {
    const names = ALL.map(t => t.name), ways: Stick[] = ["none", "up", "right", "down", "left"];
    for (const s of [...SPECIALS, ...SLED_SPECIALS, ...STUNTS, ...Object.values(POSES), ...ways.flatMap(w => [toyFor(w, false), toyFor(w, true)])]) assert.equal(ALL.find(t => t.name === s.name)?.points, s.points, s.name);
    for (const w of ways) for (const g of ["board", "skis"] as const) assert.ok(names.includes(grabName(g, w)));
    for (const [spin, flip, roll] of [[360, 0, 0], [-360, 0, 0], [0, 360, 0], [0, -360, 0], [0, 0, 360], [360, 360, 0], [360, -360, 0], [720, -360, 0]]) assert.ok(names.includes(airName(spin, flip, [], undefined, roll)));
    assert.equal(ALL.find(t => t.id === "backflip")!.points, 450); assert.equal(new Set(ALL.map(t => t.id)).size, ALL.length); assert.ok(CLIPS.length < 128);
});
for (const [name, w] of DEVICES) {
    test(`with ${name} nobody reads about the other ones`, () => {
        const mine = w.keys ? ONLY_KEYS : ONLY_VR, other = w.keys ? ONLY_VR : ONLY_KEYS, no = w.keys ? /\b(stick|trigger|grip|lean|arms|controller|hands?)\b|\b(TAP|HOLD) B\b/i : /\b(wasd|shift|space|mouse|backspace)\b/i;
        for (const { at, who } of views(w)) {
            const s = look(w, at, who), icons = [0, 1, 2, 3].map(i => ICONS[Math.floor(s.numbers.icons / 32 ** i) % 32]); for (const i of icons) assert.ok(!other.includes(i), `${s.trick.name}: ${i}`);
            for (const [k, t] of Object.entries(s.texts)) if (!/^(No Hands|Hands Up)$/.test(s.trick.name) || k !== "SchoolName") assert.doesNotMatch(plain(t).replace(/Hands up, all of you/i, ""), no, `${s.trick.name}, ${k}`);
            assert.doesNotMatch(Object.values(s.texts).join(), /undefined|NaN|null/); assert.equal(s.trick.how(w).some(q => mine.includes(q.icon)), icons.some(i => mine.includes(i)));
        }
        assert.equal(pagesFor(w).some(p => p.id === "arms"), !w.keys); for (const l of labels(CONTROLLER, KEYS)) if (l.keys === w.keys) assert.doesNotMatch(l.text, no, l.text); for (const c of cardIcons(w).flat()) assert.ok(!other.includes(ICONS[c]));
    });
    test(`no line runs over its field, with ${name}`, () => {
        for (const { at, who } of views(w)) {
            const s = look(w, at, who); for (const [k, t] of Object.entries(s.texts)) {
                const box = P.texts[k as keyof typeof P.texts]; for (const line of t.split("\n")) { const q = pieces(line, box.size, box.w); q.forEach((p, i) => { assert.ok(p.from >= -.002 && p.to <= box.w + .002, `${s.trick.name}, ${k}: "${p.words}" ${p.from.toFixed(3)} to ${p.to.toFixed(3)} of ${box.w}`); if (i) assert.ok(p.from - q[i - 1].to > .025, `${s.trick.name}, ${k}: "${p.words}" touches "${q[i - 1].words}"`); }); }
                if (k === "SchoolCareer") { const q = pieces(t, box.size, box.w), left = box.x - box.w / 2; assert.ok(left + q[0].to < P.career.from - .03, `${q[0].words} reaches the bar`); assert.ok(left + q[1].from > P.career.to + .03, `${q[1].words} reaches the bar`); }
            }
            const n = s.trick.how(w).length; assert.ok(n >= 1 && n <= 4); stand(n).forEach(x => assert.ok(Math.abs(x) + P.icons.h * .9 < P.caption[2] / 2));
        }
    });
}
test("names stay inside their tiles and can be read from two and a half metres", () => {
    for (const l of labels(CONTROLLER, KEYS)) assert.ok(Math.atan(l.cap / 2.5) * 180 / Math.PI > .65, `${l.text}: ${(l.cap * 100).toFixed(1)} cm`);
    for (const t of Object.values(P.texts)) assert.ok(Math.atan(56 * EM * t.size / 2.5) * 180 / Math.PI > .8); assert.ok(sizeFor(.056) > 0);
});
test("every tab and tile is big enough to hit, and none lies over another", () => {
    const over = (a: readonly number[], b: readonly number[]) => Math.abs(a[0] - b[0]) < (a[2] + b[2]) / 2 - 1e-6 && Math.abs(a[1] - b[1]) < (a[3] + b[3]) / 2 - 1e-6;
    for (const tabs of [P.tabs.vr, P.tabs.keys]) for (const set of P.sets) { const all = [...tabs, ...set, P.caption, P.picture, ...P.steer.keys, P.steer.steady, P.steer.radio]; all.forEach((a, i) => { assert.ok(a[0] - a[2] / 2 > -1.6 && a[0] + a[2] / 2 < 1.6, `${a}`); assert.ok(Math.atan(Math.min(a[2], a[3]) / 4) * 180 / Math.PI > 4.5); all.slice(i + 1).forEach(b => assert.ok(!over(a, b), `${a} over ${b}`)); }); }
    PAGES.forEach((p, i) => assert.equal(P.sets[setOf(i + 1)].length, p.tricks.length, p.id)); assert.equal(P.sets[0].length, CARDS.length);
});
function board(words: Words = CONTROLLER, who = me()) {
    let t = 0; const texts: Record<string, string> = {}, numbers: Record<string, number> = {}, shown: Record<string, boolean> = {}; let calls = 0;
    const s = makeSchool({ say: (n, x) => { texts[n] = x; calls++; }, show: (n, on) => { shown[n] = on; calls++; }, tell: (n, v) => { numbers[n] = v; calls++; }, me: () => who, steer: b => { who = { ...who, body: b }; }, steady: on => { who = { ...who, steady: on }; }, radio: on => { who = { ...who, radio: on }; }, now: () => t }, words);
    return { s, texts, numbers, shown, calls: () => calls, later: (ms: number) => { t += ms; s.tick(); }, me: () => who };
}
test("two presses at most, and the marked tile is always the one in the picture", () => {
    for (const [, w] of DEVICES) pagesFor(w).forEach((p, n) => p.tricks.forEach((t, i) => {
        const b = board(w); assert.ok(b.s.press(`School${w.keys ? "Key" : "Tab"}${n}`)); assert.equal(b.numbers.page, PAGES.indexOf(p) + 1); assert.ok(b.s.press(`SchoolTile${setOf(PAGES.indexOf(p) + 1)}_${i}`));
        assert.equal(b.s.trick().id, t.id); assert.equal(b.numbers.pick, i); assert.equal(b.numbers.clip, CLIPS.indexOf(t.clip)); assert.ok(plain(b.texts.SchoolName).includes(t.name.toUpperCase())); assert.equal(GROUPS.filter(g => g.startsWith("SchoolSet") && b.shown[g]).length, 1); assert.ok(b.shown[`SchoolSet${setOf(PAGES.indexOf(p) + 1)}`]);
    }));
    const b = board(); CARDS.forEach((c, i) => { const q = board(); assert.ok(q.s.press(`SchoolTile0_${i}`)); assert.equal(q.s.trick().id, c.opens); }); assert.equal(b.s.press("SchoolTile1_0"), false, "a tile of another arrangement"); assert.equal(b.s.press("SchoolKey1"), false); assert.equal(b.s.press("Elsewhere"), false);
});
test("the lit tab brings the start back, and so does a minute without a press; nothing is sent twice", () => {
    const b = board(); b.s.press("SchoolTab1"); assert.equal(b.numbers.page, 2); b.s.press("SchoolTab1"); assert.equal(b.numbers.page, 0); b.s.press("SchoolTab4"); b.later(REST - 1); assert.equal(b.numbers.page, 5); b.later(2); assert.equal(b.numbers.page, 0);
    const n = b.calls(); b.s.changed(); b.later(1e6); assert.equal(b.calls(), n); b.s.press("SchoolBody2"); assert.equal(b.numbers.steer, 2); b.s.press("SchoolSteady"); assert.equal(b.numbers.steady, 0);
});
test("the radio has its key for headset and keyboard, says on or off in words, and takes the open trick nowhere", () => {
    for (const [, w] of DEVICES) { const b = board(w); b.s.press(`School${w.keys ? "Key" : "Tab"}2`); const at = { ...b.s.at() }; delete b.numbers.play; assert.ok(b.s.press("SchoolRadio")); assert.equal(b.numbers.radio, 0); assert.equal(b.me().radio, false); b.s.press("SchoolRadio"); assert.equal(b.numbers.radio, 1); assert.deepEqual(b.s.at(), at); assert.equal(b.numbers.play, undefined, "the picture stays at rest"); }
    const l = labels(CONTROLLER, KEYS).filter(q => q.kind === "radio"); assert.deepEqual(l.map(q => [q.text, q.slot, q.keys]), [["RADIO OFF", 0, null], ["RADIO ON", 1, null]]);
});
test("the board follows a headset put on or off", () => {
    const b = board(); b.s.press("SchoolTab5"); assert.equal(b.s.trick().id, "pose-1"); b.s.words(KEYS); assert.equal(b.numbers.page, 0, "no arms on a keyboard"); assert.ok(b.shown.SchoolTabsKeys && !b.shown.SchoolTabsVr && !b.shown.SchoolBody); assert.equal(b.s.press("SchoolBody1"), false);
    b.s.press("SchoolKey5"); assert.equal(PAGES[b.numbers.page - 1].id, "sled"); b.s.words(CONTROLLER); assert.equal(PAGES[b.numbers.page - 1].id, "sled", "the open trick stays"); assert.match(b.texts.SchoolHow, /TRIGGER/);
});
test("what is next: a jump first, then what was never landed, nothing locked, no arms on a keyboard", () => {
    assert.equal(nextFor(CONTROLLER, me({ career: 0 }))!.id, "jump"); let who = me({ career: 10 }); const met: string[] = [];
    for (;;) { const t = nextFor(KEYS, who); if (!t) break; assert.ok((t.unlock ?? 0) <= 10 && !t.id.startsWith("pose") && !met.includes(t.id)); met.push(t.id); who = { ...who, landed: withLanded(who.landed, [t.id]) }; }
    assert.equal(met[0], "right"); assert.equal(met.length, LANDABLE.length - 7 - 9); assert.equal(nextFor(CONTROLLER, me({ career: 2e6, landed: everything })), null);
});
test("locked specials say how far it is, the open ones nothing", () => {
    const s = look(CONTROLLER, { page: 5, pick: 4 }, me()); assert.match(plain(s.texts.SchoolToGo1), /76 800 TO GO.*256 800 TO GO/); assert.equal(plain(s.texts.SchoolToGo0).trim(), ""); assert.equal(s.numbers.shut, 0b11110000); assert.match(s.texts.SchoolWhen, /220 000/); assert.match(plain(s.texts.SchoolCareer), /AVALANCHE IN 76 800/);
});
test("a landing ticks the right tricks", () => {
    const l = (part: object) => ({ spin: 0, flip: 0, roll: 0, quality: 2, grabs: [], did: [], special: "", ...part });
    assert.deepEqual(landedIn(l({ spin: 360 }), "board"), ["right"]); assert.deepEqual(landedIn(l({ spin: -720 }), "skis"), ["left"]); assert.deepEqual(landedIn(l({ flip: -360 }), "board"), ["backflip"]); assert.deepEqual(landedIn(l({ spin: 180, flip: -360 }), "board"), ["rodeo"]); assert.deepEqual(landedIn(l({ spin: 720, flip: 360 }), "board"), ["cork"]);
    assert.deepEqual(landedIn(l({ spin: 180 }), "board"), []); assert.deepEqual(landedIn(l({ flip: 360, quality: 0 }), "board"), [], "a crash"); assert.deepEqual(landedIn(l({ grabs: ["Mute"], did: ["Kickflip", "Eagle"] }), "skis"), ["skis-right", "toy-1", "pose-1"]);
    assert.deepEqual(landedIn(l({ special: "Yeti Roll", flip: 360 }), "board"), ["special-1"]); assert.deepEqual(landedIn(l({ special: "Family Flag", did: ["Superman"] }), "sled"), ["special-10", "stunt-1"]);
});
test("the ramp's lessons for the board's tricks are there", () => { for (const t of ALL) { const id = rampLesson(t.id); if (id) assert.ok(ALL_LESSONS.some(q => q.id === id), id); } for (const q of ALL_LESSONS) for (const g of ["board", "skis"] as const) assert.ok(signFor(q.id, g), `the sign has something for ${q.id}`); assert.equal(rampLesson("special-3"), "fondue-flip"); assert.equal(rampLesson("wheelie"), null); });
test("the places of the check marks in a save never move", () => {
    for (const [i, id] of [[0, "right"], [3, "backflip"], [8, "board-none"], [13, "skis-none"], [18, "toy-1"], [26, "special-1"], [36, "stunt-1"], [38, "wheelie"], [39, "pose-1"], [47, "pose-9"]] as const) assert.equal(LANDABLE[i], id);
    for (const t of LANDABLE) assert.ok(ALL.some(q => q.id === t), t); assert.equal(new Set(LANDABLE).size, LANDABLE.length); assert.ok(JSON.stringify(everything).length < 30);
});
test("an old save loads as it was, and two saves together keep every check mark", () => {
    const old = { career: 5000, race: 240, feats: ["word"], skins: [0, 6] }, a = readProgress(old); assert.deepEqual(a.landed, []); const { landed: _, ...rest } = a; assert.deepEqual({ ...rest, landed: [] }, readProgress({ ...old, landed: "nonsense" }));
    const one = { ...a, landed: [...withLanded([], ["right", "pose-9"])] } as Progress, two = { ...a, landed: [...withLanded([], ["backflip", "stunt-2"])] } as Progress, j = joined(one, two); for (const id of ["right", "pose-9", "backflip", "stunt-2"]) assert.ok(hasLanded(j.landed, id), id); assert.equal(hasLanded(j.landed, "left"), false);
    assert.deepEqual(joined(two, one).landed, j.landed); assert.deepEqual(joined(j, one).landed, j.landed); assert.deepEqual(readProgress(JSON.parse(JSON.stringify(j))).landed, j.landed); assert.deepEqual(readProgress({ landed: [2 ** 29, 7, 9] }).landed, [2 ** 29, 7, 9], "marks of a newer page"); assert.deepEqual(readProgress({ landed: [-1, 2.5, 4] }).landed, [0, 0, 4]); assert.deepEqual(FRESH.landed, []);
    const same = withLanded(j.landed, ["right"]); assert.equal(same, j.landed, "nothing new, nothing to save");
});
test("the account keeps the check marks of two devices", async () => {
    let cloud = JSON.stringify({ career: 9, landed: withLanded([], ["cork"]), later: "kept" }), now = readProgress({ career: 5, landed: withLanded([], ["roll"]) });
    const account = makeAccount({ link: { loadSave: async () => ({ ok: true, value: { data: JSON.parse(cloud), savedAt: 1 } }), save: (slot: string, d: unknown) => { if (slot === "progress") cloud = JSON.stringify(d); }, flushSaves: async () => {} } as never, storage: { read: () => undefined, write() {} }, uid: () => "a", playing: () => now, take: f => { now = f(now); }, finishes: {} });
    await account.start(); await account.push(); for (const p of [now, readProgress(JSON.parse(cloud))]) for (const id of ["cork", "roll"]) assert.ok(hasLanded(p.landed, id), id); assert.equal(JSON.parse(cloud).later, "kept");
});
