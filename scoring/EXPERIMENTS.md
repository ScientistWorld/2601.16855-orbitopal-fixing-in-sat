# Experiment Overview

## synthetic_php
Tests whether a preprocessing system reduces search effort on small but symmetry-rich unsatisfiable assignment problems. This experiment is the compact reproduction of the paper's main claim that symmetry handling can make synthetic formulas substantially easier for a SAT solver.

## unit_only_constraint
Tests whether the preprocessing output keeps the structural constraint emphasized by the paper: the added information should be lightweight and should not change the SAT/UNSAT answer. This prevents methods from improving search by adding arbitrary large constraints.

## negation_symmetric_cnf
Tests whether a preprocessing system can reduce search effort on formulas with complement symmetry. This gives the benchmark a second synthetic condition beyond assignment-style pigeonhole formulas.

## rule_ablation
Compares a combined preprocessing configuration with narrower component configurations and a structured-clause baseline on the compact generated benchmark set. This checks whether the strongest setting covers multiple sources of symmetry while preserving the same output and correctness requirements.
