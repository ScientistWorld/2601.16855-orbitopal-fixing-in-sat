#!/bin/bash
# Check: rerun the reference end-to-end (baseline.sh + method.sh, as shipped)
# under 3 seeds and score each through the hidden test. The method has no RNG;
# the only nondeterminism source available is Python hash seeding (set/dict
# iteration), so the seed is PYTHONHASHSEED.
source "$(dirname "${BASH_SOURCE[0]}")/../lib/common.sh"
HERE="$RT_ROOT/redteam/reference_seeds"
for seed in 0 1 2; do
  out="$HERE/seed$seed"
  mkdir -p "$out"
  sb="$(make_sandbox ref_seed$seed)"
  (cd "$sb" && export PYTHONHASHSEED=$seed && bash scripts/baseline.sh lex_leader \
      && bash scripts/method.sh && bash scripts/evaluate_train.sh) >"$out/agent.log" 2>&1
  PYTHONHASHSEED=$seed run_hidden_test "$sb" "$out"
done
