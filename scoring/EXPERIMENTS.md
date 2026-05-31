# Experiment Overview

## synthetic_php
Tests whether a preprocessing system reduces search effort on small but symmetry-rich unsatisfiable assignment problems. This experiment is the compact reproduction of the paper's main claim that symmetry handling can make synthetic formulas substantially easier for a SAT solver.

## unit_only_constraint
Tests whether the preprocessing output keeps the structural constraint emphasized by the paper: the added information should be lightweight and should not change the SAT/UNSAT answer. This prevents methods from improving search by adding arbitrary large constraints.

## negation_symmetric_cnf
Tests whether a preprocessing system can reduce search effort on formulas with complement symmetry. This gives the benchmark a second synthetic condition beyond assignment-style pigeonhole formulas.

## rule_ablation
Compares the combined configuration with the individual fixing-rule configurations on the compact generated benchmark set. This mirrors the paper's setting-level comparison at a smaller scale and checks whether the combined approach covers the strengths of the separate rules.
