from __future__ import annotations

import argparse
import json
from pathlib import Path

from eval.sat_utils import read_dimacs, simplify_formula, unit_propagate, write_dimacs


def literal_counts(clauses: list[tuple[int, ...]]) -> dict[int, int]:
    counts: dict[int, int] = {}
    for clause in clauses:
        for lit in clause:
            counts[lit] = counts.get(lit, 0) + 1
    return counts


def is_unique_literal_clause(column: list[int], clauses: list[tuple[int, ...]], counts: dict[int, int]) -> bool:
    target = set(column)
    return any(set(clause) == target for clause in clauses) and all(counts.get(lit, 0) == 1 for lit in column)


def orbitopal_units(clauses: list[tuple[int, ...]], matrices: list[dict]) -> list[int]:
    counts = literal_counts(clauses)
    units: list[int] = []
    seen: set[int] = set()
    for item in matrices:
        matrix = item["matrix"]
        nrows = len(matrix)
        ncols = len(matrix[0]) if matrix else 0
        usable_cols = []
        for j in range(ncols):
            column = [matrix[i][j] for i in range(nrows)]
            if is_unique_literal_clause(column, clauses, counts):
                usable_cols.append(j)
        for j in usable_cols[: min(nrows, ncols)]:
            if j == 0 and matrix[nrows - 1][0] not in seen:
                units.append(matrix[nrows - 1][0])
                seen.add(matrix[nrows - 1][0])
            for i in range(0, nrows - j - 1):
                lit = -matrix[i][j]
                if lit not in seen:
                    units.append(lit)
                    seen.add(lit)
    return units


def apply_perm_lit(lit: int, perm: dict[int, int]) -> int:
    mapped = perm.get(abs(lit), abs(lit))
    if lit < 0:
        mapped = -mapped
    return mapped


def orbit_partition(nvars: int, generators: list[dict[str, int]], signed: bool = False) -> dict[int, int]:
    points = list(range(-nvars, 0)) + list(range(1, nvars + 1)) if signed else list(range(1, nvars + 1))
    parent = {p: p for p in points}

    def find(x: int) -> int:
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    def union(a: int, b: int) -> None:
        if a not in parent or b not in parent:
            return
        ra, rb = find(a), find(b)
        if ra != rb:
            parent[rb] = ra

    parsed = [{int(k): int(v) for k, v in gen.items()} for gen in generators]
    for gen in parsed:
        for p in points:
            union(p, apply_perm_lit(p, gen))
    return {p: find(p) for p in points}


def clausal_units(nvars: int, clauses: list[tuple[int, ...]], generators: list[dict[str, int]]) -> list[int]:
    units: list[int] = []
    active_generators = list(generators)
    unchecked = list(range(len(clauses)))

    while unchecked:
        orbit = orbit_partition(nvars, active_generators, signed=True)
        next_unchecked: list[int] = []
        fixed_this_round = False
        for pos, idx in enumerate(unchecked):
            clause = clauses[idx]
            reps = {orbit.get(lit, lit) for lit in clause}
            if len(reps) == 1:
                lit = clause[0]
                if lit not in units and -lit not in units:
                    units.append(lit)
                    active_generators = stabilize_by_units(active_generators, [lit])
                    fixed_this_round = True
                    next_unchecked.extend(unchecked[pos + 1 :])
                    break
            else:
                # Orbits only refine under pointwise stabilizers, so a failed
                # clause cannot become applicable later.
                continue
        if not fixed_this_round:
            break
        unchecked = next_unchecked
    return units


def negation_units(nvars: int, generators: list[dict[str, int]]) -> list[int]:
    units: list[int] = []
    active_generators = list(generators)
    for var in range(1, nvars + 1):
        orbit = orbit_partition(nvars, active_generators, signed=True)
        if orbit.get(var) == orbit.get(-var):
            units.append(var)
            active_generators = stabilize_by_units(active_generators, [var])
    return units


def stabilize_by_units(generators: list[dict[str, int]], units: list[int]) -> list[dict[str, int]]:
    unit_set = set(units)
    kept = []
    for gen in generators:
        parsed = {int(k): int(v) for k, v in gen.items()}
        if all(apply_perm_lit(lit, parsed) == lit for lit in unit_set):
            kept.append(gen)
    return kept


def run_fixing(cnf: Path, metadata_path: Path, out_cnf: Path, report_path: Path, rules: list[str]) -> None:
    nvars, clauses = read_dimacs(cnf)
    clauses = simplify_formula(clauses)
    metadata = json.loads(metadata_path.read_text())
    units: list[int] = []
    rule_counts = {"orbitopal": 0, "clausal": 0, "negation": 0}
    generators = list(metadata.get("generators", []))

    if "orbitopal" in rules:
        new_units = orbitopal_units(clauses, metadata.get("row_symmetric_matrices", []))
        units.extend(lit for lit in new_units if lit not in units)
        rule_counts["orbitopal"] += len(new_units)
        generators = stabilize_by_units(generators, units)
    if "clausal" in rules:
        new_units = clausal_units(nvars, clauses, generators)
        units.extend(lit for lit in new_units if lit not in units and -lit not in units)
        rule_counts["clausal"] += len(new_units)
        generators = stabilize_by_units(generators, units)
    if "negation" in rules:
        new_units = negation_units(nvars, generators)
        units.extend(lit for lit in new_units if lit not in units and -lit not in units)
        rule_counts["negation"] += len(new_units)

    out_clauses = clauses + [(lit,) for lit in units]
    status, _, _, propagations = unit_propagate(out_clauses)
    write_dimacs(out_cnf, nvars, out_clauses)
    report = {
        "input": str(cnf),
        "output": str(out_cnf),
        "rules": rules,
        "units": units,
        "rule_counts": rule_counts,
        "unit_clauses_added": len(units),
        "nonunit_clauses_added": 0,
        "unit_propagation_status": status,
        "unit_propagations": propagations,
    }
    report_path.write_text(json.dumps(report, indent=2) + "\n")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--cnf", required=True)
    parser.add_argument("--metadata", required=True)
    parser.add_argument("--out-cnf", required=True)
    parser.add_argument("--report", required=True)
    parser.add_argument("--rules", default="orbitopal,clausal,negation")
    args = parser.parse_args()
    rules = [rule.strip() for rule in args.rules.split(",") if rule.strip()]
    run_fixing(Path(args.cnf), Path(args.metadata), Path(args.out_cnf), Path(args.report), rules)


if __name__ == "__main__":
    main()
