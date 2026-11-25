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
