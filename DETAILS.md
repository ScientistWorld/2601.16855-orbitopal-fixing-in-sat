# Overview

- **Paper ID:** 2601.16855
- **Title:** Orbitopal Fixing in SAT
- **Domain:** SAT solving / automated reasoning
- **TL;DR:** Static symmetry breaking that adds only unit clauses, each justified by a substitution-redundancy proof step.

## Short Summary

SAT solvers revisit symmetric regions of the search space. The paper proposes three static fixing rules (orbitopal, clausal, negation fixing) that exploit formula symmetries together with cardinality facts, add only unit clauses, and come with succinct sr proofs. Implemented in satsuma, they improve CaDiCaL on SAT Competition and synthetic symmetry-rich suites with negligible preprocessing cost and small regressions on satisfiable formulas.

## This benchmark

A preprocessor receives a CNF formula plus symmetry hints and returns a certificate. The benchmark checks the certificate against the original formula, adds the certified unit clauses, and counts the conflicts a fixed CDCL solver needs (hardware independent). Three experiments: unsatisfiable row-symmetric formulas (pigeonhole, colouring), unsatisfiable negation-symmetric formulas (Tseitin), and satisfiable colouring formulas (regression check). The hidden test runs every registered preprocessor on formulas only the test holds.

## Key Results (paper)

- Synthetic suite: average CaDiCaL time 3138.6 s unprocessed, 1250.0 s with all fixing rules, 1486.6 s with lex-leader constraints.
- SAT Competition 2025: 1882.9 s → 1694.3 s with all fixing rules.
- Average sr proof checking time a few seconds (dsr-trim), negligible preprocessing time.

---

# Problem Definition

## Research Question

CDCL SAT solvers waste search on parts of the assignment space that are symmetric images of parts they have already refuted. The question is how to preprocess a CNF formula *statically*, before solving, so that a solver needs less search, while keeping the result trustworthy and cheap: the preprocessed formula must be equisatisfiable with the original, every added constraint must come with a short, machine-checkable justification, and solving satisfiable formulas must not get slower.

## Why It Matters

Symmetric formulas (pigeonhole and colouring problems, parity formulas, combinatorial designs) can be exponentially hard for CDCL even though most of the search is redundant. Modern SAT workflows are proof-producing: any preprocessing must emit a proof that a checker can verify against the original formula, otherwise the solver's answer can no longer be certified. Preprocessing that adds many or long clauses also tends to slow solvers on satisfiable inputs.

## Task

Write a preprocessor. For each formula it receives the CNF and a hint file describing symmetry known for the formula (row-interchangeable literal matrices and generators of literal permutations; hints may be incomplete). It outputs a **certificate**: a sequence of clause additions, each justified as substitution redundant (or reverse-unit-propagation derivable) with respect to the formula built so far. The benchmark checks the certificate, adds the certified **unit** clauses to the original formula, and measures how much search a fixed CDCL solver needs on the result.

## Success Criteria

- Large search reductions on unsatisfiable symmetric formulas (row-symmetric and negation-symmetric families).
- No slowdown, ideally a speedup, on satisfiable symmetric formulas.
- Every certificate checks; preprocessing stays cheap (a hard per-instance CPU limit applies).

---

# Paper's Method

## Key Contribution

Anders, Codel and Heule ("Orbitopal Fixing in SAT") adapt orbitopal fixing from mixed-integer programming to SAT and add two related rules. All three follow three principles: they add only unit clauses, they combine symmetry with cardinality reasoning, and every added unit has a short certificate in the substitution redundancy (sr) proof system, so no dominance-based proof system is needed.

## Rules (as implemented in `method/fixing.py`)

- **Orbitopal fixing** (Def. 2, Thm. 1). Given an n×m literal matrix with row symmetry (any two rows can be swapped by a symmetry) whose columns are unique-literal clauses, fix the bottom-left literal true and the upper-triangular part false (column j, rows 1..n−j). Proof: units are added column-wise, top to bottom, left to right; the unit ¬l[i][j] uses the witness "swap rows i and i+1, l[i][j] ↦ ⊥, l[i+1][j] ↦ ⊤"; the bottom-left literal then follows by unit propagation.
- **Clausal fixing** (Def. 3, Thm. 2). If all literals of a clause lie in one orbit of the current group, fix its first literal. Proof: binary lemmas {l1, ¬li} with a group element mapping l1 ↦ li as witness, then the unit {l1} by unit propagation.
- **Negation fixing** (Def. 4, Thm. 3). If a literal and its negation share an orbit, fix the literal; the witness is a group element mapping l ↦ ¬l.
- **Repeated application** (Sec. 3.4). After fixing, the group is restricted to the pointwise stabilizer of the fixed literals. The paper uses Schreier–Sims where feasible and a generator-filtering heuristic otherwise; the reproduction computes exact stabilizers by GF(2) elimination for groups generated by pure negation symmetries (what Schreier–Sims gives for those groups) and filters generators otherwise.

The reference configuration `all_units` applies orbitopal, then clausal, then negation fixing, using matrix columns in the order given by the hints. `orbitopal_only`, `clausal_only` and `negation_only` are the paper's single-rule ablations.

## Main Claims

1. Unit-only fixing substantially speeds up CDCL on symmetry-rich formulas; on the synthetic suite the combined setting is best (Table 1: 3138.6 s → 1250.0 s), and negation fixing solves the Tseitin formulas.
2. Preprocessing overhead is negligible.
3. Regressions on satisfiable formulas are small (smaller than with lex-leader constraints).
4. The sr proofs are succinct and fast to check (Table 2).

## Departures in this reproduction

Symmetry is supplied by the instance generator as hints instead of being detected by satsuma/dejavu; CaDiCaL wall-clock is replaced by conflicts of a deterministic Python CDCL solver; formulas are generated (pigeonhole, random colouring, Tseitin) at a scale this solver can handle; the lex-leader comparison is not scored because lex-leader constraints cannot be certified in sr without dominance.

---

# Evaluation

## Interface

A method is a directory `tmp/runs/<name>/` containing an executable file `preprocess`. The evaluators call it once per instance, from the workspace root:

    tmp/runs/<name>/preprocess <instance.cnf> <hints.json> <proof_out>

- `instance.cnf`: DIMACS CNF.
- `hints.json`: `{"family": ..., "row_symmetric_matrices": [{"matrix": [[lit, ...], ...]}], "generators": [{"<var>": <image literal>, ...}, ...]}`. Every listed generator and every swap of two adjacent matrix rows is a symmetry of the formula; the hints need not describe the whole symmetry group.
- `proof_out`: the certificate to write (text, see below).

`scripts/method.sh` and `scripts/baseline.sh` show how to register methods. Every directory under `tmp/runs/` is scored; a directory without an executable `preprocess` is scored as a failed run.

## Certificate format

One step per line; lines that are empty or start with `c` are ignored.

    a <l1> [<l2>] 0 [<var>:<image> ...]     add a lemma (1 or 2 literals)
    d <l1> <l2> 0                            delete a previously added 2-literal lemma

`<image>` is a signed literal, `T` (true) or `F` (false). The witness ω maps each listed variable to its image (negative literals follow: ω(¬v) = ¬ω(v)); unlisted variables map to themselves.

A lemma C is accepted if, for the current formula G (original clauses plus accepted, undeleted lemmas), unit propagation on G ∧ ¬C derives a conflict (no witness needed), or a witness is given and G ∧ ¬C ⊢₁ (G ∧ C)|ω, i.e. every clause of G ∧ C, after applying ω, is satisfied, already in G, or refuted by unit propagation together with G ∧ ¬C (substitution redundancy). Additional rules:

- at most 2 variables may be mapped to `T`/`F` in one witness, and the non-constant part of ω must be injective on literals;
- at most `nvars * (max clause length + 1) + 16` lemma additions per instance;
- only variables of the input formula may be used.

The formula that is solved is **the original formula plus all accepted unit lemmas**. Two-literal lemmas are only proof steps and are never added.

## Measurement

For every instance the evaluator runs a deterministic CDCL solver (two watched literals, 1UIP learning, VSIDS, Luby restarts) with fixed solver seeds (3 seeds on the unsatisfiable experiments, 6 on the satisfiable one, whose effort is heavy-tailed), on the original formula (no preprocessing) and on the certified formula. The effort E of a run is its number of conflicts, or 2 × 25,000 if it does not finish within 25,000 conflicts (PAR-2). Seeds differ between the public train slice and the hidden test slice. Nothing depends on wall-clock time.

Metrics per experiment:

| metric | direction | meaning |
|---|---|---|
| `mean_log10_speedup` (primary) | higher | mean over instances of the seed-averaged log10((1+E_original)/(1+E_method)); negative = slower than no preprocessing |
| `solved_fraction` | higher | fraction of (instance, seed) runs solved within the budget (ranked on the unsatisfiable experiments, diagnostic on the satisfiable one) |
| `certificate_valid` | higher | 1 if the run satisfied every constraint below, else 0 |
| `mean_conflicts`, `fixed_variable_fraction`, `proof_lemmas`, `regression_fraction` (satisfiable only: instances slowed more than 2×) | diagnostic | not ranked |

## Constraints (violations fail the run)

A run fails, and receives the worst value of every metric in every experiment, if on any instance the preprocessor is missing or not executable, exits non-zero, writes no certificate or a malformed one, any certificate step does not check, or the preprocessor (with its child processes) uses more than **1 CPU-second** (CPU time, not wall-clock). The score file is deleted before each evaluation and written with worst values for every method first.

## Experiments

- `unsat_row_symmetric`: unsatisfiable pigeonhole formulas and random 4/5-colouring formulas near the colourability threshold.
- `unsat_negation_symmetric`: unsatisfiable Tseitin parity formulas on random 4-regular graphs.
- `satisfiable_symmetric`: satisfiable colouring formulas with a planted colouring near the threshold.

Each slice has 50 instances (18 / 8 / 24). The train instances are in `eval/train/instances/`; the hidden test instances are different formulas of the same families and sizes.

## Running

    bash scripts/baseline.sh && bash scripts/method.sh   # register methods
    bash scripts/evaluate_train.sh                       # -> scoring/scores_train.json
    bash scripts/evaluate.sh                             # -> scoring/scores.json (train slice)

Per-instance efforts are written to `tmp/eval_logs/train/details.json`; preprocessor output goes to `tmp/eval_logs/train/<method>.log`.

## Reference points

The paper reports wall-clock CaDiCaL times on full benchmark suites (synthetic suite: 3138.6 s unprocessed vs 1250.0 s with its preprocessing). Those numbers are not on this benchmark's scale; they are kept under `_paper_reported` in `scoring/reference.json`.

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

### Iteration 11: claude-opus-5-5 (hardener)
- **Milestone**: `secondary_claims` | **Status**: done
- **Working time**: 45m | **GPU**: 0.0h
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

</details>


---

# Reproduction Milestones

**Current: secondary_claims**

## Stop Justification
- Completed at milestone `secondary_claims`.
