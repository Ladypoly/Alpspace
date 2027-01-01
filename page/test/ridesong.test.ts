import assert from "node:assert/strict";
import { test } from "node:test";
import { type Deck, makeRideSong, PAUSE, pick, type Riding } from "../src/ridesong.ts";
import { between, CYCLE, wrap } from "../src/together.ts";

const songs = [{ title: "a", file: "a.mp3", seconds: 30, mode: 0 }, { title: "b", file: "b.mp3", seconds: 40, mode: 0 }, { title: "c", file: "c.mp3", seconds: 50, mode: 0 }, { title: "t", file: "t.mp3", seconds: 50, mode: 1 }];
// pages, each with the deck's graph as tools/HutPlay.cs builds it, in small: loads for a while, is stopped at its first sound, goes on at the moment, then closes the gap
function room(loads: number[], { off = loads.map(() => 0), broken = -1 } = {}) {
    let t = 0; const real = () => wrap(t + CYCLE - 30_000);
    const all = loads.map((_, i) => {
        const room = () => wrap(real() + off[i]), g = { armed: 0, held: false, at: -1, pos: 0, plays: false, starts: Infinity, pitch: 1, open: 0, miss: 0, url: "", urls: [] as string[] };
        const deck: Deck = { start: async url => { g.url = url; g.urls.push(url); g.pos = 0; g.starts = t + loads[i]; }, stop: async () => { g.plays = false; g.starts = Infinity; }, state: async () => (i === broken ? "failed" : g.plays || g.held ? "playing" : "loading"), fade: async () => {}, volume: () => {} }, warned: string[] = [];
        const s = makeRideSong({ deck: Promise.resolve(deck), songs, clock: { until: at => between(room(), at) }, volume: () => .5, warn: x => warned.push(x), tell: (m, v) => { if (m === "RideDeck:hold") { g.armed = v; g.held = false; g.at = -1; g.open = 0; g.pitch = 1; } if (m === "RideDeck:at") g.at = v; } });
        const step = (dt: number) => {
            if (t >= g.starts && i !== broken) { g.starts = Infinity; g.plays = true; } if (g.plays) g.pos += dt * g.pitch / 1000; if (!g.armed) return; const due = g.at < 0 ? -99 : between(g.at * 1000, room()) / 1000;
            if (g.armed === 1) { if (g.plays && g.pos > 0) { g.plays = false; g.held = true; g.armed = 2; } return; }
            if (g.held && due > g.pos - .008) { g.held = false; g.plays = true; } if (g.held || !g.plays) return; g.miss = due - g.pos; if (g.miss > (g.pitch === 3 ? .02 : .25)) { g.open = 0; g.pitch = 3; } else { g.pitch = Math.abs(g.miss) < .012 ? 1 : g.miss > 0 ? 1.005 : .995; g.open = Math.min(1, g.open + dt / (due < 3 ? 50 : 1000)); }
        };
        return { s, g, step, warned };
    });
    const now: Riding = { trip: { id: "g.x.1", mode: 0 }, phase: "boarding", at: null, gliding: false };
    return { all, now, real, run: async (ms: number) => { for (const end = t + ms; t < end;) { t += 14; all.forEach(p => p.step(14)); if (t % 196 === 0) { all.forEach(p => p.s.tick(now)); await new Promise(d => setImmediate(d)); } } } };
}
test("one song for the group, silent until GO, then for everybody at the same place; the next one, too, and a slow one catches up unheard", async () => {
    const loads = [300, 2500, 24_000], r = room(loads, { off: [0, 8, -8] }); await r.run(9000); assert.equal(new Set(r.all.map(p => p.g.urls.join())).size, 1); assert.ok(r.all.every(p => p.g.open === 0) && r.all[0].g.held);
    r.now.phase = "count"; await r.run(2000); assert.ok(r.all[0].s.coming() && !r.all[0].s.on(), "the hut's song plays on"); r.now.gliding = true; r.now.at = wrap(r.real() + 6500); const go = r.now.at; await r.run(6400); assert.ok(r.all[0].s.on() && !r.all.some(p => p.g.open), "not a note before GO");
    r.now.phase = "ride"; r.now.at = null; await r.run(1500); assert.equal(r.all[0].g.open, 1); assert.equal(r.all[1].g.open, 1); assert.equal(r.all[2].g.open, 0);
    await r.run(13_000); const where = r.all.map(p => p.g.pos); assert.ok(Math.max(...where) - Math.min(...where) < .05, where.join()); assert.ok(r.all.every(p => p.g.open === 1)); assert.ok(Math.abs(where[0] - between(go, r.real()) / 1000) < .03); console.log(`three pages, clocks 16 ms apart, one loads for 24 s: the song within ${((Math.max(...where) - Math.min(...where)) * 1000).toFixed(0)} ms`);
    const long = songs.find(s => r.all[0].g.url.endsWith(s.file))!.seconds; loads[2] = 7000; await r.run((long - 15) * 1000 + PAUSE + 30_000); assert.equal(new Set(r.all.map(p => p.g.urls.join())).size, 1); assert.equal(r.all[0].g.urls.length, 2); const next = r.all.map(p => p.g.pos); assert.ok(Math.max(...next) - Math.min(...next) < .05, next.join());
    r.now.phase = "hut"; r.now.trip = null; await r.run(400); assert.ok(r.all.every(p => !p.s.on() && !p.g.plays));
});
test("other groups, other songs; other modes, songs of their own", () => { assert.ok(new Set(["g.a", "g.b", "g.c", "g.d", "g.e"].map(id => pick(id) % 3)).size > 1); });
test("a stream that gives up, or no common moment: the jukebox takes over", async () => {
    const r = room([300, 300], { broken: 1 }); r.now.phase = "count"; r.now.gliding = true; r.now.at = wrap(r.real() + 3000); await r.run(3000); r.now.phase = "ride"; r.now.at = null; await r.run(21_000); assert.ok(r.all[0].s.on()); assert.ok(!r.all[1].s.on()); assert.equal(r.all[1].warned.length, 1);
    const q = room([300]); q.now.phase = "count"; await q.run(3000); q.now.phase = "ride"; await q.run(500); assert.ok(!q.all[0].s.on());
    const f = room([300]); f.now.trip!.mode = 2; f.now.phase = "ride"; await f.run(3000); assert.ok(!f.all[0].s.on() && !f.all[0].g.urls.length, "a free ride keeps its own music");
});
