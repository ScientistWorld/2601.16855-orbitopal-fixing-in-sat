from __future__ import annotations

import argparse
import json
from collections import Counter
from pathlib import Path

from eval.sat_utils import dpll_solve, read_dimacs, unit_propagate


EXPERIMENTS = {
    "synthetic_php": ["php_5_4", "php_6_5"],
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


def added_clauses(
    base_clauses: list[tuple[int, ...]], out_clauses: list[tuple[int, ...]]
) -> Counter[tuple[int, ...]]:
    base = Counter(canonical_clause(clause) for clause in base_clauses)
    out = Counter(canonical_clause(clause) for clause in out_clauses)
    return out - base


def structural_metrics(base_clauses: list[tuple[int, ...]], out_clauses: list[tuple[int, ...]]) -> dict:
    added = added_clauses(base_clauses, out_clauses)
    unit_count = 0
    nonunit_count = 0
    unit_literals: list[int] = []
    for clause, count in added.items():
        if len(clause) == 1:
            unit_count += count
            unit_literals.extend([clause[0]] * count)
        else:
            nonunit_count += count

    added_total = unit_count + nonunit_count
    conflicting_vars = {abs(lit) for lit in unit_literals if -lit in unit_literals}
    return {
        "unit_clauses_added": unit_count,
        "nonunit_clauses_added": nonunit_count,
        "unit_clause_fraction": unit_count / added_total if added_total else 1.0,
        "clause_overhead_ratio": added_total / len(base_clauses) if base_clauses else 0.0,
        "conflicting_unit_variables": len(conflicting_vars),
    }


def score_method(method: str, run_dir: Path, manifest: dict, instances: list[str]) -> dict:
    base_decisions = []
    method_decisions = []
    statuses = []
    unit_counts = []
    nonunit_counts = []
    base_clause_counts = []
    conflict_counts = []
    propagation_solves = 0

    for name in instances:
        base_n, base_clauses = read_dimacs(manifest[name]["cnf"])
        base = dpll_solve(base_clauses, base_n, decision_limit=500_000)

        out_cnf = run_dir / method / f"{name}.cnf"
        if not out_cnf.exists():
            raise FileNotFoundError(f"Missing method output for {method}: {out_cnf}")
        nvars, clauses = read_dimacs(out_cnf)
        solved = dpll_solve(clauses, nvars, decision_limit=500_000)
        structure = structural_metrics(base_clauses, clauses)
        propagation_status, _, _, _ = unit_propagate(clauses)

        base_decisions.append(base.decisions)
        method_decisions.append(solved.decisions)
        statuses.append(solved.status == manifest[name]["expected_status"])
        unit_counts.append(structure["unit_clauses_added"])
        nonunit_counts.append(structure["nonunit_clauses_added"])
        base_clause_counts.append(len(base_clauses))
        conflict_counts.append(structure["conflicting_unit_variables"])
        if propagation_status == manifest[name]["expected_status"]:
            propagation_solves += 1

    total_base = sum(base_decisions)
    total_method = sum(method_decisions)
    total_units = sum(unit_counts)
    total_nonunits = sum(nonunit_counts)
    total_added = total_units + total_nonunits
    total_base_clauses = sum(base_clause_counts)
    return {
        "search_decisions": total_method,
        "baseline_search_decisions": total_base,
        "decision_reduction_ratio": (total_base - total_method) / total_base if total_base else 0.0,
        "status_accuracy": sum(statuses) / len(statuses),
        "unit_clauses_added": total_units,
        "nonunit_clauses_added": total_nonunits,
        "unit_clause_fraction": total_units / total_added if total_added else 1.0,
        "clause_overhead_ratio": total_added / total_base_clauses if total_base_clauses else 0.0,
        "conflicting_unit_variables": sum(conflict_counts),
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
    scores = {"slice": "train", "experiments": {}}
    for experiment, instances in EXPERIMENTS.items():
        scores["experiments"][experiment] = {"results": {}}
        for method in methods:
            scores["experiments"][experiment]["results"][method] = score_method(
                method, run_dir, manifest, instances
            )

    Path(args.out).write_text(json.dumps(scores, indent=2) + "\n")


if __name__ == "__main__":
    main()
