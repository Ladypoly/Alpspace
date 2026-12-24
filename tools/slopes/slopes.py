"""python tools/slopes/slopes.py [lantern_woods ...] [--map]: checks the drafts, writes output/slopes/<id>.json and the map."""
import importlib
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import slopelib

ALL = ["lantern_woods", "ember_bowl", "blue_hollow", "the_spillway", "cloudbreak_ridge"]

if __name__ == "__main__":
    names = [a for a in sys.argv[1:] if not a.startswith("-")] or ALL
    slopelib.OUT.mkdir(parents=True, exist_ok=True)
    for n in names:
        s = importlib.import_module(n).S
        r = slopelib.check(s)
        if "--map" in sys.argv:
            import slope_draw
            slope_draw.main(s, r)
        (slopelib.OUT / f"{n}.course.json").write_text(json.dumps(s.course()), encoding="utf-8")
        keep = {k: v for k, v in r.items() if k not in ("logs", "flights")}
        keep["jumps"] = {w: [[round(float(q), 1) for q in (e[1], e[3], e[5], e[6], e[7] * 3.6)] for e in r["logs"][w, "quick"][1] if e[0] == 1 and e[5] >= .9] for w in s.WAYS}
        (slopelib.OUT / f"{n}.check.json").write_text(json.dumps(keep, indent=1), encoding="utf-8")
        print(f"\n== {s.name}: {r['length']} m, {r['drop']} m down, apart {r['apart']:.0%} of the way, up to {r['height_between']} m of height between routes")
        for w, q in r["ways"].items():
            print(f"  {w:8}", {k: (v["time"], v["top"], v["air"], v["big"], v["slow"]) for k, v in q.items() if k in slopelib.LEVELS}, "gap", q["gap"], q["slope"])
            print("          ", " ".join(f"{a:.0f}>{b:.0f}:{c}s/{d}" for a, b, c, d, _ in keep["jumps"][w]))
        print("  splits", r["splits"], "\n  forks", r["seen"], "\n  rails", {k: (v["reach"], v["leave"], v["length"]) for k, v in r["rails"].items()}, "\n  stuck", r["stuck"], "view", r["view"], "blind landings near", r["blind"])
        print("  throws", r["throws"], "medals", r["medals"])
        print(f"  FAILS {len(r['bad'])}")
        for b in r["bad"][:40]:
            print("   -", b)
