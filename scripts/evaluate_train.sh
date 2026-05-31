#!/bin/bash
# Visible train-slice evaluator for future improvement agents.
#
# This mirrors scripts/evaluate.sh: it reads method outputs under tmp/runs
# and writes a scoring JSON without importing method/.

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR/.."

mkdir -p scoring

RUN_DIR="${1:-${RUN_DIR:-tmp/runs}}"

METHODS="$(RUN_DIR="$RUN_DIR" python - <<'PY'
import os
from pathlib import Path

run_dir = Path(os.environ["RUN_DIR"])
methods = sorted(path.name for path in run_dir.iterdir() if path.is_dir()) if run_dir.exists() else []
print(",".join(methods))
PY
)"

python -m eval.train.evaluate \
  --manifest data/benchmarks/manifest.json \
  --run-dir "$RUN_DIR" \
  --methods "$METHODS" \
  --out scoring/scores_train.json
