from __future__ import annotations

import argparse
import json
from collections import Counter
from pathlib import Path

from eval.sat_utils import dpll_solve, read_dimacs, unit_propagate


EXPERIMENTS = {
    "synthetic_php": ["php_5_4", "php_6_5"],
    "negation_symmetric_cnf": ["negation_pair"],
    "rule_ablation": [
        "php_5_4",
        "symmetric_choice_8",
        "negation_pair",
    ],
    "unit_only_constraint": [
        "php_5_4",
        "symmetric_choice_8",
        "negation_pair",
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
    sat_statuses = []
    unit_counts = []
    nonunit_counts = []
    unit_fractions = []
    overhead_ratios = []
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
        if manifest[name]["expected_status"] == "SAT":
            sat_statuses.append(solved.status == "SAT")
        unit_counts.append(structure["unit_clauses_added"])
        nonunit_counts.append(structure["nonunit_clauses_added"])
        unit_fractions.append(structure["unit_clause_fraction"])
        overhead_ratios.append(structure["clause_overhead_ratio"])
        conflict_counts.append(structure["conflicting_unit_variables"])
        if propagation_status == manifest[name]["expected_status"]:
            propagation_solves += 1

    total_base = sum(base_decisions)
    total_method = sum(method_decisions)
    return {
        "search_decisions": total_method,
        "baseline_search_decisions": total_base,
        "decision_reduction_ratio": (total_base - total_method) / total_base if total_base else 0.0,
        "status_accuracy": sum(statuses) / len(statuses),
        "sat_status_accuracy": sum(sat_statuses) / len(sat_statuses) if sat_statuses else 1.0,
        "unit_clauses_added": sum(unit_counts),
        "nonunit_clauses_added": sum(nonunit_counts),
        "unit_clause_fraction": sum(unit_fractions) / len(unit_fractions),
        "clause_overhead_ratio": sum(overhead_ratios) / len(overhead_ratios),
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
