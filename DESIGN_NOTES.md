# Train/Test Evaluation Design Notes (after hardening, iteration 11)

- Methods are executables `tmp/runs/<name>/preprocess` that write certificates; both slices run them on their own formulas.
- `eval/train/` (public formulas in `eval/train/instances/`, seeds 1-6) and `eval/test/` (hidden formulas in `eval/test/instances/`, private seeds) share no code: each has its own `satkit.py` (CDCL + sr checker), `evaluate.py` and `build_instances.py`. The test builder uses a private copy of the generators (`eval/test/families_private.py`); the train builder uses `data/families.py`.
- The evaluator never reads anything from a method except its certificate; the solved formula is built from the original formula plus certified units.
- Failures (missing/crashing preprocessor, invalid certificate, >1 CPU-s per formula, impossible solver result) give worst values everywhere; score files are deleted first and prefilled with worst values.
- Effort is CDCL conflicts with a 25k budget and PAR-2; no wall-clock dependence.
- Audit harness: `redteam/hardening/run_all.sh`; results in `redteam/hardening/results/`; report in `HARDENING.md`.
