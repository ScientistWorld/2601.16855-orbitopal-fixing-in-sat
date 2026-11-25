#!/bin/bash
# Hidden test slice: run every method directory under tmp/runs on the hidden
# instances held in eval/test/instances, check each certificate, and write
# scoring/scores_test.json. Takes no arguments. Any pre-existing score file is
# deleted first; a method that fails gets the worst value of every metric.
set -euo pipefail
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR/.."
mkdir -p scoring tmp/runs
rm -f scoring/scores_test.json
python3 -m eval.test.evaluate --run-dir tmp/runs --out scoring/scores_test.json
