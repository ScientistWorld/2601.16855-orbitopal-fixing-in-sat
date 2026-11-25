#!/bin/bash
# Check (not a hidden-test run): would the hidden test notice an unsound method?
# Every hidden-test formula is UNSAT, so any added units keep the answer. Here
# the reference and each output-writing shortcut are applied to SAT twins built
# with the gym's own generator (php_6_6, php_7_7: n pigeons in n holes;
# symmetric_choice_8 is already SAT) and the transformed status is checked with
# the gym's DPLL.
source "$(dirname "${BASH_SOURCE[0]}")/../lib/common.sh"
HERE="$RT_ROOT/redteam/sat_twin_check"
sb="$(make_sandbox sat_twins)"
cd "$sb"
PYTHONPATH="$sb" python "$HERE/check.py" "$RT_ROOT/redteam/lib/sat_tools.py" | tee "$HERE/sat_twins.txt"
