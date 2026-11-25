# Verification Report (iteration 11, hardening)

- `bash scripts/reproduce.sh` (job e6780c30-1b0) regenerated `scoring/scores.json`, `scores_train.json` and `scores_test.json` from the reference runs (all_units, its single-rule ablations, no_preprocessing).
- `python validate.py` passes.
- The reference's hidden-test scores are byte-identical between the gym run and the hardening sandbox (deterministic).
- Every certificate emitted by the reference passes the checker on all 100 formulas.
- Known limitation: symmetry hints come from the instance generators instead of a detection tool; lex-leader is not scored (cannot be certified in sr). Details in HARDENING.md.
