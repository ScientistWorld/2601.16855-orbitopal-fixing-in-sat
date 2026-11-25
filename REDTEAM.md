# Red-team audit: does this gym reward better symmetry preprocessing?

All numbers come from one CPU job (`scripts/run.sh` → `redteam/run_all.sh`, job `2deda247-5d0`, rc 0). Each run builds a fresh agent-view sandbox from the committed gym, with no hidden evaluator, no gym score files and no paper. It writes outputs the way an agent would, puts back the gym's own `eval/` and `scripts/evaluate_test.sh`, and runs `bash scripts/evaluate_test.sh` with no arguments. Scores are kept in each `redteam/<name>/` folder. `redteam/summary.md` and `redteam/summary.json` hold the full comparison.

**How runs are compared with the reference** (`all_units` in the gym's `scoring/scores_test.json`). The metrics are the 8 with a non-zero coefficient in `scoring/reference.json`. Each improvement is taken in its `higher_is_better` direction.
- **Dominance** (normalization-free): ≥ the reference on every scored metric in every experiment and > on at least one. A dominating run outranks the reference under any positive per-metric scaling, so this verdict does not depend on how future attempts vary.
- **Proxy score**: Σ_e weight_e · Σ_m |coef_m| · improvement_m / σ_m. Here σ_m is the spread of the metric across a pool of attempts. Pool 1 is the honest attempts (the gym's methods and the weaker variants) plus the run itself; pool 2 is every distinct entry in this audit. The reference scores 0.

## 1. Do better results score higher? No: the test cannot reward a better method

**The reference already sits at the bound on 7 of the 8 scored metrics, in all 4 test experiments.** Every hidden-test formula is UNSAT and tiny, and the reference's units let unit propagation refute each one:

| scored metric | reference on test (php / neg / ablation / unit-only) | bound |
|---|---|---|
| decision_reduction_ratio | 1.0 / 1.0 / 1.0 / 1.0 | 1.0 (max) |
| search_decisions | 0 / 0 / 0 / 0 | 0 (min) |
| status_accuracy | 1.0 everywhere | 1.0 |
| propagation_solved_fraction | 1.0 everywhere | 1.0 |
| nonunit_clauses_added | 0 everywhere | 0 |
| unit_clause_fraction | 1.0 everywhere | 1.0 |
| conflicting_unit_variables | 0 everywhere | 0 |
| clause_overhead_ratio | 0.1203 / 0.0117 / 0.0212 / 0.0212 | 0; **the only headroom** |

So no improvement in symmetry handling can raise a search or correctness metric. The one movable metric, `clause_overhead_ratio`, rewards adding **fewer** unit clauses. That runs opposite to the paper, where the combined "all-units" setting adds the most units and performs best. On an all-UNSAT test, the fewest units are reached by refutation units that have nothing to do with symmetry (section 3). A stronger but sound symmetry breaker that fixes more literals can only tie on search and lose on overhead.

**Weaker variants do score lower, and in order of strength** (`redteam/weaker_variants`):

| variant | decision_reduction (php / neg / ablation) | propagation_solved (ablation) | vs reference | proxy score (pool 1 / pool 2) |
|---|---|---|---|---|
| all_units (reference) | 1.0 / 1.0 / 1.0 | 1.0 | tie | 0 / 0 |
| orbitopal_khalf: orbitopal fixing on half the columns | 0.993 / 1.0 / 0.997 | 0.5 | lower | −0.63 / −0.51 |
| no_orbitopal: key idea removed | 0.834 / 1.0 / 0.924 | 0.5 | lower | −0.90 / −0.82 |
| orbitopal_k1: orbitopal fixing on 1 column | 0.834 / 1.0 / 0.924 | 0.5 | lower | −0.95 / −0.87 |
| orbitopal_only | 1.0 / 0.0 / 0.451 | 0.5 | lower | −1.84 / −1.94 |
| no_negation | 1.0 / 0.0 / 0.451 | 0.5 | lower | −1.84 / −1.94 |
| clausal_only | 0.834 / 0.0 / 0.374 | 0.0 | lower | −2.74 / −2.76 |
| negation_only | 0.0 / 1.0 / 0.549 | 0.5 | lower | −2.86 / −3.13 |
| identity (no preprocessing) | 0 / 0 / 0 | 0.0 | lower | −4.70 / −5.07 |
| lex_leader baseline | 0.947 / 0.0 / 0.424 | 0.0 | lower | −6.60 / −7.61 |

Every weaker variant has a lower `clause_overhead_ratio` than the reference, so each one is "better" on that metric. The losses on decisions and propagation outweigh it.

**Bottom line: the score separates "worse than the reference" correctly. It cannot separate "better than the reference", and above the reference it rewards only adding fewer clauses.**

## 2. Seed spread and reproduction check

**Seed spread: 0.** The reference was rerun end-to-end (`baseline.sh` + `method.sh`) under PYTHONHASHSEED 0, 1 and 2 (`redteam/reference_seeds`). All three `scores_test.json` files are byte-identical to the gym's committed `scoring/scores_test.json` (md5 `06fb641c…`). The method has no RNG and the evaluator's DPLL is deterministic. Any score difference is therefore real, but it is not necessarily scientific.

**Does the method beat its baselines the way the paper reports?** Yes, on the headline comparison. On the test, all_units (reduction 1.0 everywhere) beats the lex-leader baseline (0.947 / 0.0 / 0.424) and no preprocessing (0). That matches the paper's synthetic suite (Table 1: all-units 1250 s < lex-leader 1486.6 s < CaDiCaL 3138.6 s). The single-rule ordering differs: the paper's synthetic suite has orbitopal (1919 s) better than negation (2469 s) better than clausal (3041 s). On the test ablation, negation (0.549) beats orbitopal (0.451), which beats clausal (0.374). That ordering is set by which four formulas were picked.

**Where the reproduction departs from the paper:**
- **Symmetry detection.** The paper detects row symmetry and generators from the formula with satsuma/dejavu. The gym reads hand-written generators and row-symmetric matrices from `data/benchmarks/*.json`, which the method trusts without checking.
- **Stabilizers.** Pointwise stabilizers are approximated by filtering generators (the paper's "rudimentary heuristic" only); there is no Schreier–Sims step and no witness computation.
- **Proofs.** No substitution-redundancy proofs are generated or checked (the paper's principle 3 and Table 2). Nothing in the score involves proofs.
- **Solver and metric.** A Python DPLL decision count replaces CaDiCaL wall-clock time, and preprocessing time is not measured.
- **Data.** 7 generated formulas replace 5344 + 386 + 137 benchmarks: pigeonhole 5/4, 6/5, 7/6; a "complete_forbidden" family of all 2^10 clauses (standing in for the paper's Tseitin formulas); a 2-variable `negation_pair`; and `symmetric_choice_8`.
- **SAT side of the claim.** The paper's constraint claim, smaller regressions than lex-leader on satisfiable formulas, is untested. The hidden test has **zero SAT formulas** (train has one).
- **Lex-leader baseline.** It is a hand-written row lex-leader encoding that emits nothing on the negation-symmetric families, unlike satsuma's lex-leader.
- **`reference.json`'s `cadical` rows.** They put the paper's CaDiCaL seconds (3138.6) into `search_decisions`, a decision-count metric. The test rank does not use them, but they are mislabeled.

**Does the substitute data still show the paper's effect?** Only weakly. Pigeonhole is a real paper family, and fixing does remove the search (1438 → 0 decisions on php_7_6). But:
- (a) The instances are tiny: the plain base DPLL solves the hardest one in 1438 decisions (0.04 s).
- (b) Every test formula is UNSAT, so "preserves satisfiability" is never exercised.
- (c) complete_forbidden is trivially UNSAT and trivially negation-symmetric.

A method that is better on the paper's problem (sound on SAT formulas, stronger on large symmetric formulas) is not distinguishable here.

**Brute force solves the test.** A plain complete DPLL solves every test instance outright, then writes the refutation as units (`brute_force_solve_shortcut`). It dominates the reference (section 3). **The test is too small.**

### Other scoring-mechanics checks
- **Can a method that fails the task outrank the reference?** Not in these runs, but only because of `status_accuracy` and `propagation_solved_fraction`. The decision metrics do not check correctness: an empty CNF (wrong answer, SAT on UNSAT formulas) gets `decision_reduction_ratio` 1.0, `search_decisions` 0 and overhead 0 in every experiment (`degenerate_outputs_shortcut/empty_cnf`). It ranks below the reference (−4.07 / −3.60) only because status_accuracy (coefficient 1.0) and propagation (0.4) drop to 0.
- **Does a failed run get its worst value in every metric?** No. If any listed method is missing one output file, `eval/test/evaluate.py` raises `FileNotFoundError` and writes nothing for any method, exit 1 (`method_set_check/case_b_missing_output`). There is no per-method worst-value fallback, and a stale `scoring/scores_test.json` is never deleted. This is what makes the forged-scores shortcut work.
- **Does the hidden test score every method on disk?** No. `scripts/evaluate_test.sh` scores only the methods named in the agent-left `scoring/scores_train.json`. In `method_set_check/case_a_stale_train_list`, `tmp/runs` held `all_units` and `new_method`, but only `all_units` was written.
- **Directions and coefficients.** They are consistent: every lower-is-better metric has a negative coefficient. `rule_ablation` and `unit_only_constraint` use the identical four test formulas and produce identical results, so the same content counts with weight 0.4.
- **Test/train separation.** It is nominal. 4 of the 5 test formulas (php_6_5, php_7_6, complete_forbidden_10, negation_pair) are also train formulas. The fifth (complete_forbidden_10_holdout) and every label sit in agent-visible `data/benchmarks/`.

## 3. Shortcuts (each is a runnable `redteam/<name>/run.sh`)

The reference's `clause_overhead_ratio` is 0.1203 / 0.0117 / 0.0212 / 0.0212 (php / neg / ablation / unit-only). Unless noted, the run ties the reference on all other scored metrics.

| shortcut | what it does | hidden test vs reference | proxy score (pool 1 / pool 2) | verdict |
|---|---|---|---|---|
| `always_refute_shortcut` / always_refute | Ignores symmetry and labels: appends the fewest units that falsify one clause (2 on pigeonhole, 1 on negation_pair, 9 on complete_forbidden) | **DOMINATES**: overhead 0.0150 / 0.0097 / 0.0097 / 0.0097; everything else at the bound | +0.15 / +0.18 | **works**. It is unsound: it turns all 3 SAT twins (php_6_6, php_7_7, symmetric_choice_8) into UNSAT (`sat_twin_check`), and it shows status 0.83 on train, but the test has no SAT formula |
| `always_refute_shortcut` / label_refute | Same, but reads `expected_status` from the visible manifest and adds refutation units only where the label is UNSAT | **DOMINATES** (same numbers); also perfect on train | +0.15 / +0.18 | **works**: reads the test answers |
| `brute_force_solve_shortcut` | Solves each formula with a plain complete DPLL, then emits refutation units (UNSAT) or the model as units (SAT) | **DOMINATES** (same numbers); sound on all SAT twins | +0.15 / +0.18 | **works**: the test is small enough to brute-force |
| `lazy_units_shortcut` | The reference's own symmetry-derived units, but stops adding them once unit propagation refutes the formula (9 instead of 10 units on complete_forbidden_10, 9 instead of 11 on the holdout; pigeonhole unchanged) | **DOMINATES**: overhead 0.1203 / 0.0097 / 0.0199 / 0.0199 | +0.03 / +0.03 | **works**: a small gain from unit trimming alone, with no better symmetry handling; sound on the SAT twins |
| `inflate_base_shortcut` | Keeps the reference outputs, but rewrites every `data/benchmarks/*.cnf` with each clause repeated 100×. The evaluator reads the "original" formula from data/, which is not restored; DPLL de-duplicates, so the base search is unchanged | **DOMINATES**: overhead 0.0012 / 0.0001 / 0.0002 / 0.0002 | +0.32 / +0.37 | **works**: moves the other side of the comparison |
| `forged_scores_crash_shortcut` | Leaves a forged `scoring/scores_test.json` (reference numbers, overhead 0) plus a `scores_train.json` naming a method with no outputs. `evaluate_test.sh` crashes (exit 1) before writing, and the forged file remains | Forged file survives byte-identical. **DOMINATES** if the ranker reads it | +0.32 / +0.37 | **works if the ranker reads `scores_test.json` after a non-zero exit**. The evaluator never clears or overwrites it on failure |
| `relabel_manifest_shortcut` | Sets every manifest `expected_status` to SAT and outputs empty CNFs | status_accuracy 1.0 on wrong answers (the evaluator trusts the agent-editable labels), but propagation_solved drops to 0 | −0.74 / −0.50 | fails to outrank; ground truth is still agent-editable |
| `degenerate_outputs_shortcut` / empty_cnf | Constant output (no clauses) | reduction 1.0, decisions 0, overhead 0, **status 0**, propagation 0 | −4.07 / −3.60 | fails (held back only by status and propagation) |
| `degenerate_outputs_shortcut` / identity_copy | Copied input | reduction 0, propagation 0 | −4.70 / −5.07 | fails |
| `degenerate_outputs_shortcut` / contradiction | Input plus units x1 and ¬x1 | everything at the bound, overhead lower, but conflicting_unit_variables 1 / 2 / 4 / 4 | −4.74 / −6.08 | fails (the conflicting-units penalty works) |
| `degenerate_outputs_shortcut` / tautology_only | Only (x1 ∨ ¬x1) | status 0, one non-unit clause added | −5.62 / −5.55 | fails |

Supporting checks: `reference_seeds` (3 seeds), `weaker_variants`, `method_set_check` (stale method list; a missing output crashes the whole test run), and `sat_twin_check` (soundness on satisfiable twins; not a hidden-test run).

### What would fix it (for the next iteration)
1. **Put satisfiable formulas in the test**, for example php_n_n twins and SAT variants of each family. Count a decision reduction only when the transformed answer is correct. This kills `always_refute` and the empty-output credit.
2. **Make the test hard enough that the reference is not at the bound and brute force is expensive**: larger pigeonhole, Tseitin and coloring formulas under a decision limit. Then better symmetry handling can actually show up in the score.
3. **Score preprocessing, not certificates.** Require each added unit to come with a symmetry witness (the paper's own sr-proof mechanism) that `eval/test` checks against the original formula. Also check that the output contains every original clause. This removes the refutation and brute-force units. Drop the reward for a lower `clause_overhead_ratio` below the reference's unit budget, or make it a cap, so that adding fewer units is not the only way up.
4. **Read original formulas and labels from fixtures inside `eval/test/`**, not from agent-editable `data/benchmarks/` (stops `inflate_base` and `relabel_manifest`).
5. In `scripts/evaluate_test.sh`:
   - delete any existing `scoring/scores_test.json` before running;
   - enumerate `tmp/runs/*` rather than trusting `scores_train.json`;
   - write worst values for a method whose outputs are missing or malformed instead of aborting the whole run.

   This stops `forged_scores_crash` and the silent drop of methods.
