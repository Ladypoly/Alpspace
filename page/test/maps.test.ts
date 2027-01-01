import assert from "node:assert/strict";
import { test } from "node:test";
import { addressOf, place, type Yard } from "../src/maps.ts";

// a yard whose tags answer with the states given, one list per try, and never wait for real
function yard(...tries: string[][]) {
    let here = true, busy = 0;
    const tags: { gone: boolean; at: Record<string, string> }[] = []; const warnings: string[] = [], forgotten: string[] = [];
    const it: Yard = {
        make() { const states = [...(tries[tags.length] ?? ["loading"])]; const tag = { gone: false, at: {} as Record<string, string> }; tags.push(tag);
            return { setAttribute(k, v) { tag.at[k] = v; }, getAttribute: () => (states.length > 1 ? states.shift()! : states[0]), remove() { tag.gone = true; } }; },
        add() {}, forget: names => void forgotten.push(...names), there: async () => here && !busy, ended: () => (busy > 0 ? !--busy : true), progress: () => (busy ? 1 - busy / 1000 : 1), wait: () => new Promise(done => setImmediate(done)), warn: text => void warnings.push(text),
    };
    return { it, tags, warnings, forgotten, empty: () => { here = false; }, download: (steps: number) => { busy = steps; } };
}
test("a place loads once however often it is asked for, and goes when dropped", async () => {
    const y = yard(["loading", "loading", "mounted"]), p = place("hut", "https://x/hut.bee", "M", y.it);
    assert.equal(p.ready(), false);
    assert.deepEqual(await Promise.all([p.load(), p.load()]), [true, true]);
    assert.equal(y.tags.length, 1); assert.equal(y.tags[0].at.asset, "https://x/hut.bee"); assert.equal(p.ready(), true);
    p.drop(); assert.equal(y.tags[0].gone, true); assert.equal(p.ready(), false);
});
test("a failed load is tried again, three times at most", async () => {
    const ok = yard(["failed"], ["loading", "mounted"]); assert.equal(await place("s", "a.bee", "M", ok.it).load(), true); assert.equal(ok.tags.length, 2); assert.equal(ok.tags[0].gone, true);
    const bad = yard(["failed"], ["failed"], ["failed"]); assert.equal(await place("s", "a.bee", "M", bad.it).load(), false); assert.equal(bad.warnings.length, 3);
});
test("a dropped place is forgotten with its parts, so the next load finds the new ones", async () => {
    const y = yard(["mounted"], ["mounted"]), p = place("s", "a.bee", "M", y.it, ["Far"]); await p.load(); assert.deepEqual(y.forgotten, []);
    p.drop(); assert.deepEqual(y.forgotten, ["M", "Far"]); assert.equal(await p.load(), true); assert.equal(y.tags.length, 2);
});
test("dropped while on its way, it never counts as loaded", async () => {
    const y = yard(["loading"]), p = place("s", "a.bee", "M", y.it), on = p.load(); p.drop(); assert.equal(await on, false); assert.equal(p.ready(), false);
});
test("a download that never ends is given up once, not started over", async () => {
    const y = yard(["loading"]); assert.equal(await place("s", "a.bee", "M", y.it).load(), false); assert.equal(y.tags.length, 1); assert.equal(y.tags[0].gone, true);
});
test("mounted while the download still runs is waited for, not cancelled", async () => {
    const y = yard(["loading", "mounted"]); y.download(900); assert.equal(await place("s", "a.bee", "M", y.it).load(), true); assert.equal(y.tags.length, 1); assert.equal(y.warnings.length, 0);
});
test("mounted without its marker is a failed load", async () => {
    const y = yard(["mounted"], ["mounted"], ["mounted"]); y.empty(); assert.equal(await place("s", "a.bee", "M", y.it).load(), false); assert.equal(y.warnings.length, 3);
});
test("with no file named the place stands in the scene and never leaves", async () => {
    const y = yard(), p = place("s", "", "M", y.it); assert.equal(p.ready(), true); assert.equal(await p.load(), true); p.drop(); assert.equal(p.ready(), true); assert.equal(y.tags.length, 0);
});
test("files come from beside the page in the editor and from the host for players", () => {
    assert.equal(addressOf("a.bee", "https://h/", "http://localhost:42170/"), "http://localhost:42170/a.bee");
    assert.equal(addressOf("a.bee", "https://h/", null), "https://h/a.bee"); assert.equal(addressOf("", "https://h/", null), "");
});
// --- nothing in here may hang: whoever waits for a place sits in a gondola ---
const soon = async <T,>(job: Promise<T>, turns = 4000) => { let got: { v: T } | null = null; void job.then(v => { got = { v }; }); for (let i = 0; i < turns && !got; i++) await new Promise(d => setImmediate(d)); return got as { v: T } | null; };
test("the app never says whether a place stands: that try is over at some point", async () => {
    const y = yard(["mounted"], ["mounted"], ["mounted"]); y.it.there = () => new Promise(() => {}); const got = await soon(place("hut", "a.bee", "M", y.it).load()); assert.deepEqual(got, { v: false });
});
test("dropped while it was on its way, it comes anew when it is asked for again", async () => {
    const y = yard(["loading"], ["loading", "mounted"]), p = place("hut", "a.bee", "M", y.it), first = p.load(); await new Promise(d => setImmediate(d)); p.drop(); const again = p.load(); assert.equal(await first, false); assert.equal(await again, true); assert.equal(p.ready(), true); assert.equal(y.tags.length, 2); assert.equal(y.tags[1].gone, false);
});
test("dropped between two tries it stays away", async () => {
    const y = yard(["failed"], ["mounted"]), slow = y.it.wait; let dropped = false; const p = place("s", "a.bee", "M", { ...y.it, wait: async ms => { if (ms >= 800 && !dropped) { dropped = true; p.drop(); } await slow(ms); } }); assert.equal(await p.load(), false); assert.equal(y.tags.length, 1); assert.equal(p.ready(), false);
});
test("an old try that hears late takes nothing away from the new one", async () => {
    const y = yard(["mounted"], ["loading", "mounted"]); let say = (_: boolean) => {}, old = true; const there = y.it.there, slow = y.it.wait; y.it.there = m => (old ? new Promise(d => { say = d; }) : there(m)); y.it.wait = ms => (ms >= 1000 ? new Promise(() => {}) : slow(ms));
    const p = place("s", "a.bee", "M", y.it), first = p.load(); for (let i = 0; i < 4; i++) await new Promise(d => setImmediate(d)); p.drop(); old = false; const again = p.load(); say(false); assert.equal(await first, false); assert.equal(await again, true); assert.equal(y.tags[1].gone, false); assert.equal(p.ready(), true);
});
test("adding it to the page fails: a failed load, no open end", async () => {
    const y = yard(); y.it.make = () => { throw new Error("no page"); }; assert.equal(await place("s", "a.bee", "M", y.it).load().catch(() => "thrown"), false);
});
