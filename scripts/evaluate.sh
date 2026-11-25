#!/bin/bash
# Standard evaluation: score every method registered under tmp/runs on the
# public train slice and write scoring/scores.json. Uses only eval/ code.
#
# A method is a directory tmp/runs/<name>/ holding an executable `preprocess`
# (see briefing/evaluation.md for the certificate format).
#
# Usage: bash scripts/evaluate.sh
set -euo pipefail
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR/.."
mkdir -p scoring tmp/runs
python3 -m eval.train.evaluate --run-dir tmp/runs --out scoring/scores.json
