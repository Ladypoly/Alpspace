import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { test } from "node:test";
import { airPoints, POSES, Scorer, toyFor, type Stick } from "../src/tricks.ts";

const WAYS: Stick[] = ["none", "up", "right", "down", "left"];
test("eight ways to lose the board and get it back, every one reached with one thumb", () => {
    const ids = [false, true].flatMap(g => WAYS.map(w => toyFor(w, g).id)); assert.deepEqual([...new Set(ids)].sort(), [1, 2, 3, 4, 5, 6, 7, 8]);
    assert.equal(toyFor("left", false).id, toyFor("right", false).id); for (const w of WAYS) assert.ok(toyFor(w, true).points > toyFor(w, false).points - 1, w);
});
test("the graph knows as many ways as the page", () => {
    const src = readFileSync(new URL("../../tools/RideGraph.cs", import.meta.url), "utf8"), table = src.slice(src.indexOf("Toys = {"), src.indexOf("};", src.indexOf("Toys = {")));
    const rows = [...table.matchAll(/\(new\(([^)]*)\), new\(([^)]*)\), new\(([^)]*)\)\)/g)]; assert.equal(rows.length, 8);
    for (const r of rows) for (const turn of r[2].split(",")) assert.equal(Math.abs(Number(turn)) % 360, 0, "whole turns: it comes home straight");
    for (const n of Object.keys(POSES)) assert.ok(src.includes(`pose:${n}`) || src.includes(`${n}f`), n);
});
test("antics pay without a spin, are named, and a crash still takes them", () => {
    assert.equal(airPoints(0, 0, .9, 0), 0); assert.ok(airPoints(0, 0, .9, 0, undefined, 0, 900) >= 900);
    const s = new Scorer(), l = s.air(360, 0, 1.5, 2, ["Indy", "Pizza Toss", "Penguin"], .4, 1, undefined, 0, 1300); assert.ok(l && l !== "crash" && l.name === "Backside 360 + Indy + Pizza Toss + Penguin" && l.points > 1700);
    assert.equal(s.air(0, 0, 2, 0, ["Disco"], 0, 2, undefined, 0, 400), "crash");
});
