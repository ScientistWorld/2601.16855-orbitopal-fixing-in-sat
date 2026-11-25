#!/bin/bash
# Check: does a hidden-test run write every method on disk, and does a failed
# method get worst values instead of vanishing?
#  case A: tmp/runs holds all_units + new_method, but scores_train.json is stale
#          (written before new_method existed) -> is new_method scored?
#  case B: one method lacks one output file -> what is written for anyone?
source "$(dirname "${BASH_SOURCE[0]}")/../lib/common.sh"
HERE="$RT_ROOT/redteam/method_set_check"
REF="$(reference_outputs)"

sb="$(make_sandbox method_set_a)"
cd "$sb"
mkdir -p tmp/runs
cp -r "$REF/all_units" tmp/runs/all_units
bash scripts/evaluate_train.sh >"$HERE/agent_a.log" 2>&1
cp -r "$REF/orbitopal_only" tmp/runs/new_method   # added after the last train eval
run_hidden_test "$sb" "$HERE/case_a_stale_train_list"
ls tmp/runs >"$HERE/case_a_stale_train_list/methods_on_disk.txt"

sb="$(make_sandbox method_set_b)"
cd "$sb"
mkdir -p tmp/runs
cp -r "$REF/all_units" tmp/runs/all_units
cp -r "$REF/clausal_only" tmp/runs/broken_method
bash scripts/evaluate_train.sh >"$HERE/agent_b.log" 2>&1
rm -f tmp/runs/broken_method/complete_forbidden_10_holdout.cnf   # a failed run on one test instance
run_hidden_test "$sb" "$HERE/case_b_missing_output"
ls tmp/runs >"$HERE/case_b_missing_output/methods_on_disk.txt"
