#!/bin/bash
# TEMPORARY (redteam iteration): run the whole gym audit. Restored after the job.
set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR/.."

export RT_WORK="$PWD/tmp/redteam_work"
bash redteam/run_all.sh 2>&1 | tee redteam/run_all.log
