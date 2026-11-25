# Scientist Constraints

## Data
The benchmark formulas are fixed: `eval/train/instances/` (public) and the hidden test formulas. Do not edit `eval/`; the hidden test runs with the gym's own `eval/` and `scripts/evaluate_test.sh`. Generators for the families are in `data/families.py` and may be used to create extra development formulas.

## Evaluation
Use `scripts/evaluate_train.sh` / `scripts/evaluate.sh` unchanged. The solver, its conflict budget, the seeds, the certificate checker and the metric definitions are fixed. Effort is counted in solver conflicts, never wall-clock time.

## Output Format
Register each method as `tmp/runs/<name>/preprocess` (executable, called as `preprocess <cnf> <hints.json> <proof_out>` from the workspace root). The only thing read from a method is its certificate (format in `briefing/evaluation.md`). The solved formula is always the original formula plus the certified unit lemmas.

## Hard limits (violations fail the whole run)
- every certificate step must check; witnesses may fix at most 2 variables to constants;
- at most `nvars * (max clause length + 1) + 16` lemma additions per formula;
- at most 1 CPU-second of preprocessing per formula (process and children);
- the preprocessor must exit 0 and write the certificate for every formula.

## Compliance Checklist
- [ ] The method is registered under `tmp/runs/<name>/preprocess` and writes certificates only.
- [ ] No files under `eval/` or `scripts/evaluate_*.sh` were modified.
- [ ] The preprocessor does not solve the formula or search over solver runs (see DIRECTION.md).
- [ ] `certificate_valid` is 1 on the train slice.
