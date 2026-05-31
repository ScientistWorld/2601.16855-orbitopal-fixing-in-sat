from __future__ import annotations

import argparse
import json
from collections import Counter
from pathlib import Path

from eval.sat_utils import dpll_solve, read_dimacs, unit_propagate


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


def canonical_clause(clause: tuple[int, ...]) -> tuple[int, ...]:
    return tuple(sorted(clause, key=lambda lit: (abs(lit), lit < 0)))


def added_clause_counts(base_clauses: list[tuple[int, ...]], out_clauses: list[tuple[int, ...]]) -> tuple[int, int]:
    base = Counter(canonical_clause(clause) for clause in base_clauses)
    out = Counter(canonical_clause(clause) for clause in out_clauses)
    added = out - base
    unit_count = 0
    nonunit_count = 0
    for clause, count in added.items():
        if len(clause) == 1:
            unit_count += count
        else:
            nonunit_count += count
    return unit_count, nonunit_count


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
        nvars, clauses = read_dimacs(out_cnf if out_cnf.exists() else manifest[name]["cnf"])
        solved = dpll_solve(clauses, nvars, decision_limit=500_000)
        unit_count, nonunit_count = added_clause_counts(base_clauses, clauses)
        propagation_status, _, _, _ = unit_propagate(clauses)

        base_decisions.append(base.decisions)
        method_decisions.append(solved.decisions)
        statuses.append(solved.status == manifest[name]["expected_status"])
        units.append(unit_count)
        nonunits.append(nonunit_count)
        if propagation_status == manifest[name]["expected_status"]:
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
    parser.add_argument("--out", default="scoring/scores_test.json")
    args = parser.parse_args()

    manifest = json.loads(Path(args.manifest).read_text())
    methods = [method.strip() for method in args.methods.split(",") if method.strip()]
    if not methods:
        raise SystemExit("No methods were provided for test evaluation.")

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
