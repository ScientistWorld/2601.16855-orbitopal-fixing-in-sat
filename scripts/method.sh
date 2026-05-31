#!/bin/bash
# Run the paper's proposed method.
#
# This script trains/runs the paper's method using code in method/.
#
# Usage:
#   bash scripts/method.sh

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR/.."

python -m data.generate_benchmarks --out data/benchmarks
mkdir -p tmp/runs/all_units tmp/runs/orbitopal_only tmp/runs/clausal_only tmp/runs/negation_only

python - <<'PY'
import json
import subprocess
from pathlib import Path

manifest = json.loads(Path("data/benchmarks/manifest.json").read_text())
methods = {
    "all_units": "orbitopal,clausal,negation",
    "orbitopal_only": "orbitopal",
    "clausal_only": "clausal",
    "negation_only": "negation",
}
for method, rules in methods.items():
    for name, item in manifest.items():
        subprocess.check_call([
            "python", "-m", "method.fixing",
            "--cnf", item["cnf"],
            "--metadata", item["metadata"],
            "--out-cnf", f"tmp/runs/{method}/{name}.cnf",
            "--report", f"tmp/runs/{method}/{name}.json",
            "--rules", rules,
        ])
PY

bash scripts/evaluate.sh all_units,orbitopal_only,clausal_only,negation_only
