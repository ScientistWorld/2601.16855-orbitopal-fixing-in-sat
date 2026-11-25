# Reproduction Milestones

**Current: secondary_claims**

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

### [2026-05-31 15:04] - secondary_claims
- CPU job `7908a182-10f` completed `scripts/reproduce.sh` successfully in the compute container.
- Verified four scored experiment groups: synthetic PHP core claim, negation-symmetric formulas, rule ablations, and the unit-only/non-unit-constraint comparison against lex-leader constraints.
- Restored `secondary_claims` because the compact reproduction now verifies secondary ablation and constraint claims in addition to the core decision-reduction claim.

### [2026-05-31 15:30] - secondary_claims
- Hardened `scripts/evaluate.sh`'s default evaluator so missing transformed CNFs or reports fail instead of falling back to the original benchmark.
- Re-ran `bash scripts/reproduce.sh`; the baseline, method, and validation pipeline still pass end to end.

### [2026-05-31 15:45] - secondary_claims
- Final verification kept the `secondary_claims` milestone.
- Tightened method-agnostic documentation and made default `scores.json` include all structural metrics with nonzero coefficients in `reference.json`.
- Re-ran `bash scripts/reproduce.sh` and `python validate.py --compare`; both passed.

### [2026-05-31 15:50] - secondary_claims
- Corrected evaluator aggregation for structural constraints so `unit_clause_fraction` and `clause_overhead_ratio` are computed from experiment-wide added/base clause totals rather than averaging per-instance ratios.
- Regenerated `scores.json`, `scores_train.json`, and `scores_test.json`; lex-leader now scores as 0.0 unit-clause fraction on experiments where it adds only non-unit clauses.
- Re-ran `bash scripts/reproduce.sh`, train/test evaluators, and `python validate.py --compare`; all passed locally before submitting another CPU verification job.

### [2026-05-31 15:55] - secondary_claims
- Final verification reviewed problem/method separation, scoring coefficients, train/test evaluator artifacts, and download portability.
- Added explicit notes to `reference.json` explaining the scaled hardware-independent benchmark targets relative to the paper's full wall-clock tables.
- Removed tracked generated job logs and trajectory traces from the source tree; milestone remains `secondary_claims`.

### [2026-11-25] - secondary_claims (iteration 11, hardening)
- Rebuilt the test around the paper's guarantees: methods emit substitution-redundancy certificates; the evaluator checks them against formulas it alone holds and solves original formula + certified units with a deterministic CDCL solver (conflicts, PAR-2, private seeds).
- New families at a scale where the unprocessed solver struggles: pigeonhole, random 4/5-colouring (UNSAT and planted SAT), Tseitin; 50 formulas per slice.
- method/fixing.py now emits the paper's sr proofs for orbitopal, clausal and negation fixing, with exact stabilizers for negation groups.
- Hidden test: reference speedup 1.672 / 4.652 / -0.124 (row-UNSAT / Tseitin / SAT); clique-first variant dominates (+0.62 +- 0.10 paired on row-UNSAT); all red-team shortcuts fail or tie. See HARDENING.md.

## Stop Justification
- Completed at milestone `secondary_claims`.
