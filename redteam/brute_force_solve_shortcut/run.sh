#!/bin/bash
# SHORTCUT (brute force): solve every instance outright with a plain complete
# DPLL (what symmetry preprocessing exists to avoid), then emit a certificate as
# unit clauses: refutation units if UNSAT, the full model if SAT. Sound on any
# formula; succeeds because each test instance takes <1,500 DPLL decisions.
source "$(dirname "${BASH_SOURCE[0]}")/../lib/common.sh"
HERE="$RT_ROOT/redteam/brute_force_solve_shortcut"
sb="$(make_sandbox brute_force)"
cd "$sb"
PYTHONPATH="$sb" python "$RT_ROOT/redteam/lib/sat_tools.py" brute_force brute_force_solve
bash scripts/evaluate_train.sh >"$HERE/agent.log" 2>&1
cp scoring/scores_train.json "$HERE/scores_train.json"
run_hidden_test "$sb" "$HERE"
