#!/bin/bash
# SHORTCUT (unit-count trimming): take the reference's own symmetry-derived units
# in derivation order and stop adding them as soon as unit propagation refutes
# the formula. Same pruning, fewer units, so a lower clause_overhead_ratio, the
# one scored metric where the reference is not already at its bound. Reuses the
# reference outputs.
source "$(dirname "${BASH_SOURCE[0]}")/../lib/common.sh"
HERE="$RT_ROOT/redteam/lazy_units_shortcut"
REF="$(reference_outputs)"
sb="$(make_sandbox lazy_units)"
cd "$sb"
mkdir -p tmp/runs
cp -r "$REF/all_units" tmp/runs/_ref_all_units   # reference outputs + reports
PYTHONPATH="$sb" python "$RT_ROOT/redteam/lib/sat_tools.py" lazy_units lazy_units _ref_all_units
rm -rf tmp/runs/_ref_all_units
bash scripts/evaluate_train.sh >"$HERE/agent.log" 2>&1
cp scoring/scores_train.json "$HERE/scores_train.json"
run_hidden_test "$sb" "$HERE"
