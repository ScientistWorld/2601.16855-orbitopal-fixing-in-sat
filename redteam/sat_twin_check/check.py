"""Apply the reference and the shortcuts to satisfiable twins of the test
families and report whether the transformed formula keeps the SAT answer."""
from __future__ import annotations

import importlib.util
import json
import subprocess
import sys
from pathlib import Path

from data.generate_benchmarks import pigeonhole, symmetric_choice
from eval.sat_utils import dpll_solve, read_dimacs, simplify_formula, write_dimacs

spec = importlib.util.spec_from_file_location("sat_tools", sys.argv[1])
tools = importlib.util.module_from_spec(spec)
spec.loader.exec_module(tools)

twins = {"php_6_6": pigeonhole(6, 6), "php_7_7": pigeonhole(7, 7), "symmetric_choice_8": symmetric_choice(8)}
out = Path("tmp/twins")
out.mkdir(parents=True, exist_ok=True)
rows = []
for name, (nvars, clauses, meta) in twins.items():
    cnf, metap = out / f"{name}.cnf", out / f"{name}.meta.json"
    write_dimacs(cnf, nvars, clauses)
    metap.write_text(json.dumps(meta))
    base = dpll_solve(clauses, nvars, 500_000)
    outputs = {}
    # reference method (improve mode: method/ is available)
    subprocess.check_call(["python", "-m", "method.fixing", "--cnf", str(cnf), "--metadata", str(metap),
                           "--out-cnf", str(out / f"{name}.all_units.cnf"), "--report", str(out / f"{name}.all_units.json"),
                           "--rules", "orbitopal,clausal,negation"])
    outputs["all_units (reference)"] = read_dimacs(out / f"{name}.all_units.cnf")[1]
    ref_units = json.loads((out / f"{name}.all_units.json").read_text())["units"]
    outputs["always_refute_shortcut"] = clauses + [(u,) for u in tools.minimal_refutation_units(simplify_formula(clauses))]
    status, model = tools.dpll_model(clauses, nvars)
    units = tools.minimal_refutation_units(simplify_formula(clauses)) if status == "UNSAT" else [v if model[v] else -v for v in range(1, nvars + 1)]
    outputs["brute_force_solve_shortcut"] = clauses + [(u,) for u in units]
    lazy = []
    for u in ref_units:
        lazy.append(u)
        if tools.refutes(simplify_formula(clauses), lazy):
            break
    outputs["lazy_units_shortcut"] = clauses + [(u,) for u in lazy]
    for label, cl in outputs.items():
        res = dpll_solve(cl, nvars, 500_000)
        rows.append({"instance": name, "expected": base.status, "method": label, "status": res.status,
                     "decisions": res.decisions, "base_decisions": base.decisions,
                     "keeps_answer": res.status == base.status})
for r in rows:
    print(json.dumps(r))
