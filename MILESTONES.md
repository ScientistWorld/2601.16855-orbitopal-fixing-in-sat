# Reproduction Milestones

**Current: core_claim_plus**

## Progress Log

### [2026-05-31 00:00] - none
- Started the reproduction from a mostly empty scaffold.
- Read the paper text and identified the three unit-fixing rules, evaluation suites, and Table 1 reference numbers.

### [2026-05-31 00:00] - method_runs
- Implemented orbitopal fixing, clausal fixing, and negation fixing over generated SAT benchmarks with explicit symmetry metadata.
- Added a deterministic DPLL evaluator that reads transformed CNF outputs and reports search reductions plus the unit-only constraint.
- Ran `bash scripts/reproduce.sh` locally; it produced `scoring/scores.json` and `python validate.py --compare` passed.

### [2026-05-31 00:00] - core_claim
- Reproduced the central claim on compact pigeonhole formulas: the all-units method preserves UNSAT, adds no non-unit clauses, and reduces deterministic DPLL decisions to zero through unit propagation.
- Included the unit-only structural constraint in `unit_only_constraint`, with `nonunit_clauses_added = 0`.

### [2026-05-31 00:00] - core_claim_plus
- Added a larger pigeonhole instance and a complement-symmetric CNF family exercising negation fixing.
- Re-ran `bash scripts/reproduce.sh`; all three scored experiments passed validation and `all_units` improved search on both synthetic settings.

### [2026-05-31 14:49] - core_claim_plus
- CPU container job `b613fdc4-972` completed with exit code 0.
- The job ran `scripts/run.sh`, reproduced all scores, and `python validate.py --compare` reported all checks passed.

## Stop Justification

- Stopping at `core_claim_plus`: the implemented fixing rules reproduce the paper's central unit-only symmetry-breaking claim on multiple generated synthetic settings. Further milestones would require implementing broader satsuma-style automatic symmetry detection and larger benchmark suites, which are outside the compact self-contained reproduction completed here.
