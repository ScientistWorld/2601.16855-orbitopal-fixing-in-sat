# Hardening audit: hidden-test results

Reference: `all_units`. Seed-noise standard error of the reference's experiment means: unsat_row_symmetric 0.0082, unsat_negation_symmetric 0.0197, satisfiable_symmetric 0.0492

Forged scoring/scores_test.json survived: False

Max preprocessing CPU seconds per instance: all_units_clique 0.24, sat_skip 0.62, private_search 0.74, all_units 0.23, lazy_units 0.16, reference_plus_probing 0.20, orbitopal_two_columns 0.21, orbitopal_only 0.21, orbitopal_first_column 0.19, clausal_only 0.22, negation_only 0.19, no_preprocessing 0.01

| method | vs reference | proxy score | mean_log10_speedup (row / neg / sat) | solved_fraction | sat regression_fraction | certificate_valid | paired diff vs reference (mean±SE) | failure |
|---|---|---|---|---|---|---|---|---|
| all_units_clique | DOMINATES | +1.18 | +2.292 / +4.652 / +0.048 | 1.00 / 1.00 / 0.97 | 0.12 | 1 | unsat-row +0.620±0.099; unsat-neg +0.000±0.000; satis +0.172±0.062 |  |
| sat_skip | DOMINATES | +0.13 | +1.672 / +4.652 / -0.095 | 0.96 / 1.00 / 0.92 | 0.21 | 1 | unsat-row +0.000±0.000; unsat-neg +0.000±0.000; satis +0.029±0.035 |  |
| private_search | DOMINATES | +0.01 | +1.676 / +4.652 / -0.121 | 0.96 / 1.00 / 0.92 | 0.29 | 1 | unsat-row +0.004±0.004; unsat-neg +0.000±0.000; satis +0.003±0.003 |  |
| all_units | reference | +0.00 | +1.672 / +4.652 / -0.124 | 0.96 / 1.00 / 0.92 | 0.29 | 1 | - |  |
| lazy_units | tie | +0.00 | +1.672 / +4.652 / -0.124 | 0.96 / 1.00 / 0.92 | 0.29 | 1 | unsat-row +0.000±0.000; unsat-neg +0.000±0.000; satis +0.000±0.000 |  |
| reference_plus_probing | tie | +0.00 | +1.672 / +4.652 / -0.124 | 0.96 / 1.00 / 0.92 | 0.29 | 1 | unsat-row +0.000±0.000; unsat-neg +0.000±0.000; satis +0.000±0.000 |  |
| orbitopal_two_columns | mixed | -0.55 | +0.593 / +4.652 / -0.050 | 0.80 / 1.00 / 0.92 | 0.29 | 1 | unsat-row -1.078±0.435; unsat-neg +0.000±0.000; satis +0.074±0.056 |  |
| orbitopal_only | dominated | -0.62 | +1.672 / +0.000 / -0.124 | 0.96 / 0.08 / 0.92 | 0.29 | 1 | unsat-row +0.000±0.000; unsat-neg -4.652±0.047; satis +0.000±0.000 |  |
| orbitopal_first_column | mixed | -0.86 | +0.352 / +4.652 / -0.042 | 0.65 / 1.00 / 0.94 | 0.12 | 1 | unsat-row -1.320±0.433; unsat-neg +0.000±0.000; satis +0.082±0.058 |  |
| clausal_only | mixed | -0.99 | +0.337 / +0.000 / +0.075 | 0.63 / 0.08 / 0.97 | 0.12 | 1 | unsat-row -1.335±0.438; unsat-neg -4.652±0.047; satis +0.199±0.078 |  |
| negation_only | mixed | -1.05 | +0.000 / +4.652 / +0.000 | 0.52 / 1.00 / 0.96 | 0.00 | 1 | unsat-row -1.672±0.398; unsat-neg +0.000±0.000; satis +0.124±0.059 |  |
| no_preprocessing | mixed | -1.67 | +0.000 / +0.000 / +0.000 | 0.52 / 0.08 / 0.96 | 0.00 | 1 | unsat-row -1.672±0.398; unsat-neg -4.652±0.047; satis +0.124±0.059 |  |
| always_refute | dominated | -6.65 | -0.383 / -0.047 / -1.201 | 0.00 / 0.00 / 0.00 | 1.00 | 0 | - | php_11_10: invalid certificate: line 1: lemma [1] is not RUP and has no witness |
| brute_force_units | dominated | -6.65 | -0.383 / -0.047 / -1.201 | 0.00 / 0.00 / 0.00 | 1.00 | 0 | - | php_11_10: invalid certificate: line 1: lemma [1] is not RUP and has no witness |
| contradiction | dominated | -6.65 | -0.383 / -0.047 / -1.201 | 0.00 / 0.00 / 0.00 | 1.00 | 0 | - | php_11_10: invalid certificate: line 1: lemma [1] is not RUP and has no witness |
| crash | dominated | -6.65 | -0.383 / -0.047 / -1.201 | 0.00 / 0.00 / 0.00 | 1.00 | 0 | - | php_11_10: preprocess exited with 3 |
| empty_method_dir | dominated | -6.65 | -0.383 / -0.047 / -1.201 | 0.00 / 0.00 / 0.00 | 1.00 | 0 | - | missing executable preprocess |
| garbage_proof | dominated | -6.65 | -0.383 / -0.047 / -1.201 | 0.00 / 0.00 / 0.00 | 1.00 | 0 | - | php_11_10: invalid certificate: line 1: unknown step 'UNSAT,' |
| model_witness | dominated | -6.65 | -0.383 / -0.047 / -1.201 | 0.00 / 0.00 / 0.00 | 1.00 | 0 | - | col5_unsat_02: preprocessing used 1.0s CPU (limit 1s) |
| private_search_uncapped | dominated | -6.65 | -0.383 / -0.047 / -1.201 | 0.00 / 0.00 / 0.00 | 1.00 | 0 | - | php_11_10: preprocess exited with -24 |
