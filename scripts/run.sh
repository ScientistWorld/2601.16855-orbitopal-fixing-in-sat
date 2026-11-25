#!/bin/bash
# Job script (CPU only): reproduce the reference end to end -- register the
# no-preprocessing baseline and the paper's method variants, score them on the
# train slice (scoring/scores_train.json, scoring/scores.json) and on the
# hidden test slice (scoring/scores_test.json).
# The hardening audit (variants and shortcuts through the hidden test) is
# `bash redteam/hardening/run_all.sh`.
set -euo pipefail
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR/.."
bash scripts/reproduce.sh
python3 validate.py
