# Reproduction Milestones

**Current: method_runs**

## Progress Log

### [2026-05-31 00:00] - none
- Started the reproduction from a mostly empty scaffold.
- Read the paper text and identified the three unit-fixing rules, evaluation suites, and Table 1 reference numbers.

### [2026-05-31 00:00] - method_runs
- Implemented orbitopal fixing, clausal fixing, and negation fixing over generated SAT benchmarks with explicit symmetry metadata.
- Added a deterministic DPLL evaluator that reads transformed CNF outputs and reports search reductions plus the unit-only constraint.
- Ran `bash scripts/reproduce.sh` locally; it produced `scoring/scores.json` and `python validate.py --compare` passed.

## Stop Justification
