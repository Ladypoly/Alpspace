import type { GameDefinition } from "./core/runs.ts";

/** Alpspace keeps saves only. A leaderboard on the server would list its games here (see the kit's template/score-server). */
export const GAMES: Readonly<Record<string, GameDefinition>> = {};
