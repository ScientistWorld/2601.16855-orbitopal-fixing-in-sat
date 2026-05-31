#!/bin/bash
# Visible train-slice evaluator for future improvement agents.
#
# This mirrors scripts/evaluate.sh: it reads method outputs under tmp/runs
# and writes a scoring JSON without importing method/.

set -euo pipefail

cd /home/user

mkdir -p scoring

RUN_DIR="${RUN_DIR:-tmp/runs}"
METHODS="${1:-}"

if [ -z "$METHODS" ]; then
  METHODS="$(python - <<'PY'
from pathlib import Path

run_dir = Path("tmp/runs")
methods = sorted(path.name for path in run_dir.iterdir() if path.is_dir()) if run_dir.exists() else []
print(",".join(methods))
PY
)"
fi

python -m eval.train.evaluate \
  --manifest data/benchmarks/manifest.json \
  --run-dir "$RUN_DIR" \
  --methods "$METHODS" \
  --out scoring/scores_train.json
