#!/bin/bash
# Run a baseline method from the paper.
#
# Baselines are simple reference methods the paper compares against. 
# Implement this only if applicable, i.e. the paper has baselines.
# You do not need to implement all baselines to begin — 
# just enough to validate that the evaluation pipeline works 
# and provide a reference point. You can decide to expand more baselines later.
# Each baseline must be actually run and scored through evaluate.sh
# so the numbers are verified, not self-reported.
# You can decide what this baseline script should do yourself.
#
# Usage:
#   bash scripts/baseline.sh <name>

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR/.."

python -m data.generate_benchmarks --out data/benchmarks
mkdir -p tmp/runs/lex_leader

python - <<'PY'
import json
import subprocess
from pathlib import Path

manifest = json.loads(Path("data/benchmarks/manifest.json").read_text())
for name, item in manifest.items():
    subprocess.check_call([
        "python", "-m", "baseline.lex_leader",
        "--cnf", item["cnf"],
        "--metadata", item["metadata"],
        "--out-cnf", f"tmp/runs/lex_leader/{name}.cnf",
        "--report", f"tmp/runs/lex_leader/{name}.json",
    ])
PY

bash scripts/evaluate.sh lex_leader
