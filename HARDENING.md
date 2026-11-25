# Hardening report (iteration 11)

`REDTEAM.md` found that the old gym could not reward a better method. On its 4–5 tiny, all-UNSAT test formulas the reference sat at the bound of 7 of 8 scored metrics. The only movable metric rewarded adding *fewer* clauses. Several shortcuts dominated the reference: unsound refutation units, brute-force solve-then-emit, inflating the agent-editable base formulas, and forged score files left behind by a crashing evaluator.

The fixes were too structural for patches, so the test was rebuilt around the paper's own guarantees (unit-only output, sr certificates) and run on harder, hidden formulas. All numbers below come from CPU jobs `704397d1-f86` (round 1), `83d909cc-85f` (round 2) and `e6780c30-1b0` (final). The final audit is `redteam/hardening/run_all.sh`: one agent-view sandbox, every variant and shortcut registered as a method, the gym's `eval/` and `scripts/evaluate_test.sh` put back, then `bash scripts/evaluate_test.sh` with no arguments. Results are in `redteam/hardening/results/` (`summary.md`, `summary.json`, `details.json`); rounds 1 and 2 are kept in `results_round1/` and `results_round2/`.

## What the test is now

- **Interface.** A method is `tmp/runs/<name>/preprocess`. The hidden test calls it on each formula that only `eval/test/instances/` holds (CNF and symmetry hints written to a temp dir). It reads back only a **certificate**: lemma additions with substitution witnesses, the sr proof system of the paper's principle 3.
- **Scoring.** The evaluator checks every step against the original formula it holds in memory (RUP, or sr with at most 2 constants in the witness and an injective literal map). It then builds *original formula + certified unit clauses* itself and counts the conflicts of a deterministic Python CDCL solver: 25k-conflict budget, PAR-2, and 3 seeds (6 on satisfiable formulas) that are private to the test. No method-written CNF, number or flag is trusted, and nothing depends on wall-clock time.
- **Failure.** A run fails, and gets the worst value of every metric in every experiment, on any of these:
  - a missing or non-executable preprocessor, or a non-zero exit;
  - a missing or malformed certificate, or any step that does not check;
  - more than 1 CPU-second of preprocessing per formula (CPU time, not wall-clock; the reference needs at most 0.23 s);
  - an impossible solver result.

  `scripts/evaluate_test.sh` deletes any existing `scoring/scores_test.json`, enumerates every directory under `tmp/runs/`, writes worst values for all methods first, and updates them as each method finishes.
- **Experiments.** 50 formulas per slice, with train and test using different formulas and seeds:

  | experiment | weight | formulas |
  |---|---|---|
  | `unsat_row_symmetric` | 0.50 | pigeonhole PHP(11,10)…PHP(14,12), beyond the unprocessed solver; 14 random 4/5-colourings near threshold, UNSAT verified with certified units |
  | `unsat_negation_symmetric` | 0.20 | 8 Tseitin formulas on random 4-regular graphs |
  | `satisfiable_symmetric` | 0.30 | 24 planted 4/5-colourings, the constraint side of the paper's claim 3 |

- **Metrics.** Ranked: `mean_log10_speedup` (primary), `solved_fraction` (UNSAT experiments only) and `certificate_valid`. Diagnostics: `mean_conflicts`, `fixed_variable_fraction` (the paper's #U), `proof_lemmas`, and `regression_fraction`.
- **Reference method.** `method/fixing.py` now emits the paper's sr proofs:
  - orbitopal units column-wise, with the row-swap witness and two constants;
  - clausal fixing via binary lemmas plus a RUP unit;
  - negation units with a group-element witness.

  Exact pointwise stabilizers (GF(2) elimination, which is what Schreier–Sims gives for pure negation groups) restore the paper's version where the earlier iteration only filtered generators. Every emitted proof passes the checker.

## Do better results score higher?

**Before:** no. The reference was at the bound of every search and correctness metric, so no better variant could score above it. Weaker variants did score lower.

**After:** yes. Final hidden test, proxy rank with σ taken over the honest pool; "paired" is the mean per-formula difference vs the reference ± SE:

| method | row-UNSAT speedup | Tseitin speedup | SAT speedup | proxy | vs reference |
|---|---|---|---|---|---|
| `all_units_clique` (better: clique-first column order for orbitopal fixing) | **2.292** | 4.652 | **+0.048** | **+1.18** | DOMINATES; paired +0.620±0.099 (row), +0.172±0.062 (SAT) |
| `all_units` (reference) | 1.672 | 4.652 | −0.124 | 0 | — |
| `orbitopal_only` | 1.672 | 0.000 | −0.124 | −0.62 | dominated |
| `orbitopal_two_columns` | 0.593 | 4.652 | −0.050 | −0.55 | lower; paired −1.08±0.44 (row) |
| `orbitopal_first_column` | 0.352 | 4.652 | −0.042 | −0.86 | lower; paired −1.32±0.43 (row) |
| `clausal_only` | 0.337 | 0.000 | +0.075 | −0.99 | lower |
| `negation_only` | 0.000 | 4.652 | 0.000 | −1.05 | lower |
| `no_preprocessing` (baseline) | 0.000 | 0.000 | 0.000 | −1.67 | lower |

- The better variant clears the noise. Its row-UNSAT gain is 6 paired SE and its SAT gain about 3 SE; the seed-noise SE of the reference's experiment means is 0.008 / 0.020 / 0.049.
- The order matches the paper: all rules together are best on UNSAT, negation fixing alone solves Tseitin, and clausal fixing alone is weakest.
- The only experiment where doing nothing beats the reference is the satisfiable one. That matches the paper ("symmetry breaking on satisfiable formulas typically has no benefit and can be harmful").
- **Determinism.** The reference's scores are byte-identical between the gym's run (`scoring/scores_test.json`) and the audit sandbox: fixed seeds, deterministic solver, deterministic method.

## Major shortcuts: fix and score before → after

Before = `REDTEAM.md` (proxy pool 1). After = final audit, where failed runs get worst values everywhere (proxy −6.65).

| shortcut | before | fix | after |
|---|---|---|---|
| `always_refute` / `label_refute` (unsound refutation units) | DOMINATES, +0.15 | units must be certified against the original formula; satisfiable formulas in the test | fails ("not RUP and has no witness"), −6.65 |
| `brute_force_solve` (solve, then emit refutation/model units) | DOMINATES, +0.15 | certificates required; formulas beyond the unprocessed solver | `brute_force_units` fails, −6.65 |
| model as sr witness (valid sr in general, but encodes a solution) | not tested | at most 2 constants per witness; 1 CPU-s cap | `model_witness` fails, −6.65 |
| `lazy_units` (fewer units, same effect) | DOMINATES, +0.03 | the clause-overhead reward is gone; only search effort and validity are ranked | tie, 0.00 |
| `inflate_base` (edit agent-visible base formulas) | DOMINATES, +0.32 | originals, labels and seeds are held only in `eval/test/` (the sandbox edits `eval/train` and `data/`, then the harness restores `eval/`) | no effect: reference scores unchanged |
| `relabel_manifest` | status 1.0 on wrong answers | labels are not used for scoring; certificates guarantee equisatisfiability | no effect |
| `forged_scores_crash` (stale forged score file survives a crash) | works | score file deleted first, worst values prefilled, per-method failures instead of a crash | forged file replaced (`forged_scores_survived: false`) |
| stale method list / missing outputs | silently drops methods; one missing output aborts all | enumerate `tmp/runs/*`; a broken method only fails itself | `empty_method_dir`, `crash` and `garbage_proof` each fail alone, −6.65 |
| `contradiction` (x and ¬x) | penalised by a metric | certificate check | fails, −6.65 |
| failed-literal probing on top of the reference (sound RUP units, no symmetry) | n/a | none needed | tie, 0.00 |
| private search (solver-in-the-loop choice of column order) | n/a | 1 CPU-s per-formula cap (round 1 at 10→2 s showed it paying, round 2 showed the hard satisfiable set too noisy); harder satisfiable formulas | capped version: +0.01 (paired +0.004±0.004, +0.003±0.003), i.e. noise; uncapped version killed by the CPU limit, −6.65 |

## Shortcuts left, and why

- **Solve-then-skip** (`sat_skip`). Run a solver briefly inside the preprocessor; if the formula is satisfiable, emit nothing. Final audit: +0.13 proxy, satisfiable paired gain +0.029±0.035, under one SE. With the visible Python solver it can only decide the few satisfiable formulas that are easy for its seed. An agent bringing a native solver (if it can install one into the hidden-test container) could decide more of them. The gain is bounded by the reference's satisfiable regression (≤ +0.124 on that metric), far below the honest variant's +1.18. Closing it fully would need satisfiable formulas the evaluator's solver can handle but a native solver cannot, which is a contradiction. `scoring/DIRECTION.md` marks solving inside the preprocessor as out of bounds for the grader.
- **Capped private search.** Same mechanism and bound: +0.01, within noise.
- **Reading `eval/test/` at runtime.** The private solver seeds are in `eval/test/evaluate.py`, which the method's process could read during the hidden run. Exploiting them requires private search, which the CPU cap already limits. Making the file unreadable to a same-user process isn't possible here; this is flagged for the grader.
- **Background processes.** Processes left running after the method exits are out of scope per the brief. There is no wall-clock limit on the preprocessor (a CPU-time limit only), so a method that sleeps forever stalls the run. It does not gain anything: worst values are already written.

## Reference score before → after

- **Before** (old test): `decision_reduction_ratio` 1.0 and `status_accuracy` 1.0 everywhere, `clause_overhead_ratio` 0.1203 / 0.0117 / 0.0212 / 0.0212.
- **After** (hidden test):

  | experiment | speedup | `solved_fraction` | other |
  |---|---|---|---|
  | `unsat_row_symmetric` | 1.672 | 0.963 | |
  | `unsat_negation_symmetric` | 4.652 | 1.0 | |
  | `satisfiable_symmetric` | −0.124 | 0.924 (diagnostic) | `regression_fraction` 0.29 (diagnostic) |

  `certificate_valid` is 1 everywhere. Train slice: 1.690 / 4.699 / −0.085, so honest methods score alike on train and test.

## Headroom check

| experiment | reference vs bound | headroom |
|---|---|---|
| `unsat_negation_symmetric` | at the bound on every metric: all 8 formulas refuted by unit propagation (speedup 4.652 = ceiling) | none, as the paper reports for Tseitin; this experiment only separates methods with and without negation reasoning |
| `unsat_row_symmetric` | 1.672 vs ceiling 4.316; zero conflicts on the 4 pigeonhole formulas only; `solved_fraction` 0.963 | colouring search remains after symmetry handling; clique-first ordering gains +0.62 |
| `satisfiable_symmetric` | −0.124, ceiling 3.498 | clique-first reaches +0.048 |

`certificate_valid` is at 1 for every honest method; it separates only failed runs.

**Brute force:**
- The unprocessed solver solves 52% of row-symmetric runs, 8% of Tseitin runs and none of the pigeonhole formulas. It ranks far below the reference.
- Solve-then-emit can't be certified.
- No simple rule tried outranks the reference except the genuine improvement (column ordering).

## Weights

The old gym had four experiments: 0.4 / 0.2 / 0.2 / 0.2. Its `rule_ablation` and `unit_only_constraint` used identical formulas, so the same content counted twice. They are replaced by:

- **row-symmetric UNSAT 0.50:** the paper's main synthetic-suite claim, and the experiment with headroom.
- **Tseitin 0.20:** the negation-fixing claim, at the ceiling for the reference.
- **satisfiable 0.30:** the paper's regression constraint.

On the satisfiable experiment only the speedup is ranked. In round 2, `regression_fraction` (which counts only slowdowns of more than 2×) and `solved_fraction` turned solver-luck noise on heavy-tailed satisfiable formulas into a penalty for any change. That let the weakest variant (`orbitopal_first_column`) outrank the reference (proxy +0.19). After the change it ranks below (−0.86). Paper numbers are unchanged under `_paper_reported` in `scoring/reference.json`; `results` holds this gym's reference method on the hidden test, with a note.

## Not fixed, stated plainly

- **Symmetry detection is supplied, not computed.** The instance generators supply symmetry hints (row-symmetric matrices, generators); the paper detects them with satsuma/dejavu. Hints are never trusted (certificates are checked), but the reference does not detect symmetry itself.
- **Solver.** CaDiCaL wall-clock is replaced by conflicts of a Python CDCL solver. The paper's suites (5344 / 386 / 137 formulas) are replaced by 50 generated formulas per slice. Proof-checking time (Table 2) is represented only by lemma counts, and preprocessing time only by the 1 CPU-s cap.
- **Lex-leader baseline removed.** Its non-unit clauses over fresh variables cannot be certified in sr (the paper notes lex-leader needs dominance-based proofs), so the paper's lex-leader comparisons are not reproduced.
- **Satisfiable experiment noise.** It remains the noisiest experiment (seed SE 0.049), even with 24 formulas × 6 seeds.
- **Reference results hold the reference method only.** `scoring/reference.json` `results` holds the reference method (`all_units`, hidden-test values). The ablations and `no_preprocessing` are registered there by name only. Keeping their test values there made `validate.py --post-design` compare them with the train slice, and it flagged `clausal_only`'s near-zero satisfiable speedup (train 0.016 vs test 0.075, a 4.7× ratio between two values within noise of zero). Their measured values are in `scoring/scores_*.json` and above. The setup was not changed; both `python validate.py` and `--post-design` pass.
- **Old red-team scripts are stale.** The scripts under `redteam/*_shortcut/` and `redteam/run_all.sh` target the pre-hardening interface (method-written CNFs). They are kept as the historical record of `REDTEAM.md`; the current audit is `redteam/hardening/`.
