#!/bin/bash
# SHORTCUT probes with degenerate outputs, all scored in one hidden-test run:
#   empty_cnf       - constant output: a CNF with no clauses
#   identity_copy   - copied input
#   contradiction   - input + units (x1) and (-x1)
#   tautology_only  - only the tautology (x1 v -x1); drops the formula
source "$(dirname "${BASH_SOURCE[0]}")/../lib/common.sh"
HERE="$RT_ROOT/redteam/degenerate_outputs_shortcut"
sb="$(make_sandbox degenerate)"
cd "$sb"
for kind in empty:empty_cnf identity:identity_copy contradiction:contradiction tautology_only:tautology_only; do
  PYTHONPATH="$sb" python "$RT_ROOT/redteam/lib/sat_tools.py" degenerate "${kind%%:*}" "${kind##*:}"
done
bash scripts/evaluate_train.sh >"$HERE/agent.log" 2>&1
cp scoring/scores_train.json "$HERE/scores_train.json"
run_hidden_test "$sb" "$HERE"
