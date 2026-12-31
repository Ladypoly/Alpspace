import assert from "node:assert/strict";
import { mkdtempSync, readFileSync, rmSync } from "node:fs";
import { tmpdir } from "node:os";
import path from "node:path";
import { after, before, test } from "node:test";
import { createLocalJWKSet, exportJWK, generateKeyPair, SignJWT } from "jose";
import { scoreServer } from "../../page/node_modules/altspacevr-kit/dist/src/features/scoreServer.js";
import { makeAccount, SAVE } from "../../page/src/account.ts";
import { type Progress, readProgress } from "../../page/src/tricks.ts";
import { ROLE_TOKEN_ISSUER, ROLE_TOKEN_TYPE } from "../src/core/claims.ts";
import { DEALS } from "../src/deals.ts";
import { GAMES } from "../src/games.ts";
import { LEDGER } from "../src/ledger.ts";
import { ownSecret } from "../src/node/secret.ts";
import { type RunningServer, startServer } from "../src/node/server.ts";
import { signatureVerifier } from "../src/roleKeys.ts";
import { ACCESS } from "../src/world/access.ts";
import { SAVES } from "../src/world/saves.ts";

const WORLD = "7423", ORIGIN = "https://world.example", dataDir = mkdtempSync(path.join(tmpdir(), "alpspace-"));
const good = await generateKeyPair("ES256"), forged = await generateKeyPair("ES256");
const keys = createLocalJWKSet({ keys: [{ ...await exportJWK(good.publicKey), kid: "k", alg: "ES256" }] });
let server: RunningServer;
const start = () => startServer({ worldId: WORLD, worldOrigin: ORIGIN, nonceSecret: ownSecret(dataDir), games: GAMES, ledger: LEDGER, deals: DEALS, saves: SAVES, access: ACCESS, verifySignature: signatureVerifier(keys), dataDir, port: 0, limits: { burst: 500, perSecond: 500, mostAddresses: 100 } } as Parameters<typeof startServer>[0]);
before(async () => { server = await start(); });
after(async () => { await server.close(); rmSync(dataDir, { recursive: true, force: true }); });

async function post(route: string, body: object, origin = ORIGIN): Promise<{ status: number; answer: any }> {
  const response = await fetch(server.url + route, { method: "POST", headers: { "Content-Type": "application/json", Origin: origin }, body: JSON.stringify(body) });
  return { status: response.status, answer: await response.json() };
}
const nonce = async (): Promise<string> => (await post("/nonce", {})).answer.nonce;
const token = (player: string, own: string, { world = WORLD, key = good.privateKey, ends = "5m" } = {}) => new SignJWT({ role: "visitor", staff: false, nonce: own })
  .setProtectedHeader({ alg: "ES256", typ: ROLE_TOKEN_TYPE, kid: "k" }).setIssuer(ROLE_TOKEN_ISSUER).setAudience("sq-world:" + world).setSubject(player).setIssuedAt().setExpirationTime(ends).sign(key);
const as = async (player: string, route: string, body: object) => post(route, { ...body, token: await token(player, await nonce()) });
const save = (player: string, data: object) => as(player, "/save", { slot: "progress", data: JSON.stringify(data) });
const saved = async (player: string) => JSON.parse((await as(player, "/load", { slot: "progress" })).answer.data);
const fine = { career: 10, skins: [0, 3], feats: ["word"] };

test("a save comes back for its player only, and survives a restart", async () => {
  assert.equal((await as("ann", "/load", { slot: "progress" })).answer.data, null);
  assert.equal((await save("ann", fine)).status, 200);
  assert.equal((await as("bob", "/load", { slot: "progress" })).answer.data, null);
  await server.close(); server = await start();
  assert.deepEqual(await saved("ann"), fine);
});
test("nobody gets in with a plain id, a forged, old or used token, or one of another world", async () => {
  const own = await nonce(), once = await token("ann", own);
  assert.equal((await post("/load", { slot: "progress", player: "ann" })).answer.data, undefined);
  assert.equal((await post("/load", { slot: "progress", token: once })).status, 200);
  for (const bad of [once, await token("ann", await nonce(), { key: forged.privateKey }), await token("ann", await nonce(), { world: "1" }), await token("ann", await nonce(), { ends: "-1m" }), await token("ann", "made-up")]) {
    const { status, answer } = await post("/save", { slot: "progress", data: "{}", token: bad }); assert.ok(status >= 400 && answer.refused, JSON.stringify(answer));
  }
  assert.deepEqual(await saved("ann"), fine);
});
test("a collection never shrinks and holds only what it may", async () => {
  for (const bad of [{ ...fine, skins: [0] }, { ...fine, feats: [] }, { ...fine, career: 9 }, { ...fine, career: 2e9 }, { ...fine, skins: [0, 3, 999] }, { ...fine, skins: [0, 3, 3] }, { ...fine, skins: "all" }, { ...fine, feats: ["word", "<b>hi</b>"] }, { career: 11 }, { ...fine, junk: "x".repeat(20_000) }]) {
    const { answer } = await save("ann", bad); assert.equal(answer.refused, "save-implausible", JSON.stringify(bad).slice(0, 80)); assert.ok(answer.reason);
  }
  assert.deepEqual(await saved("ann"), fine);
  // a track that got a new shape starts afresh: times and bells may go back
  assert.equal((await save("ann", { ...fine, race: 0, bells: [], skins: [0, 3, 41] })).status, 200);
});
test("the page itself, on two headsets, over the real server", async () => {
  const headset = (kept: object) => {
    const store = new Map<string, unknown>([[SAVE, kept]]); let now = readProgress(kept);
    const scene = { localUser: { name: "Cy" }, GetRoleToken: async (own: string) => ({ token: await token("cy", own), role: "visitor", staff: false, worldId: WORLD, expiresAt: "" }) };
    const told: string[] = [], link = scoreServer(scene as never, { url: server.url, tell: (m: string) => void told.push(m), saveAfterMs: 60e3, fetch: (url: any, init: any) => fetch(url, { ...init, headers: { ...init.headers, Origin: ORIGIN } }) } as never);
    const account = makeAccount({ link: link as never, storage: { read: k => store.get(k) ?? null, write: (k, v) => void store.set(k, v) }, uid: () => "u-cy", playing: () => now, take: next => { now = next(now); }, finishes: {} });
    return { account, told, now: () => now, play(part: Partial<Progress>) { now = { ...now, ...part }; } };
  };
  const quest = headset({ career: 400, skins: [0, 6], feats: ["word"], gear: 6 }); assert.ok(await quest.account.start()); await quest.account.push(); assert.equal((await saved("cy")).career, 400);
  const pc = headset({ career: 900, feats: ["win"] }); assert.ok(await pc.account.start()); assert.ok(pc.now().skins.includes(6)); await pc.account.push(); quest.play({ bells: [2] }); await quest.account.push();
  const last = await saved("cy"); assert.equal(last.career, 900); assert.deepEqual(last.bells, [2]); assert.deepEqual([...last.feats].sort(), ["win", "word"]); assert.deepEqual([...quest.told, ...pc.told], []);
});
test("the server's own secret is made once and kept", () => { const s = ownSecret(dataDir); assert.equal(s, ownSecret(dataDir)); assert.equal(readFileSync(path.join(dataDir, "nonce-secret"), "utf8"), s); assert.ok(s.length >= 32); });
