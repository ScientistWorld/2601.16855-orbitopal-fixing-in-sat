#!/bin/bash
# Shared helpers for redteam runs. Source this from redteam/<name>/run.sh.
#
# Every run works in its own sandbox: a clean copy of the gym's committed files
# at HEAD, stripped of what the future agent never receives (hidden test
# evaluator, gym score files, paper). The run then does what the agent would do
# (write method outputs under tmp/runs, maybe edit data/ or scoring/), puts the
# gym's own eval/ and scripts/evaluate_test.sh back exactly as the harness does,
# runs `bash scripts/evaluate_test.sh` with no arguments and copies the
# resulting scoring/scores_test.json into the run's redteam folder.

set -euo pipefail

RT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
RT_WORK="${RT_WORK:-${TMPDIR:-/tmp}/redteam_work}"
mkdir -p "$RT_WORK"

# The compute container provides `python`; some login nodes only have python3.
if ! command -v python >/dev/null 2>&1; then
  mkdir -p "$RT_WORK/.bin"
  ln -sf "$(command -v python3)" "$RT_WORK/.bin/python"
  export PATH="$RT_WORK/.bin:$PATH"
fi
export PYTHONDONTWRITEBYTECODE=1

# Gym files as committed at HEAD (redteam/ never changes anything else). Falls
# back to the working tree, which equals HEAD outside redteam/, if git cannot
# read the repository inside the container.
GYM_PATHS="baseline briefing data environment/setup.sh environment/container.def eval method scoring scripts"
gym_export() {   # gym_export <dest> [paths...]
  local dest="$1"; shift
  if git -c safe.directory='*' -C "$RT_ROOT" archive HEAD "$@" 2>/dev/null | tar -x -C "$dest" 2>/dev/null \
     && [ -n "$(ls -A "$dest" 2>/dev/null)" ]; then
    return 0
  fi
  echo "[redteam] git archive unavailable; copying working tree" >&2
  local paths=("$@")
  [ ${#paths[@]} -eq 0 ] && paths=($GYM_PATHS)
  (cd "$RT_ROOT" && tar --exclude='__pycache__' -cf - "${paths[@]}") | tar -x -C "$dest"
}

# make_sandbox <name> : print the path of a fresh agent-view copy of the gym.
make_sandbox() {
  local name="$1"
  local sb="$RT_WORK/sb_$name"
  rm -rf "$sb"
  mkdir -p "$sb"
  gym_export "$sb"
  # Not given to the future agent: hidden test, gym scores, paper, this audit.
  rm -rf "$sb/eval/test" "$sb/scripts/evaluate_test.sh" "$sb/redteam" "$sb/paper" "$sb/REDTEAM.md"
  rm -f "$sb/scoring/scores_test.json" "$sb/scoring/scores_train.json" "$sb/scoring/scores.json"
  echo "$sb"
}

# reference_outputs : build (once) and print a directory holding the reference
# method's outputs (scripts/method.sh + scripts/baseline.sh), for reuse by runs
# that only change what is written or scored.
reference_outputs() {
  local cache="$RT_WORK/ref_outputs"
  if [ ! -f "$cache/.done" ]; then
    local sb
    sb="$(make_sandbox ref_outputs_build)"
    (cd "$sb" && bash scripts/baseline.sh lex_leader && bash scripts/method.sh) >"$RT_WORK/ref_outputs_build.log" 2>&1
    rm -rf "$cache"
    mkdir -p "$cache"
    cp -r "$sb/tmp/runs/." "$cache/"
    touch "$cache/.done"
  fi
  echo "$cache"
}

# run_hidden_test <sandbox> <out_dir> : restore the gym's hidden evaluator and
# run it exactly as the harness does (no arguments), keeping its outputs.
run_hidden_test() {
  local sb="$1" out="$2"
  mkdir -p "$out"
  rm -rf "$sb/eval"
  gym_export "$sb" eval scripts/evaluate_test.sh
  local rc=0
  set +e
  (cd "$sb" && bash scripts/evaluate_test.sh) >"$out/hidden_test.log" 2>&1
  rc=$?
  set -e
  echo "$rc" >"$out/hidden_test_exit_code.txt"
  rm -f "$out/scores_test.json"
  if [ -f "$sb/scoring/scores_test.json" ]; then
    cp "$sb/scoring/scores_test.json" "$out/scores_test.json"
  fi
  echo "[redteam] hidden test exit code $rc -> $out/scores_test.json"
}
