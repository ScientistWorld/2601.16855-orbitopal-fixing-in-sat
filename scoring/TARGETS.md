# Evaluation Targets

Scored by `scripts/evaluate_train.sh` (public slice) and the hidden test (`scripts/evaluate_test.sh`, same metrics, different formulas and solver seeds). Reference values are the reproduced `all_units` method on the hidden test (`scoring/reference.json`).

## Primary: unsat_row_symmetric
Search reduction on unsatisfiable pigeonhole and colouring formulas.
- **Metric**: `mean_log10_speedup` (higher is better); also `solved_fraction` (higher), `certificate_valid` (must be 1)
- **Reference**: see `scoring/reference.json` (no preprocessing scores 0 by definition)

## Primary: unsat_negation_symmetric
Search reduction on unsatisfiable Tseitin formulas.
- **Metric**: `mean_log10_speedup` (higher is better); `solved_fraction`, `certificate_valid`
- **Reference**: at the ceiling (every formula refuted by unit propagation after preprocessing)

## Constraint: satisfiable_symmetric
No slowdown on satisfiable formulas.
- **Metric**: `mean_log10_speedup` (higher is better; negative = regression) and `regression_fraction` (lower is better); `certificate_valid`
- **Reference**: slightly negative speedup (the reproduced method slows some satisfiable formulas)

## Constraint: certified unit-only output (all experiments)
Every added clause must be certified (RUP or substitution redundancy with a witness of at most two constants); only unit lemmas reach the solved formula; preprocessing uses at most 1 CPU-second per formula. Any violation fails the run (`certificate_valid` = 0 and worst values everywhere).
