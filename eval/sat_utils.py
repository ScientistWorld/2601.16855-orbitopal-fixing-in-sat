from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import time


Clause = tuple[int, ...]
Formula = list[Clause]


@dataclass
class SolverStats:
    status: str
    decisions: int
    propagations: int
    conflicts: int
    elapsed_sec: float


def read_dimacs(path: str | Path) -> tuple[int, Formula]:
    nvars = 0
    clauses: Formula = []
    for raw in Path(path).read_text().splitlines():
        line = raw.strip()
        if not line or line.startswith("c"):
            continue
        if line.startswith("p cnf"):
            parts = line.split()
            nvars = int(parts[2])
            continue
        lits = [int(x) for x in line.split()]
        if lits and lits[-1] == 0:
            lits = lits[:-1]
        if lits:
            clauses.append(tuple(lits))
    return nvars, clauses


def write_dimacs(path: str | Path, nvars: int, clauses: Formula) -> None:
    lines = [f"p cnf {nvars} {len(clauses)}"]
    lines.extend(" ".join(str(lit) for lit in clause) + " 0" for clause in clauses)
    Path(path).write_text("\n".join(lines) + "\n")


def simplify_formula(clauses: Formula) -> Formula:
    simplified: set[Clause] = set()
    for clause in clauses:
        lits = set(clause)
        if any(-lit in lits for lit in lits):
            continue
        simplified.add(tuple(sorted(lits, key=lambda x: (abs(x), x < 0))))
    return sorted(simplified, key=lambda c: (len(c), c))


def unit_propagate(clauses: Formula, assignment: dict[int, bool] | None = None) -> tuple[str, Formula, dict[int, bool], int]:
    assignment = dict(assignment or {})
    formula = [list(clause) for clause in clauses]
    propagations = 0
    changed = True
    while changed:
        changed = False
        next_formula: list[list[int]] = []
        for clause in formula:
            satisfied = False
            reduced: list[int] = []
            for lit in clause:
                var = abs(lit)
                val = assignment.get(var)
                if val is None:
                    reduced.append(lit)
                elif val == (lit > 0):
                    satisfied = True
                    break
            if satisfied:
                continue
            if not reduced:
                return "UNSAT", [], assignment, propagations
            next_formula.append(reduced)
        formula = next_formula
        units = [clause[0] for clause in formula if len(clause) == 1]
        for lit in units:
            var = abs(lit)
            val = lit > 0
            old = assignment.get(var)
            if old is not None and old != val:
                return "UNSAT", [], assignment, propagations
            if old is None:
                assignment[var] = val
                propagations += 1
                changed = True
    return "UNKNOWN", [tuple(clause) for clause in formula], assignment, propagations


def dpll_solve(clauses: Formula, nvars: int, decision_limit: int = 1_000_000) -> SolverStats:
    start = time.perf_counter()
    decisions = 0
    propagations = 0
    conflicts = 0

    def choose_var(formula: Formula, assignment: dict[int, bool]) -> int | None:
        counts: dict[int, int] = {}
        for clause in formula:
            for lit in clause:
                var = abs(lit)
                if var not in assignment:
                    counts[var] = counts.get(var, 0) + 1
        if not counts:
            for var in range(1, nvars + 1):
                if var not in assignment:
                    return var
            return None
        return max(counts, key=lambda var: (counts[var], -var))

    def rec(formula: Formula, assignment: dict[int, bool]) -> str:
        nonlocal decisions, propagations, conflicts
        status, reduced, propagated, props = unit_propagate(formula, assignment)
        propagations += props
        if status == "UNSAT":
            conflicts += 1
            return "UNSAT"
        if not reduced:
            return "SAT"
        var = choose_var(reduced, propagated)
        if var is None:
            return "SAT"
        for value in (True, False):
            decisions += 1
            if decisions > decision_limit:
                return "LIMIT"
            nxt = dict(propagated)
            nxt[var] = value
            result = rec(reduced, nxt)
            if result in {"SAT", "LIMIT"}:
                return result
        return "UNSAT"

    status = rec(simplify_formula(clauses), {})
    return SolverStats(status, decisions, propagations, conflicts, time.perf_counter() - start)
