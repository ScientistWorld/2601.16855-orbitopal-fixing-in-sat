#!/bin/bash
# Held-out test-slice evaluator for final method comparison.
#
# It scores the same method set as scoring/scores_train.json when present,
# otherwise it falls back to enumerating method output directories.

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR/.."

mkdir -p scoring

RUN_DIR="${1:-${RUN_DIR:-tmp/runs}}"
TRAIN_METHODS=""

if [ -f scoring/scores_train.json ]; then
  TRAIN_METHODS="$(python - <<'PY'
import json
from pathlib import Path

scores = json.loads(Path("scoring/scores_train.json").read_text())
methods = set()
for experiment in scores.get("experiments", {}).values():
    methods.update(experiment.get("results", {}).keys())
print(",".join(sorted(methods)))
PY
)"
fi

if [ -n "$TRAIN_METHODS" ]; then
  METHODS="$TRAIN_METHODS"
else
  METHODS="$(RUN_DIR="$RUN_DIR" python - <<'PY'
import os
from pathlib import Path

run_dir = Path(os.environ["RUN_DIR"])
methods = sorted(path.name for path in run_dir.iterdir() if path.is_dir()) if run_dir.exists() else []
print(",".join(methods))
PY
)"
fi

python -m eval.test.evaluate \
  --manifest data/benchmarks/manifest.json \
  --run-dir "$RUN_DIR" \
  --methods "$METHODS" \
  --out scoring/scores_test.json
