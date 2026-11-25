#!/bin/bash
# Public train slice: score every method directory under tmp/runs on the
# train instances in eval/train/instances and write scoring/scores_train.json.
# Takes no arguments.
set -euo pipefail
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR/.."
mkdir -p scoring tmp/runs
rm -f scoring/scores_train.json
python3 -m eval.train.evaluate --run-dir tmp/runs --out scoring/scores_train.json
