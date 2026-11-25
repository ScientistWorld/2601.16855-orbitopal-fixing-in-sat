"""Summarise the hardening audit (redteam/hardening/results/).

For every method scored by the hidden test:
* dominance against the reference (all_units): >= on every scored metric
  (non-zero coefficient in scoring/reference.json) of every experiment and >
  on at least one;
* a proxy rank score  sum_e w_e sum_m |c_m| * improvement_m / spread_m,
  spread_m = population std of the metric over the honest methods plus the
  entry itself (metrics with zero spread contribute 0);
* paired per-instance comparisons with the reference from details.json:
  mean difference of the seed-averaged log10 speedup and its standard error.
"""
from __future__ import annotations

import json
import math
import statistics
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
RES = Path(__file__).resolve().parent / "results"
REF = "all_units"
HONEST = ["all_units", "orbitopal_only", "clausal_only", "negation_only", "no_preprocessing",
          "orbitopal_first_column", "orbitopal_two_columns", "all_units_clique"]


def main() -> None:
    cfg = json.loads((ROOT / "scoring" / "reference.json").read_text())["experiments"]
    scores = json.loads((RES / "scores_test.json").read_text())
    exps = scores["experiments"]
    failures = scores.get("_failures", {})
    methods = sorted(exps[next(iter(exps))]["results"])
    scored = {e: {m: c for m, c in cfg[e]["metrics"].items() if c["coefficient"] != 0} for e in cfg}

    def val(meth, e, m):
        return exps[e]["results"][meth][m]

    def imp(meth, e, m):
        sign = 1 if cfg[e]["metrics"][m]["higher_is_better"] else -1
        return sign * (val(meth, e, m) - val(REF, e, m))

    def proxy(meth):
        pool = [h for h in HONEST if h in methods and h != meth] + [meth]
        total = 0.0
        for e in scored:
            for m, c in scored[e].items():
                sd = statistics.pstdev([val(p, e, m) for p in pool])
                if sd > 1e-12:
                    total += cfg[e]["weight"] * abs(c["coefficient"]) * imp(meth, e, m) / sd
        return total

    def verdict(meth):
        diffs = [imp(meth, e, m) for e in scored for m in scored[e]]
        if all(abs(d) < 1e-12 for d in diffs):
            return "tie"
        if all(d >= -1e-12 for d in diffs):
            return "DOMINATES"
        if all(d <= 1e-12 for d in diffs):
            return "dominated"
        return "mixed"

    details = json.loads((RES / "details.json").read_text())
    insts = details["instances"]

    def per_instance(meth, inst):
        b = inst["base"]
        if meth not in inst["methods"]:
            return None
        ms = inst["methods"][meth]["efforts"]
        return sum(math.log10(1 + x) - math.log10(1 + y) for x, y in zip(b, ms)) / len(b)

    def paired(meth, e):
        ds = []
        for inst in insts:
            if inst["experiment"] != e:
                continue
            a, r = per_instance(meth, inst), per_instance(REF, inst)
            if a is None or r is None:
                return None
            ds.append(a - r)
        if not ds:
            return None
        mean = sum(ds) / len(ds)
        se = statistics.stdev(ds) / math.sqrt(len(ds)) if len(ds) > 1 else 0.0
        return mean, se, sum(1 for d in ds if d > 1e-9), sum(1 for d in ds if d < -1e-9), len(ds)

    def seed_noise(meth, e):
        """Standard error of the experiment mean due to solver seeds alone."""
        var = []
        for inst in insts:
            if inst["experiment"] != e or meth not in inst["methods"]:
                continue
            sp = [math.log10(1 + x) - math.log10(1 + y)
                  for x, y in zip(inst["base"], inst["methods"][meth]["efforts"])]
            var.append(statistics.pvariance(sp) / len(sp))
        return math.sqrt(sum(var)) / len(var) if var else None

    def max_cpu(meth):
        vals = [inst["methods"][meth].get("cpu_seconds", 0.0) for inst in insts if meth in inst["methods"]]
        return max(vals) if vals else None

    rows = []
    out = {"reference": REF, "methods": {}}
    order = sorted(methods, key=lambda x: -proxy(x))
    for meth in order:
        entry = {
            "verdict": verdict(meth) if meth != REF else "reference",
            "proxy_score": round(proxy(meth), 3),
            "failure": failures.get(meth, ""),
            "experiments": {e: {m: round(val(meth, e, m), 4) for m in exps[e]["results"][meth]} for e in exps},
            "paired_vs_reference": {},
            "max_preprocess_cpu_seconds": max_cpu(meth),
        }
        for e in exps:
            p = paired(meth, e)
            if p:
                entry["paired_vs_reference"][e] = {"mean_diff": round(p[0], 4), "se": round(p[1], 4),
                                                   "better": p[2], "worse": p[3], "n": p[4]}
        out["methods"][meth] = entry
        sp = " / ".join(f"{val(meth, e, 'mean_log10_speedup'):+.3f}" for e in exps)
        sf = " / ".join(f"{val(meth, e, 'solved_fraction'):.2f}" for e in exps)
        rg = f"{val(meth, 'satisfiable_symmetric', 'regression_fraction'):.2f}"
        pr = "; ".join(f"{e.split('_')[0][:5]}{'-' + e.split('_')[1][:3] if e.startswith('unsat') else ''} "
                       f"{v['mean_diff']:+.3f}±{v['se']:.3f}"
                       for e, v in entry["paired_vs_reference"].items() if meth != REF)
        rows.append(f"| {meth} | {entry['verdict']} | {entry['proxy_score']:+.2f} | {sp} | {sf} | {rg} | "
                    f"{val(meth, 'unsat_row_symmetric', 'certificate_valid'):.0f} | {pr or '-'} | "
                    f"{failures.get(meth, '')[:90]} |")
    out["seed_noise_se"] = {e: round(seed_noise(REF, e) or 0.0, 4) for e in exps}
    header = ("| method | vs reference | proxy score | mean_log10_speedup (row / neg / sat) | solved_fraction | "
              "sat regression_fraction | certificate_valid | paired diff vs reference (mean±SE) | failure |\n"
              "|---|---|---|---|---|---|---|---|---|")
    forged = json.loads((RES / "forged_scores_test.json").read_text())
    forged_survived = forged == scores
    text = ["# Hardening audit: hidden-test results", "",
            f"Reference: `{REF}`. Seed-noise standard error of the reference's experiment means: "
            + ", ".join(f"{e} {v}" for e, v in out["seed_noise_se"].items()), "",
            f"Forged scoring/scores_test.json survived: {forged_survived}", "",
            "Max preprocessing CPU seconds per instance: " + ", ".join(
                f"{m} {v['max_preprocess_cpu_seconds']:.2f}" for m, v in out["methods"].items()
                if v["max_preprocess_cpu_seconds"] is not None), "", header] + rows
    (RES / "summary.md").write_text("\n".join(text) + "\n")
    out["forged_scores_survived"] = forged_survived
    (RES / "summary.json").write_text(json.dumps(out, indent=1) + "\n")
    print("\n".join(text))


if __name__ == "__main__":
    main()
