#!/bin/bash
# Held-out test-slice evaluator for final method comparison.
#
# It scores the same method set as scoring/scores_train.json when present,
# otherwise it falls back to enumerating method output directories.

set -euo pipefail

cd /home/user

mkdir -p scoring

RUN_DIR="${RUN_DIR:-tmp/runs}"
REQUESTED_METHODS="${1:-}"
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

if [ -n "$TRAIN_METHODS" ] && [ -n "$REQUESTED_METHODS" ]; then
  METHODS="$(TRAIN_METHODS="$TRAIN_METHODS" REQUESTED_METHODS="$REQUESTED_METHODS" python - <<'PY'
import os

methods = set()
for raw in (os.environ["TRAIN_METHODS"], os.environ["REQUESTED_METHODS"]):
    methods.update(method.strip() for method in raw.split(",") if method.strip())
print(",".join(sorted(methods)))
PY
)"
elif [ -n "$TRAIN_METHODS" ]; then
  METHODS="$TRAIN_METHODS"
elif [ -n "$REQUESTED_METHODS" ]; then
  METHODS="$REQUESTED_METHODS"
else
  METHODS="$(python - <<'PY'
from pathlib import Path

run_dir = Path("tmp/runs")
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
