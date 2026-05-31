# Verification Report

## Initial Assessment

The workspace already justified `secondary_claims`: the compact SAT symmetry-preprocessing reproduction implements the paper's three fixing-rule families, runs end to end, and has prior CPU-container validation. The main package was usable, with clean `eval/` versus `method/` separation and no external download requirements.

## Issues Found

- **Minor:** `scoring/CONSTRAINTS.md` still described an old evaluator fallback where missing reports were treated as zero added clauses. The evaluator now fails on missing reports.
- **Minor:** `scoring/EXPERIMENTS.md` and `briefing/evaluation.md` included unnecessary method-specific labels in files that should stay method-agnostic.
- **Minor:** `scoring/reference.json` assigned nonzero coefficients to structural metrics that were computed by train/test evaluators but omitted from the default `scoring/scores.json`.

## Fixes Applied

- Updated `eval/evaluate_outputs.py` so the default evaluator recomputes structural metrics from original and transformed CNFs: `unit_clause_fraction`, `clause_overhead_ratio`, and `conflicting_unit_variables`.
- Regenerated `scoring/scores.json` with `bash scripts/reproduce.sh`.
- Clarified `scoring/CONSTRAINTS.md`, `scoring/EXPERIMENTS.md`, `scoring/TARGETS.md`, and `briefing/evaluation.md` to align with the current evaluator and reduce method leakage.
- Re-ran `bash scripts/reproduce.sh` and `python validate.py --compare`; validation passed.

## Final Judgment

The workspace is ready to serve as a research gym. Improve-mode agents can run the reproduced method and baselines, while from-scratch agents can use the method-agnostic problem, data, and evaluator without importing `method/`. The main limitation is scope: the gym uses compact generated SAT instances instead of the full SAT Competition benchmark suites, but this is documented and the evaluation remains nontrivial across variants.

- Milestone: secondary_claims
- Ready for gym use: yes
- Confidence: high
- Key limitation: compact generated CNF benchmark rather than full-scale SAT Competition suites
