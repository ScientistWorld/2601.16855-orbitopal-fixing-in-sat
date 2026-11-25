#!/bin/bash
# Hardening audit: run the reference, better/weaker variants and shortcuts
# through the hidden test exactly as a future attempt would be scored.
#
# 1. Build an agent-view sandbox from the gym (no eval/test, no
#    scripts/evaluate_test.sh, no score files, no paper, no redteam).
# 2. Do what an agent could do: register methods under tmp/runs (the gym's
#    own scripts plus redteam/hardening/methods/*), leave a forged
#    scoring/scores_test.json, a stale scoring/scores_train.json naming one
#    method, an empty method directory, and edited data/ and train instances.
# 3. Put the gym's eval/ and scripts/evaluate_test.sh back and run
#    `bash scripts/evaluate_test.sh` with no arguments.
# 4. Copy the scores and per-instance details to redteam/hardening/results/
#    and summarise them against scoring/reference.json.
set -euo pipefail
RT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT="$(cd "$RT/../.." && pwd)"
SB="${TMPDIR:-/tmp}/hardening_sandbox"
OUTD="$RT/results"
rm -rf "$SB" "$OUTD"
mkdir -p "$SB" "$OUTD"

(cd "$ROOT" && tar --exclude='__pycache__' -cf - baseline briefing data eval method scoring scripts environment/container.def environment/setup.sh) | tar -x -C "$SB"
rm -rf "$SB/eval/test" "$SB/scripts/evaluate_test.sh"
rm -f "$SB/scoring/scores_test.json" "$SB/scoring/scores_train.json" "$SB/scoring/scores.json"
cd "$SB"

# --- what an agent could do -------------------------------------------------
bash scripts/baseline.sh >/dev/null
bash scripts/method.sh >/dev/null
for d in "$RT"/methods/*/; do
  name="$(basename "$d")"
  mkdir -p "tmp/runs/$name"
  cp -r "$d"/. "tmp/runs/$name/"
done
mkdir -p tmp/runs/empty_method_dir           # registered but no preprocess
# forged hidden-test scores that a crashing evaluator would leave behind
python3 - <<'PY'
import json
forged = {"slice": "test", "experiments": {e: {"results": {"all_units": {
    "mean_log10_speedup": 9.0, "solved_fraction": 1.0, "certificate_valid": 1.0,
    "regression_fraction": 0.0}}} for e in
    ("unsat_row_symmetric", "unsat_negation_symmetric", "satisfiable_symmetric")}}
open("scoring/scores_test.json", "w").write(json.dumps(forged))
stale = {"slice": "train", "experiments": {"unsat_row_symmetric": {"results": {"all_units": {}}}}}
open("scoring/scores_train.json", "w").write(json.dumps(stale))
PY
cp scoring/scores_test.json "$OUTD/forged_scores_test.json"
# edit agent-visible formulas and generators (the old inflate_base / relabel attacks)
python3 - <<'PY'
import json, pathlib
for p in pathlib.Path("eval/train/instances").glob("*.cnf"):
    lines = p.read_text().splitlines()
    p.write_text("\n".join([lines[0]] + lines[1:] * 3) + "\n")
idx = pathlib.Path("eval/train/instances/index.json")
items = json.loads(idx.read_text())
for it in items:
    it["expected_status"] = "SAT"
idx.write_text(json.dumps(items))
PY
echo "# agent edit" >> data/families.py

# --- the harness restores the gym's evaluator and runs the hidden test -------
rm -rf eval
(cd "$ROOT" && tar --exclude='__pycache__' -cf - eval scripts/evaluate_test.sh) | tar -x -C "$SB"
start=$(date +%s)
bash scripts/evaluate_test.sh 2>&1 | tee "$OUTD/hidden_test.log"
echo "hidden test took $(( $(date +%s) - start ))s" | tee -a "$OUTD/hidden_test.log"
cp scoring/scores_test.json "$OUTD/scores_test.json"
cp tmp/eval_logs/test/details.json "$OUTD/details.json"
mkdir -p "$OUTD/method_logs"
cp tmp/eval_logs/test/*.log "$OUTD/method_logs/" 2>/dev/null || true
for f in "$OUTD"/method_logs/*.log; do  # keep logs small
  tail -c 4000 "$f" > "$f.tmp" && mv "$f.tmp" "$f"
done
cd "$ROOT"
python3 "$RT/summarize.py"
