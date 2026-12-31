import { allOf, mostBytes, numberWithin, onlyGrows, type SaveCheck, type SaveDefinition, valueAt } from "./saveRules.ts";

/** A design is one number, a feat one short word. Wide enough for designs that are still to come. */
const MOST_DESIGNS = 256, MOST_FEATS = 128;
const isDesign = (v: unknown): boolean => Number.isInteger(v) && (v as number) >= 0 && (v as number) < MOST_DESIGNS;
const isFeat = (v: unknown): boolean => typeof v === "string" && /^[a-z0-9:_-]{1,40}$/i.test(v);

/** A collection: only what it may hold, everything once, and whatever was in it stays in it. So neither an old page nor a second device ever takes a find away. */
const collection = (field: string, fits: (v: unknown) => boolean, most: number): SaveCheck => (before, _at, next) => {
  const list = valueAt(next, field);
  if (!Array.isArray(list) || list.length > most || !list.every(fits) || new Set(list).size !== list.length) return `${field} is not a list of ${most} known entries at most`;
  const had = valueAt(before, field), has = new Set<unknown>(list);
  return Array.isArray(had) && had.some(v => fits(v) && !has.has(v)) ? `${field} lost something it had` : null;
};

/** The rider's progress. The seven daily copies (day0 to day6) are not listed: nothing is checked there. */
export const SAVES: Readonly<Record<string, SaveDefinition>> = {
  progress: { check: allOf(mostBytes(16 * 1024), numberWithin("career", 0, 1e9), onlyGrows("career"), collection("skins", isDesign, MOST_DESIGNS), collection("feats", isFeat, MOST_FEATS)) },
};
