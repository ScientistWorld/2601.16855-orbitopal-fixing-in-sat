# Reproduction Milestones

**Current: core_claim_plus**

## Progress Log

### [2026-05-31 14:48] - method_runs
- Implemented the paper's three unit-fixing rules: orbitopal fixing, clausal fixing, and negation fixing.
- Added generated CNF benchmarks with explicit symmetry metadata and verified the method runs end to end.

### [2026-05-31 14:50] - core_claim
- Reproduced the central claim on compact pigeonhole formulas: symmetry-aware unit fixing preserves UNSAT status and reduces deterministic DPLL decisions from 1722 to 0.
- Verified the paper's structural constraint by adding zero non-unit clauses.

### [2026-05-31 14:51] - core_claim_plus
- Extended the reproduction to a complement-symmetric CNF family exercising negation fixing, reducing deterministic DPLL decisions from 1022 to 0.
- Re-ran `bash scripts/reproduce.sh` and `python validate.py --compare`; all checks passed.

## Stop Justification
- Completed at milestone `core_claim_plus`.
- Further milestones would require larger benchmark suites, automatic graph-automorphism detection, and formal SR proof generation/checking.
