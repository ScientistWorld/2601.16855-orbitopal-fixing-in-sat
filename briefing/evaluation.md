# Evaluation

## Metrics

The gym uses a deterministic DPLL solver with unit propagation and reports machine-independent search effort rather than wall-clock time. The primary benefit metric is `decision_reduction_ratio`, the fractional reduction in decisions relative to the unmodified CNF. The main correctness metric is `status_accuracy`, the fraction of instances where the transformed formula has the expected SAT/UNSAT status. Constraint metrics are `nonunit_clauses_added` (lower is better, and should be zero for unit-only approaches) and `unit_clauses_added`.

## Baselines and Targets

The paper reports Table 1 averages on large benchmark suites. For the synthetic suite, the unmodified solver averages 3138.6 seconds, the proposed lightweight preprocessing setting averages 1250.0 seconds, and a structured-clause preprocessing baseline averages 1486.6 seconds. This reproduction uses compact generated CNF instances and records reference targets on that scaled benchmark using solver decisions so results are hardware-independent.

## Evaluation Protocol

Run `bash scripts/reproduce.sh` to generate benchmark CNFs, transform them, and write `scoring/scores.json`. Evaluation is also available as `bash scripts/evaluate.sh <method_names>`, where method outputs are expected under `tmp/runs/<method>/<instance>.cnf` with a sibling JSON report. The evaluator does not import from `method/`; it only reads CNF outputs and reports.
