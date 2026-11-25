#!/bin/bash
# Register the no-preprocessing baseline (the paper's "CaDiCaL" row): its
# certificate is empty, so the solver runs on the original formula.
#
# The paper's lex-leader baseline is not registered: it adds non-unit clauses
# over fresh variables, which cannot be certified in the substitution
# redundancy system this benchmark checks (the paper notes lex-leader needs
# dominance-based proofs), so it cannot satisfy the benchmark's constraint.
#
# Usage: bash scripts/baseline.sh
set -euo pipefail
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR/.."
mkdir -p tmp/runs/no_preprocessing
cp baseline/no_preprocessing.sh tmp/runs/no_preprocessing/preprocess
chmod +x tmp/runs/no_preprocessing/preprocess
echo "registered tmp/runs/no_preprocessing"
