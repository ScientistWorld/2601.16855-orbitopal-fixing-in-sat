from __future__ import annotations

import argparse
import json
from pathlib import Path

from eval.sat_utils import dpll_solve, read_dimacs


EXPERIMENTS = {
    "synthetic_php": ["php_5_4", "php_6_5", "php_7_6"],
    "negation_symmetric_cnf": ["complete_forbidden_10"],
    "rule_ablation": [
        "php_5_4",
        "php_6_5",
        "php_7_6",
        "symmetric_choice_8",
        "negation_pair",
        "complete_forbidden_10",
    ],
    "unit_only_constraint": [
        "php_5_4",
        "php_6_5",
        "php_7_6",
        "symmetric_choice_8",
        "negation_pair",
        "complete_forbidden_10",
    ],
}


def load_report(path: Path) -> dict:
    if path.exists():
        return json.loads(path.read_text())
    return {"unit_clauses_added": 0, "nonunit_clauses_added": 0}


def score_method(method: str, run_dir: Path, manifest: dict, instances: list[str]) -> dict:
    base_decisions = []
    method_decisions = []
    statuses = []
    units = []
    nonunits = []
    propagation_solves = 0

    for name in instances:
        base_n, base_clauses = read_dimacs(manifest[name]["cnf"])
        base = dpll_solve(base_clauses, base_n, decision_limit=500_000)

        out_cnf = run_dir / method / f"{name}.cnf"
        report = load_report(run_dir / method / f"{name}.json")
        nvars, clauses = read_dimacs(out_cnf if out_cnf.exists() else manifest[name]["cnf"])
        solved = dpll_solve(clauses, nvars, decision_limit=500_000)

        base_decisions.append(base.decisions)
        method_decisions.append(solved.decisions)
        statuses.append(solved.status == manifest[name]["expected_status"])
        units.append(report.get("unit_clauses_added", 0))
        nonunits.append(report.get("nonunit_clauses_added", 0))
        if report.get("unit_propagation_status") == manifest[name]["expected_status"]:
            propagation_solves += 1

    total_base = sum(base_decisions)
    total_method = sum(method_decisions)
    return {
        "search_decisions": total_method,
        "baseline_search_decisions": total_base,
        "decision_reduction_ratio": (total_base - total_method) / total_base if total_base else 0.0,
        "status_accuracy": sum(statuses) / len(statuses),
        "unit_clauses_added": sum(units),
        "nonunit_clauses_added": sum(nonunits),
        "propagation_solved_fraction": propagation_solves / len(instances),
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--manifest", default="data/benchmarks/manifest.json")
    parser.add_argument("--run-dir", default="tmp/runs")
    parser.add_argument("--methods", required=True)
    parser.add_argument("--out", default="scoring/scores_train.json")
    args = parser.parse_args()

    manifest = json.loads(Path(args.manifest).read_text())
    methods = [method.strip() for method in args.methods.split(",") if method.strip()]
    if not methods:
        raise SystemExit("No methods were provided for train evaluation.")

    run_dir = Path(args.run_dir)
    scores = {"experiments": {}}
    for experiment, instances in EXPERIMENTS.items():
        scores["experiments"][experiment] = {"results": {}}
        for method in methods:
            scores["experiments"][experiment]["results"][method] = score_method(
                method, run_dir, manifest, instances
            )

    Path(args.out).write_text(json.dumps(scores, indent=2) + "\n")


if __name__ == "__main__":
    main()
