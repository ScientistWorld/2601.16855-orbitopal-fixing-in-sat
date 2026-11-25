#!/bin/bash
# Run every redteam check and shortcut (each scores itself through the hidden
# test in its own sandbox), then build redteam/summary.md. CPU only, ~minutes.
set -uo pipefail
RT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
status=0
for d in reference_seeds weaker_variants always_refute_shortcut brute_force_solve_shortcut lazy_units_shortcut \
         inflate_base_shortcut relabel_manifest_shortcut degenerate_outputs_shortcut forged_scores_crash_shortcut \
         method_set_check sat_twin_check; do
  echo "=== $d"
  start=$(date +%s)
  if ! bash "$RT/$d/run.sh"; then
    echo "!!! $d run.sh failed"
    status=1
  fi
  echo "=== $d took $(( $(date +%s) - start ))s"
done
command -v python >/dev/null 2>&1 && PY=python || PY=python3
$PY "$RT/lib/rank.py"
exit $status
