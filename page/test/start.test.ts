import assert from "node:assert/strict";
import test from "node:test";
import { countdown, leads, party, type Call } from "../src/start.ts";

const call = (course: number, left = 20_000, mode = 0): Call => ({ mode, course, riders: 2, left, name: "Anna" });
test("a mountain picked at the table stays, whoever calls from another one", () => {
    const l = leads(0, 0, true, [call(1)]); assert.equal(l.course, 0); assert.equal(l.call, undefined); assert.equal(l.other?.course, 1);
});
test("friends waiting on the picked mountain are joined by walking through", () => { const l = leads(0, 1, true, [call(1), call(2)]); assert.equal(l.course, 1); assert.equal(l.call?.course, 1); assert.equal(l.other?.course, 2); });
test("who has picked nothing goes to the friends who start first", () => { const l = leads(0, 0, false, [call(3, 25_000), call(2, 9_000)]); assert.equal(l.course, 2); assert.equal(l.call?.course, 2); });
test("another mode's group changes nothing", () => { assert.deepEqual(leads(1, 0, false, [call(1)]), { course: 0, other: undefined }); });
test("the clock and the names read well", () => { assert.equal(countdown(29_400), "0:30"); assert.equal(countdown(61_000), "1:01"); assert.equal(countdown(-5), "0:00"); assert.equal(party(call(0)), "Anna + 1"); });
