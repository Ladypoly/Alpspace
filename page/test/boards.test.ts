import assert from "node:assert/strict";
import { test } from "node:test";
import { LINGER, makeBoards } from "../src/boards.ts";
import { SLOTS } from "../src/run.ts";

function make() {
    const said: string[] = [], riders: (string | null)[] = Array(SLOTS).fill(null), p = { now: 0, own: -1, sat: -1 };
    const b = makeBoards({ tell: (m, v) => { said.push(`${m}=${v}`); }, now: () => p.now, rider: i => riders[i], own: () => p.own, sat: i => p.sat === i });
    return { b, riders, p, heard: () => said.splice(0) };
}
test("a board is on while somebody rides it and a moment after, and only those up to the last one are looked at", () => {
    const { b, riders, p, heard } = make(); b.tick(); assert.deepEqual(heard(), []);
    riders[7] = "a"; b.tick(); b.tick(); assert.deepEqual(heard(), ["Boards:on=7", "Boards:many=8", "Snow:many=8"]);
    riders[49] = "b"; b.tick(); assert.deepEqual(heard(), ["Boards:on=49", "Boards:many=50", "Snow:many=50"]);
    riders[49] = null; b.tick(); p.now += LINGER - 1; b.tick(); assert.deepEqual(heard(), []); p.now += 2; b.tick(); assert.deepEqual(heard(), ["Boards:off=49", "Boards:many=8", "Snow:many=8"]);
});
test("this player's ride is told which board it is on, once", () => {
    const { b, p, heard } = make(); p.own = 3; b.tell("Ride3:home", 1); b.tell("Ride3:where", 1); assert.deepEqual(heard(), ["Boards:on=3", "Boards:many=4", "Snow:many=4", "Ride:board=3", "Ride:home=1", "Ride:where=1"]);
    b.tell("Ride3:gear", 5); assert.deepEqual(heard(), ["Board:gear=305", "Ride:gear=5"], "how it looks, and how one stands on it"); b.kit("Ride3:ride", 1); b.kit("Ride3:moveX", .5); assert.deepEqual(heard(), ["Ride:ride=1", "Ride:moveX=0.5"]);
    b.tell("Ride8:where", 1); b.kit("Ride8:turn", 1); assert.ok(!heard().some(m => m.startsWith("Ride:")), "nothing moves a rider to another board"); b.kit("Ride3:ride", 0); b.tell("Ride8:where", 1); assert.deepEqual(heard(), ["Ride:ride=0", "Ride:board=8", "Ride:where=1"]);
});
test("a friend's board: what it is and what lies under it, and nothing of it reaches this player's ride", () => {
    const { b, riders, heard } = make(); b.tell("Ride4:gear", 2); riders[4] = "a"; heard(); b.tick(); heard(); b.tell("Ride4:gear", 24); b.tell("Ride4:soft", 2); b.tell("Ride4:fire", 1); b.tell("Ride4:gear", -1); assert.deepEqual(heard(), ["Board:gear=424", "Board:soft=402", "Board:fire=401", "Board:gear=499"]);
    b.kit("Ride4:home", 1); assert.deepEqual(heard(), [], "the kit sends boards home that nobody rides: they are off");
});
test("behind a friend on the sled, and off again", () => {
    const { b, riders, p, heard } = make(); riders[2] = "a"; b.tick(); heard(); b.tell("Ride2:guest", 1); riders[2] = null; p.now += LINGER * 2; b.tick(); assert.deepEqual(heard(), ["Ride:board=2", "Ride:guest=1"], "it stays under the one behind");
    b.tell("Ride2:guest", 0); p.now += LINGER * 2; b.tick(); assert.equal(heard()[0], "Ride:guest=0");
});
test("a page loaded in the middle of a ride stands its player up", () => { const { b, heard } = make(); b.kit("Ride6:ride", 0); assert.deepEqual(heard(), ["Ride:ride=0"]); });
test("a sled left on the mountain goes after a moment for everybody, and not while a friend still sits on it", () => {
    const { b, riders, p, heard } = make(); riders[7] = "a"; b.tick(); heard(); riders[7] = null; p.sat = 7; p.now += 30_000; b.tick(); p.now += 30_000; b.tick(); assert.deepEqual(heard(), []); p.sat = -1; p.now += LINGER + 1; b.tick(); assert.equal(heard()[0], "Boards:off=7"); assert.ok(LINGER < 10_000);
});
