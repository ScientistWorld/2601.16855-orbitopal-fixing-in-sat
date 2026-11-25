#!/bin/bash
# Job script (CPU only): reproduce the reference end to end, then run the
# hardening audit (reference, variants and shortcuts through the hidden test).
set -euo pipefail
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR/.."
echo "cpus: $(python3 -c 'import os; print(len(os.sched_getaffinity(0)))')"
start=$(date +%s)
bash scripts/reproduce.sh
echo "reproduce took $(( $(date +%s) - start ))s"
start=$(date +%s)
bash redteam/hardening/run_all.sh
echo "audit took $(( $(date +%s) - start ))s"
python3 validate.py || true
