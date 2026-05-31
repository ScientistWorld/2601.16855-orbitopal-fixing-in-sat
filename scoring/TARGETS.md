# Evaluation Targets

## Primary: synthetic_php
Tests whether preprocessing reduces deterministic SAT search on symmetry-rich pigeonhole formulas while preserving the answer.
- **Metric**: `decision_reduction_ratio` (higher is better)
- **Run**: `bash scripts/reproduce.sh` or `bash scripts/evaluate.sh all_units`

## Constraint: unit_only_constraint
Tests whether the transformed formulas obey the paper's central structural constraint and remain equisatisfiable.
- **Metric**: `nonunit_clauses_added` (lower is better; zero is required for the paper's approach)
- **Run**: `bash scripts/reproduce.sh` or `bash scripts/evaluate.sh all_units`

## Primary: negation_symmetric_cnf
Tests whether preprocessing reduces search on formulas whose satisfying space is invariant under literal complementation.
- **Metric**: `decision_reduction_ratio` (higher is better)
- **Run**: `bash scripts/reproduce.sh` or `bash scripts/evaluate.sh all_units`

## Secondary: rule_ablation
Tests separate preprocessing variants and a structured-clause baseline on the same benchmark family.
- **Metric**: `decision_reduction_ratio` (higher is better), with `status_accuracy` and `nonunit_clauses_added` as safeguards
- **Run**: `bash scripts/reproduce.sh` or `bash scripts/evaluate.sh <comma-separated method names>`
