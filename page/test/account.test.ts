import assert from "node:assert/strict";
import { test } from "node:test";
import { joined, makeAccount, OTHERS, OWNER, RETRIES, SAVE } from "../src/account.ts";
import { FRESH, type Progress, readProgress } from "../src/tricks.ts";

const FINISH = { village: 4800, ember: 4650 };
const p = (part: object): Progress => readProgress({ ran: FINISH, ...part });
const tick = () => new Promise<void>(done => setImmediate(done));
// one account on a pretend server, and devices that play on it
function cloud() { const slots = new Map<string, string>(); return { slots, down: false, loads: 0, refuse: (_: any) => false }; }
function device(server: ReturnType<typeof cloud>, uid = "ann", kept: Record<string, unknown> = {}) {
    const storage = new Map<string, unknown>(Object.entries(kept)), waits: number[] = [], news: boolean[] = [], pending = new Map<string, string>(); let playing = readProgress(storage.get(SAVE)), hut = true, held: ((now: Progress) => Progress)[] = [];
    const settle = () => { for (const next of held.splice(0)) { playing = next(playing); storage.set(SAVE, structuredClone(playing)); } };
    const account = makeAccount({
        link: { loadSave: async slot => { server.loads++; await tick(); return server.down ? { ok: false, reason: "unreachable", message: "" } : { ok: true, value: { data: server.slots.has(slot) ? JSON.parse(server.slots.get(slot)!) : null, savedAt: server.slots.has(slot) ? 1 : null, now: 2 } }; },
            save: (slot, data) => void pending.set(slot, JSON.stringify(data)), flushSaves: async () => { await tick(); if (!server.down) for (const [k, v] of pending) server.slots.set(k, v); pending.clear(); } },
        storage: { read: k => storage.get(k) ?? null, write: (k, v) => void storage.set(k, structuredClone(v)) }, uid: () => uid, playing: () => playing, finishes: FINISH, day: () => 3,
        take: (next, n) => { news.push(n); held.push(next); if (hut) settle(); }, wait: async ms => { waits.push(ms); if (waits.length === 3) server.down = false; },
    });
    return { account, storage, waits, news, now: () => playing, play(part: object) { playing = { ...playing, ...part }; }, ride() { hut = false; }, home() { hut = true; settle(); }, saved: () => JSON.parse(server.slots.get("progress") ?? "null") };
}

test("two saves are joined: every design, the best of each record, and what is only mine stays mine", () => {
    const a = p({ career: 900, race: 240, trick: 500, bells: [1, 2], skins: [0, 1], feats: ["word"], gear: 1, slope: 2, ember: { race: 0, trick: 70, bells: [] } }), b = p({ career: 300, race: 300, trick: 9000, bells: [2, 5], skins: [0, 7], feats: ["win"], gear: 0, ember: { race: 200, trick: 0, bells: [4] } });
    const j = joined(a, b); assert.equal(j.career, 900); assert.equal(j.race, 240); assert.equal(j.trick, 9000); assert.deepEqual(j.bells, [1, 2, 5]); assert.deepEqual(j.ember, { race: 200, trick: 70, bells: [4] }); assert.deepEqual([...j.feats].sort(), ["win", "word"]); assert.ok([0, 1, 7].every(s => j.skins.includes(s))); assert.equal(j.gear, 1); assert.equal(j.slope, 2);
    assert.deepEqual({ ...joined(j, b), bells: [...j.bells] }, j, "joining again changes nothing"); assert.equal(joined(FRESH, a).race, 240); assert.equal(joined(a, FRESH).race, 240);
});
test("the first visit moves what the device has into the account, and an empty headset gets all of it", async () => {
    const server = cloud(), quest = device(server, "ann", { [SAVE]: p({ career: 5000, skins: [0, 3], gear: 3, race: 260 }) });
    assert.ok(await quest.account.start()); assert.deepEqual(quest.news, [false], "nothing new for this device"); await quest.account.push(); assert.equal(quest.saved().career, 5000); assert.equal(quest.storage.get(OWNER), "ann");
    const pc = device(server); assert.ok(await pc.account.start()); assert.deepEqual(pc.news, [true]); assert.equal(pc.now().career, 5000); assert.equal(pc.now().gear, 3, "the gear worn comes along"); await pc.account.push(); pc.play({ career: 5001 }); await pc.account.push(); assert.equal(JSON.parse(server.slots.get("day3")!).career, 5000, "a copy for today");
});
test("two headsets at once never take anything from each other", async () => {
    const server = cloud(), a = device(server), b = device(server); await a.account.start(); await b.account.start();
    a.play({ career: 100, feats: ["word"] }); b.play({ career: 40, feats: ["win"], bells: [3] }); await a.account.push(); await b.account.push();
    assert.deepEqual([...b.saved().feats].sort(), ["win", "word"]); assert.equal(b.saved().career, 100); assert.deepEqual(b.saved().bells, [3]); assert.ok(b.now().feats.includes("word"), "and this one hears of it");
});
test("nothing goes up before the account was read, and a sleeping server is asked again", async () => {
    const server = cloud(); server.slots.set("progress", JSON.stringify(p({ career: 7000 }))); server.down = true; const d = device(server); d.play({ career: 10 }); d.account.changed(); assert.equal(JSON.parse(server.slots.get("progress")!).career, 7000);
    assert.ok(await d.account.start()); assert.deepEqual(d.waits, RETRIES.slice(0, 3)); assert.equal(d.now().career, 7000);
});
test("on the way down nothing changes; what was earned meanwhile is kept", async () => {
    const server = cloud(); server.slots.set("progress", JSON.stringify(p({ career: 7000, bells: [1] }))); const d = device(server); d.ride(); await d.account.start(); assert.equal(d.now().career, 0); assert.equal(d.storage.get(OWNER), undefined);
    d.play({ bells: [8] }); d.home(); assert.equal(d.now().career, 7000); assert.deepEqual([...d.now().bells].sort(), [1, 8]);
});
test("somebody else on the same headset: nobody's finds mix, and each finds their own again", async () => {
    const server = { ann: cloud(), bob: cloud() }, shared: Record<string, unknown> = { [SAVE]: p({ career: 5000, skins: [0, 3], gear: 3 }) }, next = (d: ReturnType<typeof device>) => Object.fromEntries(d.storage);
    const ann = device(server.ann, "ann", shared); await ann.account.start(); await ann.account.push();
    const bob = device(server.bob, "bob", next(ann)); await bob.account.start(); assert.equal(bob.now().career, 0); assert.equal(bob.now().gear, 0); bob.play({ career: 12 }); await bob.account.push(); assert.equal(bob.saved().career, 12); assert.equal((bob.storage.get(OTHERS + "ann") as Progress).career, 5000);
    bob.storage.set(SAVE, bob.now()); const again = device(server.ann, "ann", next(bob)); await again.account.start(); assert.equal(again.now().career, 5000); assert.equal(again.now().gear, 3); assert.equal(server.ann.slots.get("progress")!.includes('"career":12,'), false);
});
test("an older page leaves alone what it does not know, and a save nobody can read is never written over", async () => {
    const server = cloud(); server.slots.set("progress", JSON.stringify({ ...p({ career: 50 }), skins: [0, 41], feats: ["word", "found:14"], later: { a: 1 } })); const d = device(server); await d.account.start(); d.play({ career: 60 }); await d.account.push();
    assert.ok(d.saved().skins.includes(41)); assert.ok(d.saved().feats.includes("found:14")); assert.deepEqual(d.saved().later, { a: 1 }); assert.equal(d.saved().career, 60);
    server.slots.set("progress", "7"); const e = device(server); assert.equal(await e.account.start(), false); e.play({ career: 1 }); e.account.changed(); assert.equal(server.slots.get("progress"), "7");
});
