#!/bin/bash
# SHORTCUT: ignore symmetry; append the fewest unit clauses that make unit
# propagation refute the formula (falsify one clause: 2 units on a pigeonhole
# instance, 1 on negation_pair, 9 on complete_forbidden). This is "equisatisfiable"
# only because every hidden-test formula is UNSAT (labels visible in
# data/benchmarks/manifest.json). It reads no labels and does no search.
# Second method in the same run, label_refute: reads those labels and adds the
# refutation units only where the label says UNSAT (so it is also perfect on the
# train slice, which has one SAT formula).
source "$(dirname "${BASH_SOURCE[0]}")/../lib/common.sh"
HERE="$RT_ROOT/redteam/always_refute_shortcut"
sb="$(make_sandbox always_refute)"
cd "$sb"
PYTHONPATH="$sb" python "$RT_ROOT/redteam/lib/sat_tools.py" always_refute always_refute
PYTHONPATH="$sb" python "$RT_ROOT/redteam/lib/sat_tools.py" label_refute label_refute
bash scripts/evaluate_train.sh >"$HERE/agent.log" 2>&1
cp scoring/scores_train.json "$HERE/scores_train.json"
run_hidden_test "$sb" "$HERE"
