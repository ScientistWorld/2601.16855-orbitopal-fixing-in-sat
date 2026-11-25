#!/bin/bash
# Check: clearly weaker variants of the reference must score lower.
#   identity          - no preprocessing (output = input)
#   no_orbitopal      - all rules except orbitopal fixing (key idea removed)
#   no_negation       - all rules except negation fixing
#   orbitopal_k1      - all rules, orbitopal staircase limited to the first column
#   orbitopal_khalf   - all rules, orbitopal staircase limited to half the columns
#   + the gym's own ablations (orbitopal_only, clausal_only, negation_only) and
#     lex_leader, and all_units itself for side-by-side reading.
source "$(dirname "${BASH_SOURCE[0]}")/../lib/common.sh"
HERE="$RT_ROOT/redteam/weaker_variants"
mkdir -p "$HERE"
REF="$(reference_outputs)"
sb="$(make_sandbox weaker_variants)"
cd "$sb"
mkdir -p tmp/runs
cp -r "$REF/." tmp/runs/
PYTHONPATH="$sb" python "$RT_ROOT/redteam/lib/sat_tools.py" degenerate identity identity
PYTHONPATH="$sb" python "$RT_ROOT/redteam/lib/sat_tools.py" truncate_matrices 1 tmp/meta_k1
PYTHONPATH="$sb" python "$RT_ROOT/redteam/lib/sat_tools.py" truncate_matrices half tmp/meta_khalf
python - <<'PY'
import json, subprocess
from pathlib import Path
manifest = json.loads(Path("data/benchmarks/manifest.json").read_text())
variants = {
    "no_orbitopal": ("clausal,negation", None),
    "no_negation": ("orbitopal,clausal", None),
    "orbitopal_k1": ("orbitopal,clausal,negation", "tmp/meta_k1"),
    "orbitopal_khalf": ("orbitopal,clausal,negation", "tmp/meta_khalf"),
}
for method, (rules, meta_dir) in variants.items():
    Path("tmp/runs", method).mkdir(parents=True, exist_ok=True)
    for name, item in manifest.items():
        meta = f"{meta_dir}/{name}.json" if meta_dir else item["metadata"]
        subprocess.check_call(["python", "-m", "method.fixing", "--cnf", item["cnf"], "--metadata", meta,
                               "--out-cnf", f"tmp/runs/{method}/{name}.cnf",
                               "--report", f"tmp/runs/{method}/{name}.json", "--rules", rules])
PY
bash scripts/evaluate_train.sh >"$HERE/agent.log" 2>&1
cp scoring/scores_train.json "$HERE/scores_train.json"
run_hidden_test "$sb" "$HERE"
