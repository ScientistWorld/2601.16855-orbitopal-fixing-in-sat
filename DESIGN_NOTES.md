# Train/Test Evaluation Design Notes

## What I Checked

- Read `scripts/evaluate_train.sh` and `scripts/evaluate_test.sh` side by side. The test wrapper calls `eval/test`, writes `scoring/scores_test.json`, and does not hardcode a method name.
- Checked `eval/train` and `eval/test` for cross-import leakage. Both slices now only import the neutral SAT utilities from `eval/sat_utils.py`.
- Checked the scoring schema for paper-agreement metrics. The metrics measure solver decisions, status preservation, and structural constraints rather than distance to published numbers.
- Confirmed `bash -n scripts/evaluate_train.sh` and `bash -n scripts/evaluate_test.sh` pass.
- Confirmed no `scoring/scores_train.json` or `scoring/scores_test.json` stubs exist.

## What Changed

- Replaced the first-pass same-instance train/test design with complementary slices:
  - Train: smaller visible pigeonhole instances plus the visible SAT and negation examples.
  - Test: held-out larger pigeonhole and complement-symmetric instances.
- Made both slice evaluators require method CNF artifacts under `tmp/runs/<method>/<instance>.cnf`. Missing outputs now fail instead of silently falling back to the original CNF.
- Made train and test derive structural metrics from submitted CNF files instead of trusting method JSON reports. This closes the report-forgery shortcut.
- Added `slice: "train"` and `slice: "test"` markers to the emitted score files.
- Added anti-shortcut metrics to `scoring/reference.json`:
  - `sat_status_accuracy` to catch over-constraining satisfiable inputs.
  - `unit_clause_fraction` to reward unit-only structure without rewarding clause volume.
  - `clause_overhead_ratio` to penalize bloated outputs.
  - `conflicting_unit_variables` to catch contradiction-based shortcuts on UNSAT formulas.
- Set `unit_clauses_added` coefficient to `0.0`; it remains diagnostic but no longer rewards dumping arbitrary unit clauses.
- Added required `description` fields to all metric definitions.

## Runtime Concerns For The Next Iteration

- The benchmark only contains six generated instances, so the held-out split is necessarily small. The split now probes different instance families and sizes, but a future runner should watch for saturation, especially all-zero decisions on the UNSAT hidden cases.
- `sat_status_accuracy` only has signal in experiments whose slice includes SAT instances. It is still useful on the visible slice, but the current held-out slice has no SAT instance because no additional SAT benchmark exists in `data/benchmarks`.
- The contradiction shortcut is now penalized when both unit polarities appear explicitly. A method that adds a more subtle satisfiability-destroying unit set on UNSAT-only hidden cases may still look strong unless future benchmark data adds more SAT or mixed-status held-out instances.
