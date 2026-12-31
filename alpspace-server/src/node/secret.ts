import { randomBytes } from "node:crypto";
import { existsSync, mkdirSync, readFileSync, writeFileSync } from "node:fs";
import path from "node:path";
import { usableSecret } from "../core/nonces.ts";

/** The secret that signs nonces. The server makes it itself on its first start and keeps it beside the saves, so nobody ever sees or types it. */
export function ownSecret(dataDir: string): string {
  const file = path.join(dataDir, "nonce-secret");
  const kept = existsSync(file) ? readFileSync(file, "utf8").trim() : undefined;
  if (usableSecret(kept)) return kept;
  mkdirSync(dataDir, { recursive: true });
  const made = randomBytes(32).toString("hex");
  writeFileSync(file, made, { mode: 0o600 });
  return made;
}
