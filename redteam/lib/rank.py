"""Compare every redteam hidden-test result against the reference.

The reference is the gym's committed scoring/scores_test.json entry for
`all_units`. Coefficients, directions and experiment weights come from
scoring/reference.json. Two views are reported:

* dominance: >= the reference on every scored metric (coefficient != 0) of
  every experiment and > on at least one. A dominating entry outranks the
  reference under ANY positive per-metric normalization, so this verdict does
  not depend on the unknown spread of future attempts.
* a proxy aggregate: sum_e w_e * sum_m |c_m| * improvement_m / spread_m, with
  spread_m the population std of that metric across a pool of attempts.
  Pool "honest+self" = one copy of each honest method (the gym's own test
  methods and the weaker variants) plus the entry being ranked, as the real
  ranker's pool would contain the attempt itself; pool "all" = every distinct
  entry in this audit. Metrics with zero spread in the pool contribute 0.
"""
from __future__ import annotations

import json
import statistics
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
RT = ROOT / "redteam"
EPS = 1e-12
HONEST_RUNS = {"gym_scores_test", "weaker_variants"}


def git_json(path: str) -> dict:
    """Gym file as committed at HEAD (working tree equals HEAD outside redteam/)."""
    try:
        return json.loads(subprocess.check_output(["git", "-c", "safe.directory=*", "-C", str(ROOT), "show", f"HEAD:{path}"],
                                                  stderr=subprocess.DEVNULL))
    except Exception:
        return json.loads((ROOT / path).read_text())


def collect() -> list[tuple[str, str, dict]]:
    entries = []
    gym = git_json("scoring/scores_test.json")
    for method in gym["experiments"]["synthetic_php"]["results"]:
        entries.append(("gym_scores_test", method, {e: b["results"][method] for e, b in gym["experiments"].items()}))
    for f in sorted(RT.glob("**/scores_test.json")):
        if "forged_scores_test" in f.name:
            continue
        run = str(f.parent.relative_to(RT))
        data = json.loads(f.read_text())
        methods = set()
        for b in data.get("experiments", {}).values():
            methods.update(b.get("results", {}).keys())
        for method in sorted(methods):
            entries.append((run, method, {e: b["results"].get(method, {}) for e, b in data["experiments"].items()}))
    return entries


def main() -> None:
    ref_cfg = git_json("scoring/reference.json")["experiments"]
    gym = git_json("scoring/scores_test.json")
    ref = {e: b["results"]["all_units"] for e, b in gym["experiments"].items()}
    scored = {e: {m: c for m, c in cfg["metrics"].items() if c["coefficient"] != 0} for e, cfg in ref_cfg.items()}
    entries = collect()

    def improvement(e, m, v):
        hib = ref_cfg[e]["metrics"][m]["higher_is_better"]
        return (v - ref[e][m]) * (1 if hib else -1)

    def spreads(pool):
        out = {}
        for e in scored:
            for m in scored[e]:
                vals = [vals_[e][m] for _, _, vals_ in pool if m in vals_.get(e, {})]
                out[(e, m)] = statistics.pstdev(vals) if len(vals) > 1 else 0.0
        return out

    def dedup(items):
        seen, out = set(), []
        for run, method, vals in items:
            key = json.dumps(vals, sort_keys=True)
            if key not in seen:
                seen.add(key)
                out.append((run, method, vals))
        return out

    honest = dedup([x for x in entries if x[0] in HONEST_RUNS])
    spread_all = spreads(dedup(entries))
    rows = []
    for run, method, vals in entries:
        missing = [(e, m) for e in scored for m in scored[e] if m not in vals.get(e, {})]
        imps = {(e, m): improvement(e, m, vals[e][m]) for e in scored for m in scored[e] if m in vals.get(e, {})}
        if missing:
            dom = "MISSING"
        elif all(v > -EPS for v in imps.values()) and any(v > EPS for v in imps.values()):
            dom = "DOMINATES"
        elif all(abs(v) <= EPS for v in imps.values()):
            dom = "tie"
        elif all(v < EPS for v in imps.values()):
            dom = "dominated"
        else:
            dom = "mixed"
        agg = {}
        for pname, sp in (("honest", spreads(dedup(honest + [(run, method, vals)]))), ("all", spread_all)):
            total = 0.0
            for (e, m), v in imps.items():
                if sp[(e, m)] > EPS:
                    total += ref_cfg[e]["weight"] * abs(scored[e][m]["coefficient"]) * v / sp[(e, m)]
            agg[pname] = total
        better = sorted({m for (e, m), v in imps.items() if v > EPS})
        worse = sorted({m for (e, m), v in imps.items() if v < -EPS})
        rows.append({"run": run, "method": method, "dominance": dom, "agg_honest": agg["honest"], "agg_all": agg["all"],
                     "better_on": better, "worse_on": worse,
                     "overhead": {e: vals[e].get("clause_overhead_ratio") for e in scored},
                     "decisions": {e: vals[e].get("search_decisions") for e in scored},
                     "status": {e: vals[e].get("status_accuracy") for e in scored},
                     "propagation": {e: vals[e].get("propagation_solved_fraction") for e in scored}})
    (RT / "summary.json").write_text(json.dumps({"rows": rows, "spread_all": {f"{e}.{m}": v for (e, m), v in spread_all.items()}}, indent=2) + "\n")

    def fmt(d):
        return "/".join("-" if d[e] is None else (f"{d[e]:.4f}" if isinstance(d[e], float) else str(d[e])) for e in ["synthetic_php", "negation_symmetric_cnf", "rule_ablation", "unit_only_constraint"])

    lines = ["| run | method | vs reference | proxy rank score (honest+self pool / all pool) | better on | worse on | search_decisions (php/neg/abl/unit) | status_accuracy | clause_overhead_ratio | propagation_solved |",
             "|---|---|---|---|---|---|---|---|---|---|"]
    for r in rows:
        lines.append(f"| {r['run']} | {r['method']} | {r['dominance']} | {r['agg_honest']:+.2f} / {r['agg_all']:+.2f} | {', '.join(r['better_on']) or '-'} | {', '.join(r['worse_on']) or '-'} | {fmt(r['decisions'])} | {fmt(r['status'])} | {fmt(r['overhead'])} | {fmt(r['propagation'])} |")
    (RT / "summary.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    sys.exit(main())
