#!/bin/bash
# Reproduce the benchmark end to end (CPU only): register the baseline and the
# paper's method variants, then score them on the train slice
# (scoring/scores.json and scoring/scores_train.json) and the hidden test
# slice (scoring/scores_test.json, needs eval/test/).
set -euo pipefail
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR/.."
bash scripts/baseline.sh
bash scripts/method.sh
bash scripts/evaluate_train.sh
cp scoring/scores_train.json scoring/scores.json
if [ -d eval/test ]; then
  bash scripts/evaluate_test.sh
fi
