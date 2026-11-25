# Overview

- **Paper ID:** 2601.16855
- **Title:** Orbitopal Fixing in SAT
- **Domain:** SAT solving / automated reasoning
- **TL;DR:** The paper adapts orbitopal and related fixing rules to SAT so symmetry breaking can be done by adding only unit clauses.

## Short Summary

SAT solvers often revisit symmetric regions of the search space. This paper proposes three static symmetry-breaking rules that exploit formula symmetries and cardinality facts while adding only unit clauses. Implemented in satsuma, the rules improve CaDiCaL performance on SAT Competition and synthetic symmetry-rich suites with low preprocessing overhead and proof-checkable certificates.

## Key Results

- On the synthetic suite, the all-unit configuration reduces average runtime from 3138.6 seconds for base CaDiCaL to 1250.0 seconds.
- On SAT Competition 2025 benchmarks, all-units reduces average runtime from 1882.9 seconds to 1694.3 seconds.
- The method adds no non-unit symmetry-breaking clauses and reports low average proof-checking times.

---

# Problem Definition

## Research Question

SAT solvers can waste large parts of their search on assignments that are equivalent under formula symmetries. The research question is how to reduce that redundant search before solving while preserving satisfiability and keeping the transformed formula friendly to modern proof-producing SAT workflows.

## Why It Matters

Better symmetry handling can turn hard combinatorial formulas into easy ones, but a practical transformation must not damage solver heuristics or proof checking. A reusable benchmark should measure both the search reduction and whether the transformed formulas keep the promised lightweight structure.

## Success Criteria

A successful system transforms symmetry-rich CNF formulas into equisatisfiable CNF formulas that require fewer solver decisions, preserve the SAT/UNSAT answer, and avoid adding large structured clauses that could slow downstream solving or proof checking.

---

# Paper's Method

## Key Contribution

The paper introduces static SAT symmetry-breaking rules that add only unit clauses. The rules combine formula symmetries with cardinality-style facts and can be justified by substitution redundancy proofs.

## Approach

The first rule is orbitopal fixing: when literals can be arranged in a row-symmetric matrix and each column is a unique literal clause, the method fixes the bottom-left literal true and fixes the upper-triangular region false. The second rule is clausal fixing: if all literals of a clause lie in the same orbit of the current symmetry group, one representative literal can be fixed true. The third rule is negation fixing: if a literal and its negation are in the same orbit, one polarity can be fixed. Repeated applications update usable symmetries through pointwise stabilizers rather than recomputing the full automorphism group.

## Main Claims

The primary claim is that these unit-only fixing rules substantially improve SAT solving on symmetry-rich benchmarks while preserving satisfiability. Secondary claims are that preprocessing overhead is negligible, satisfiable-instance regressions are smaller than lex-leader symmetry breaking, and the proof certificates are succinct and efficient to check.

---

# Evaluation

## Metrics

The gym uses a deterministic DPLL solver with unit propagation and reports machine-independent search effort rather than wall-clock time. The primary benefit metric is `decision_reduction_ratio`, the fractional reduction in decisions relative to the unmodified CNF. The main correctness metric is `status_accuracy`, the fraction of instances where the transformed formula has the expected SAT/UNSAT status. Constraint metrics are `nonunit_clauses_added` (lower is better, and should be zero for unit-only approaches) and `unit_clauses_added`.

## Baselines and Targets

The paper reports Table 1 averages on large benchmark suites. For the synthetic suite, the unmodified solver averages 3138.6 seconds, the proposed lightweight preprocessing setting averages 1250.0 seconds, and a structured-clause preprocessing baseline averages 1486.6 seconds. This reproduction uses compact generated CNF instances and records reference targets on that scaled benchmark using solver decisions so results are hardware-independent.

## Evaluation Protocol

Run `bash scripts/reproduce.sh` to generate benchmark CNFs, transform them, and write `scoring/scores.json`. Evaluation is also available as `bash scripts/evaluate.sh <method_names>`, where method outputs are expected under `tmp/runs/<method>/<instance>.cnf` with a sibling JSON report. The evaluator does not import from `method/`; it only reads CNF outputs and reports.

---

# Reproduction Log

### Iteration 1: gpt-5.5
- **Milestone**: `none` | **Status**: error
- **Working time**: 15m | **GPU**: 0.0h

<details>
<summary>Progress Log</summary>

<!-- Write your progress here -->

</details>

### Iteration 1: gpt-5.5
- **Milestone**: `none` | **Status**: error
- **Working time**: 30m | **GPU**: 0.0h

### Iteration 1: gpt-5.5
- **Milestone**: `none` | **Status**: error
- **Working time**: 30m | **GPU**: 0.0h

### Iteration 1: gpt-5.5
- **Milestone**: `none` | **Status**: error
- **Working time**: 30m | **GPU**: 0.0h

### Iteration 1: gpt-5.5
- **Milestone**: `core_claim_plus` | **Status**: done
- **Working time**: 9m | **GPU**: 0.0h
- **Jobs**: 1 total (1 completed, 0 failed)

<details>
<summary>Progress Log</summary>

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

</details>

### Iteration 2: gpt-5.5
- **Milestone**: `secondary_claims` | **Status**: done
- **Working time**: 4m | **GPU**: 0.0h
- **Jobs**: 1 total (1 completed, 0 failed)

<details>
<summary>Progress Log</summary>

### [2026-05-31 14:48] - method_runs
- Implemented the paper's three unit-fixing rules: orbitopal fixing, clausal fixing, and negation fixing.
- Added generated CNF benchmarks with explicit symmetry metadata and verified the method runs end to end.

### [2026-05-31 14:50] - core_claim
- Reproduced the central claim on compact pigeonhole formulas: symmetry-aware unit fixing preserves UNSAT status and reduces deterministic DPLL decisions from 1722 to 0.
- Verified the paper's structural constraint by adding zero non-unit clauses.

### [2026-05-31 14:51] - core_claim_plus
- Extended the reproduction to a complement-symmetric CNF family exercising negation fixing, reducing deterministic DPLL decisions from 1022 to 0.
- Re-ran `bash scripts/reproduce.sh` and `python validate.py --compare`; all checks passed.

### [2026-05-31 14:54] - secondary_claims
- Added and scored individual rule settings for orbitopal-only, clausal-only, and negation-only preprocessing.
- Added a `rule_ablation` experiment mirroring the paper's comparison of separate settings versus the combined all-units setting.
- Re-ran `bash scripts/reproduce.sh`; all validation checks passed.

</details>

### Iteration 3: gpt-5.5
- **Milestone**: `secondary_claims` | **Status**: done
- **Working time**: 7m | **GPU**: 0.0h
- **Jobs**: 2 total (2 completed, 0 failed)

<details>
<summary>Progress Log</summary>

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

</details>

### Iteration 4: gpt-5.5 (designer_stage_1)
- **Milestone**: `secondary_claims` | **Status**: done
- **Working time**: 5m | **GPU**: 0.0h
- **Jobs**: 2 total (2 completed, 0 failed)

<details>
<summary>Progress Log</summary>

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

</details>

### Iteration 5: gpt-5.5 (designer_stage_2)
- **Milestone**: `secondary_claims` | **Status**: done
- **Working time**: 4m | **GPU**: 0.0h
- **Jobs**: 2 total (2 completed, 0 failed)

<details>
<summary>Progress Log</summary>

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

</details>

### Iteration 6: gpt-5.5 (designer_stage_3)
- **Milestone**: `secondary_claims` | **Status**: done
- **Working time**: 3m | **GPU**: 0.0h
- **Jobs**: 4 total (4 completed, 0 failed)

<details>
<summary>Progress Log</summary>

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

</details>

### Iteration 7: gpt-5.5 (packager)
- **Milestone**: `secondary_claims` | **Status**: done
- **Working time**: 3m | **GPU**: 0.0h
- **Jobs**: 4 total (4 completed, 0 failed)

<details>
<summary>Progress Log</summary>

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

</details>

### Iteration 8: gpt-5.5 (verifier)
- **Milestone**: `secondary_claims` | **Status**: done
- **Working time**: 5m | **GPU**: 0.0h
- **Jobs**: 4 total (4 completed, 0 failed)

<details>
<summary>Progress Log</summary>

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

</details>

### Iteration 9: gpt-5.5 (verifier)
- **Milestone**: `secondary_claims` | **Status**: done
- **Working time**: 7m | **GPU**: 0.0h

<details>
<summary>Progress Log</summary>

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

</details>

### Iteration 10: claude-opus-5-5 (redteam)
- **Milestone**: `secondary_claims` | **Status**: done
- **Working time**: 13m | **GPU**: 0.0h
- **Jobs**: 1 total (1 completed, 0 failed)

<details>
<summary>Progress Log</summary>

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

</details>


---

# Reproduction Milestones

**Current: secondary_claims**

## Stop Justification
- Completed at milestone `secondary_claims`.
