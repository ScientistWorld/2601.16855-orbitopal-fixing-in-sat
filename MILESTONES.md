# Reproduction Milestones

**Current: core_claim_plus**

## Progress Log

### [2026-05-31 14:54] - core_claim_plus
- Existing workspace contained a compact reproduction of the paper's three unit-fixing rules on generated symmetry-rich CNF formulas.
- Verified local end-to-end scripts and validation outputs were present.

### [2026-05-31 14:58] - core_claim_plus
- Corrected clausal and negation fixing to recompute orbits after pointwise-stabilizer-style generator filtering following each accepted unit.
- Replaced the previous unit-only lex baseline with non-unit row lex-leader constraints so the unit-only constraint is measured.
- Regenerated scores: all-units reduces aggregate DPLL decisions from 2747 to 0 with zero non-unit clauses; lex-leader reduces decisions to 1137 while adding 198 non-unit clauses.

### [2026-05-31 15:01] - core_claim_plus
- Audited `method/`, `eval/`, `baseline/`, scripts, briefing, and scoring deliverables.
- Confirmed the method code implements the paper's three unit-fixing rules rather than a surrogate, and `eval/` scores generated artifacts without importing `method/`.
- Standalone evaluation and `python validate.py --compare` pass locally for all scored experiments; a fresh CPU container job is being submitted for the latest committed state.

## Stop Justification
- Not stopped. Next action is a CPU job submission to verify the corrected reproduction inside the compute container.
