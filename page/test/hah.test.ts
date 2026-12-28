import assert from "node:assert/strict";
import test from "node:test";
import * as H from "../src/hah.ts";
import { PATH, before, chair, wireCards } from "../src/hahplay.ts";

const sat = (...who: string[]) => { let t = H.fresh(7); who.forEach((u, i) => { t = H.ask(t, u, { do: "sit", seat: i })!; }); return t; };
const begun = (...who: string[]) => H.late(sat(...who));
const plays = (t: H.Table, i: number): H.Ask => ({ do: "play", round: t.at[0], cards: t.hands[i].slice(0, H.need(t)) });
const everyone = (t: H.Table) => { for (const i of H.answering(t)) if (t.phase === "pick" && !t.played[i].length) t = H.ask(t, t.seats[i]!, plays(t, i))!; return t; };

test("cards: every black one has as many gaps as answers, or asks without one; nothing broken", () => {
    assert.ok(H.BLACK.length > 80 && H.WHITE.length > 300); assert.equal(new Set(H.WHITE).size, H.WHITE.length);
    for (const [text, n] of H.BLACK) { const gaps = (text.match(/____/g) ?? []).length; assert.ok(gaps === 0 || gaps === n, text); assert.ok(n === 1 || n === 2); assert.ok(!text.includes("\ufffd")); }
    for (const w of H.WHITE) assert.ok(w.length < 100 && !/[<>\ufffd]/.test(w), w);
});
test("a round: hands, answers, the judge, a point, and the next one judges", () => {
    let t = begun("a", "b", "c"); assert.equal(t.phase, "pick"); assert.equal(t.judge, 0); for (const i of [0, 1, 2]) assert.equal(t.hands[i].length, H.HAND);
    assert.equal(new Set(t.hands.flat()).size, 3 * H.HAND, "no card twice");
    assert.equal(H.ask(t, "a", plays(t, 0)), null, "the judge does not answer"); assert.equal(H.ask(t, "b", { do: "play", round: t.at[0], cards: Array(H.need(t)).fill(t.hands[2][0]) }), null, "only one's own cards");
    assert.equal(H.ask(t, "b", { ...plays(t, 1), round: t.at[0] + 1 } as H.Ask), null, "not under another question");
    t = everyone(t); assert.equal(t.phase, "judge"); assert.equal(t.order.length, 3, "two answers and one from the Yeti"); assert.equal(H.ask(t, "b", { do: "pick", round: t.at[0], which: 0 }), null);
    const which = t.order.indexOf(1); t = H.ask(t, "a", { do: "pick", round: t.at[0], which })!; assert.equal(t.phase, "show"); assert.deepEqual(t.score, [0, 1, 0, 0, 0]);
    t = H.late(t); assert.equal(t.judge, 1); assert.equal(t.phase, "pick"); for (const i of [0, 1, 2]) assert.equal(t.hands[i].length, H.HAND);
});
test("two are enough; whoever sleeps through two turns loses the seat; the last one waits", () => {
    let t = begun("a", "b"); t = everyone(t); assert.equal(t.order.length, 3); t = H.late(t); assert.equal(t.missed[0], 1); assert.equal(t.phase, "pick");
    assert.deepEqual(H.waitingFor(t), [0]); t = H.late(t); assert.equal(t.seats[0], null); assert.equal(t.phase, "wait");
    assert.equal(H.ask(sat("a"), "a", { do: "sit", seat: 3 }), null, "one seat each"); assert.equal(H.ask(sat("a"), "b", { do: "sit", seat: 0 }), null);
});
test("leaving: the judge ends the round, the last one awaited lets it go on, and who is gone is stood up", () => {
    let t = begun("a", "b", "c", "d"); const other = H.ask(t, "a", { do: "stand" })!; assert.equal(other.phase, "pick"); assert.equal(other.judge, 1); assert.equal(other.at[0], t.at[0] + 1);
    t = H.ask(t, "b", plays(t, 1))!; t = H.ask(t, "c", plays(t, 2))!; t = H.ask(t, "d", { do: "stand" })!; assert.equal(t.phase, "judge");
    assert.equal(H.without(t, u => u !== "c")!.seats[2], null); assert.equal(H.without(t, () => true), null); assert.equal(H.without(t, () => false)!.phase, "wait");
});
test("a thousand random steps: never a card twice, always readable, games end", () => {
    let s = 5, over = 0; const r = (n: number) => { s = (s * 48271) % 2147483647; return s % n; }; let t = H.fresh(99);
    for (let k = 0; k < 6000; k++) {
        const u = "abcdef"[r(6)], me = H.seatOf(t, u), what = r(40);
        const q: H.Ask = me < 0 ? { do: "sit", seat: r(5) } : what === 0 ? { do: "stand" } : t.phase === "judge" ? { do: "pick", round: t.at[0], which: r(4) } : plays(t, me);
        t = (what === 1 ? H.late(t) : H.ask(t, u, q)) ?? (t.phase === "show" || t.phase === "over" || t.phase === "wait" ? H.late(t) : t); if (t.phase === "over") over++;
        const all = [...t.hands.flat(), ...t.played.flat()]; assert.equal(new Set(all).size, all.length); assert.ok(H.readTable(JSON.parse(JSON.stringify(t))), JSON.stringify(t)); assert.ok(JSON.stringify(t).length < 1500);
        assert.ok(t.phase !== "pick" || (t.seats[t.judge] !== null && H.waitingFor(t).length)); assert.ok(t.phase !== "judge" || (t.order.length >= 3 && t.order.length <= H.ANSWERS));
    }
    assert.ok(over > 5, `${over} games`);
});
test("what others send is checked", () => {
    for (const bad of [null, 1, {}, { ...H.fresh(1), phase: "x" }, { ...H.fresh(1), phase: "constructor" }, { ...H.fresh(1), judge: 9 }, { ...H.fresh(1), phase: "pick" }, { ...H.fresh(1), seats: ["a"] }]) assert.equal(H.readTable(bad), null);
    assert.equal(H.readAsk({ do: "sit", seat: 5 }), null); assert.equal(H.readAsk({ do: "play", round: 1, cards: [-1] }), null); assert.equal(H.readAsk({ do: "play", round: 1, cards: [] }), null); assert.equal(H.readAsk({ do: "pick", round: 1, which: "0" }), null);
    assert.match(H.told(0, [0]), /<color/);
});
test("in front of a chair: straight ahead is over the table, and to the right is to the right", () => {
    for (let i = 0; i < 5; i++) { const c = chair(i), [p] = before(i, 1.62, 0, 1); assert.ok(Math.hypot(p.x, p.z + 7.2) < .01); const [q] = before(i, .5, 20, 1), f = [-c.x, -7.2 - c.z], d = [q.x - c.x, q.z - c.z]; assert.ok(f[1] * d[0] - f[0] * d[1] > 0); }
});
test("two pages at one table play a round through taps", async () => {
    const kept = new Map<string, unknown>(), watchers: ((v: unknown, live: boolean) => void)[] = []; let clock = 0; const pages: Awaited<ReturnType<typeof wireCards>>[] = [], said: Map<string, string>[] = [], on: Map<string, boolean>[] = [];
    for (const [k, uid] of ["a", "b"].entries()) {
        said.push(new Map()); on.push(new Map());
        pages.push(await wireCards({ store: { watch: ((_: string, f: (v: unknown, live: boolean) => void) => { watchers.push(f); }) as never, read: (async () => kept.get(PATH)) as never, share: (async (_: string, v: unknown) => { const c = JSON.parse(JSON.stringify(v)); kept.set(PATH, c); for (const f of watchers) f(c, true); return true; }) as never },
            me: () => uid, isHost: () => k === 0, nameOf: u => u.toUpperCase(), here: () => true, free: () => true, shout: m => pages[0].hear(JSON.parse(JSON.stringify(m)), uid), say: (n, t) => said[k].set(n, t), show: (n, v) => on[k].set(n, v), place: () => {}, sound: () => {}, buzz: () => {}, now: () => clock }));
    }
    const [a, b] = pages; a.sit(0); clock += 1000; b.join(); clock += 7000; a.tick(); assert.equal(b.table().phase, "pick"); assert.equal(on[0].get("Card0"), false, "the judge has no hand to play"); assert.equal(on[1].get("Card0"), true); const theirs = b.table().hands[1].map(c => H.WHITE[c]); assert.ok(![...said[0].values()].some(v => theirs.some(c => v.includes(c))), "nobody sees another's hand");
    const n = H.need(b.table()); for (let i = 0; i < n; i++) b.card(i); clock += 1000; b.card(0); assert.equal(b.table().phase, "judge"); assert.equal(on[0].get("Answer2"), true);
    b.answer(0); assert.equal(b.table().phase, "judge"); a.answer(1); a.answer(1); assert.equal(b.table().phase, "show"); assert.equal(on[1].get("CardStar"), true); clock += 10_000; a.tick(); assert.equal(b.table().judge, 1); clock += 1000; b.leave(); assert.equal(a.table().phase, "wait");
});
