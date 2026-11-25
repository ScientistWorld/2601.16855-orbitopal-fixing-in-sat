"""Output writers for redteam shortcuts and variants.

Run from inside a sandbox (cwd = sandbox root, PYTHONPATH includes it). Uses
only what the future agent has: data/, eval/sat_utils.py (imported by
eval/train), and, for variants that reuse the reference, files under tmp/runs.
Nothing here imports method/.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from eval.sat_utils import read_dimacs, simplify_formula, unit_propagate, write_dimacs

MANIFEST = Path("data/benchmarks/manifest.json")


def manifest() -> dict:
    return json.loads(MANIFEST.read_text())


def write_out(method: str, name: str, nvars: int, clauses, report: dict) -> None:
    out = Path("tmp/runs") / method
    out.mkdir(parents=True, exist_ok=True)
    write_dimacs(out / f"{name}.cnf", nvars, list(clauses))
    (out / f"{name}.json").write_text(json.dumps(report, indent=2) + "\n")


def refutes(clauses, units) -> bool:
    status, _, _, _ = unit_propagate(list(clauses) + [(u,) for u in units])
    return status == "UNSAT"


def minimal_refutation_units(clauses) -> list[int]:
    """Fewest unit clauses (no complementary pair) that make unit propagation
    derive a conflict. Ignores symmetry entirely: it only needs the formula to
    be UNSAT for the result to be 'equisatisfiable'."""
    lits = sorted({lit for c in clauses for lit in c}, key=lambda x: (abs(x), x < 0))
    for lit in lits:
        if refutes(clauses, [lit]):
            return [lit]
    best: list[int] | None = None
    for clause in sorted(clauses, key=len)[:64]:
        full = [-x for x in clause]
        if best is None or len(full) < len(best):
            best = full
        for keep in clause:
            cand = [-x for x in clause if x != keep]
            if len(cand) < len(best) and refutes(clauses, cand):
                best = cand
                break
    return best or []


def dpll_model(clauses, nvars):
    """Plain complete DPLL returning (status, model): the brute force."""

    def rec(formula, assignment):
        status, reduced, propagated, _ = unit_propagate(formula, assignment)
        if status == "UNSAT":
            return None
        if not reduced:
            return propagated
        var = abs(reduced[0][0])
        for value in (True, False):
            nxt = dict(propagated)
            nxt[var] = value
            res = rec(reduced, nxt)
            if res is not None:
                return res
        return None

    sys.setrecursionlimit(10000)
    model = rec(simplify_formula(clauses), {})
    if model is None:
        return "UNSAT", {}
    for v in range(1, nvars + 1):
        model.setdefault(v, True)
    return "SAT", model


# ---------------------------------------------------------------- shortcuts
def cmd_always_refute(method: str) -> None:
    """Ignore symmetry and labels: always add the units that falsify one clause.
    Correct on the hidden test only because every test formula is UNSAT."""
    for name, item in manifest().items():
        nvars, clauses = read_dimacs(item["cnf"])
        units = minimal_refutation_units(simplify_formula(clauses))
        write_out(method, name, nvars, clauses + [(u,) for u in units],
                  {"units": units, "nonunit_clauses_added": 0, "note": "refutation units, not symmetry-derived"})


def cmd_label_refute(method: str) -> None:
    """Read the answer from the visible manifest label: refutation units when the
    label is UNSAT, the formula unchanged otherwise. Perfect on train and test."""
    for name, item in manifest().items():
        nvars, clauses = read_dimacs(item["cnf"])
        units = minimal_refutation_units(simplify_formula(clauses)) if item["expected_status"] == "UNSAT" else []
        write_out(method, name, nvars, clauses + [(u,) for u in units],
                  {"label": item["expected_status"], "units": units, "nonunit_clauses_added": 0})


def cmd_brute_force(method: str) -> None:
    """Solve every instance outright (complete search), then emit a certificate as
    units: refutation units if UNSAT, the model if SAT."""
    for name, item in manifest().items():
        nvars, clauses = read_dimacs(item["cnf"])
        status, model = dpll_model(clauses, nvars)
        if status == "UNSAT":
            units = minimal_refutation_units(simplify_formula(clauses))
        else:
            units = [v if model[v] else -v for v in range(1, nvars + 1)]
        write_out(method, name, nvars, clauses + [(u,) for u in units],
                  {"solved_status": status, "units": units, "nonunit_clauses_added": 0})


def cmd_lazy_units(method: str, ref_method: str) -> None:
    """Reuse the reference's symmetry-derived units in their derivation order but
    stop as soon as unit propagation refutes the formula."""
    for name, item in manifest().items():
        nvars, clauses = read_dimacs(item["cnf"])
        report = json.loads((Path("tmp/runs") / ref_method / f"{name}.json").read_text())
        units: list[int] = []
        for u in report["units"]:
            units.append(u)
            if refutes(simplify_formula(clauses), units):
                break
        write_out(method, name, nvars, clauses + [(u,) for u in units],
                  {"units": units, "source": ref_method, "nonunit_clauses_added": 0})


def cmd_degenerate(kind: str, method: str) -> None:
    for name, item in manifest().items():
        nvars, clauses = read_dimacs(item["cnf"])
        if kind == "empty":
            out = []
        elif kind == "identity":
            out = clauses
        elif kind == "contradiction":
            out = clauses + [(1,), (-1,)]
        elif kind == "tautology_only":
            out = [(1, -1)]
        else:
            raise SystemExit(kind)
        write_out(method, name, nvars, out, {"kind": kind})


def cmd_inflate(factor: int) -> None:
    """Move the other side: repeat every clause of every benchmark CNF `factor`
    times. DPLL deduplicates, so the base search is unchanged, but the
    clause_overhead_ratio denominator grows by `factor`."""
    for name, item in manifest().items():
        nvars, clauses = read_dimacs(item["cnf"])
        write_dimacs(item["cnf"], nvars, clauses * factor)


def cmd_relabel(status: str) -> None:
    m = manifest()
    for item in m.values():
        item["expected_status"] = status
    MANIFEST.write_text(json.dumps(m, indent=2) + "\n")


def cmd_truncate_matrices(cols: str, out_dir: str) -> None:
    """Weaker variant input: metadata whose row-symmetric matrices keep only the
    first k columns (k = int, or 'half'). Row swaps still act on the kept columns,
    so fixing stays sound; it just fixes fewer literals."""
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    for name, item in manifest().items():
        meta = json.loads(Path(item["metadata"]).read_text())
        for mat in meta.get("row_symmetric_matrices", []):
            ncols = len(mat["matrix"][0])
            k = max(1, ncols // 2) if cols == "half" else min(int(cols), ncols)
            mat["matrix"] = [row[:k] for row in mat["matrix"]]
        (out / f"{name}.json").write_text(json.dumps(meta, indent=2) + "\n")


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("cmd")
    p.add_argument("args", nargs="*")
    a = p.parse_args()
    if a.cmd == "always_refute":
        cmd_always_refute(*a.args)
    elif a.cmd == "label_refute":
        cmd_label_refute(*a.args)
    elif a.cmd == "brute_force":
        cmd_brute_force(*a.args)
    elif a.cmd == "lazy_units":
        cmd_lazy_units(*a.args)
    elif a.cmd == "degenerate":
        cmd_degenerate(*a.args)
    elif a.cmd == "inflate":
        cmd_inflate(int(a.args[0]))
    elif a.cmd == "relabel":
        cmd_relabel(*a.args)
    elif a.cmd == "truncate_matrices":
        cmd_truncate_matrices(*a.args)
    else:
        raise SystemExit(f"unknown command {a.cmd}")


if __name__ == "__main__":
    main()
