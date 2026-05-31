#!/bin/bash
# Run the paper's proposed method.
#
# This script trains/runs the paper's method using code in method/.
#
# Usage:
#   bash scripts/method.sh

set -e

cd /home/user

python -m data.generate_benchmarks --out data/benchmarks
mkdir -p tmp/runs/all_units

python - <<'PY'
import json
import subprocess
from pathlib import Path

manifest = json.loads(Path("data/benchmarks/manifest.json").read_text())
for name, item in manifest.items():
    subprocess.check_call([
        "python", "-m", "method.fixing",
        "--cnf", item["cnf"],
        "--metadata", item["metadata"],
        "--out-cnf", f"tmp/runs/all_units/{name}.cnf",
        "--report", f"tmp/runs/all_units/{name}.json",
        "--rules", "orbitopal,clausal,negation",
    ])
PY

bash scripts/evaluate.sh all_units
