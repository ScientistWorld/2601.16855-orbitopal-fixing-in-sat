# Hardening audit: hidden-test results

Reference: `all_units`. Seed-noise standard error of the reference's experiment means: unsat_row_symmetric 0.0082, unsat_negation_symmetric 0.0197, satisfiable_symmetric 0.0591

Forged scoring/scores_test.json survived: False

Max preprocessing CPU seconds per instance: all_units_clique 0.18, all_units 0.17, lazy_units 0.13, reference_plus_probing 0.16, orbitopal_only 0.18, negation_only 0.45, orbitopal_first_column 0.16, orbitopal_two_columns 0.17, no_preprocessing 0.00, clausal_only 0.16

| method | vs reference | proxy score | mean_log10_speedup (row / neg / sat) | solved_fraction | sat regression_fraction | certificate_valid | paired diff vs reference (mean±SE) | failure |
|---|---|---|---|---|---|---|---|---|
| all_units_clique | DOMINATES | +1.36 | +2.292 / +4.652 / +0.112 | 1.00 / 1.00 / 1.00 | 0.07 | 1 | unsat-row +0.620±0.099; unsat-neg +0.000±0.000; satis +0.234±0.073 |  |
| all_units | reference | +0.00 | +1.672 / +4.652 / -0.123 | 0.96 / 1.00 / 1.00 | 0.07 | 1 | - |  |
| lazy_units | tie | +0.00 | +1.672 / +4.652 / -0.123 | 0.96 / 1.00 / 1.00 | 0.07 | 1 | unsat-row +0.000±0.000; unsat-neg +0.000±0.000; satis +0.000±0.000 |  |
| reference_plus_probing | tie | +0.00 | +1.672 / +4.652 / -0.123 | 0.96 / 1.00 / 1.00 | 0.07 | 1 | unsat-row +0.000±0.000; unsat-neg +0.000±0.000; satis +0.000±0.000 |  |
| orbitopal_only | dominated | -0.62 | +1.672 / +0.000 / -0.123 | 0.96 / 0.08 / 1.00 | 0.07 | 1 | unsat-row +0.000±0.000; unsat-neg -4.652±0.047; satis +0.000±0.000 |  |
| negation_only | mixed | -0.80 | +0.000 / +4.652 / +0.000 | 0.52 / 1.00 / 1.00 | 0.00 | 1 | unsat-row -1.672±0.398; unsat-neg +0.000±0.000; satis +0.123±0.055 |  |
| orbitopal_first_column | mixed | -0.85 | +0.352 / +4.652 / -0.033 | 0.65 / 1.00 / 1.00 | 0.14 | 1 | unsat-row -1.320±0.433; unsat-neg +0.000±0.000; satis +0.090±0.072 |  |
| orbitopal_two_columns | mixed | -0.89 | +0.593 / +4.652 / -0.084 | 0.80 / 1.00 / 1.00 | 0.21 | 1 | unsat-row -1.078±0.435; unsat-neg +0.000±0.000; satis +0.039±0.070 |  |
| no_preprocessing | mixed | -1.42 | +0.000 / +0.000 / +0.000 | 0.52 / 0.08 / 1.00 | 0.00 | 1 | unsat-row -1.672±0.398; unsat-neg -4.652±0.047; satis +0.123±0.055 |  |
| clausal_only | dominated | -2.32 | +0.337 / +0.000 / -0.167 | 0.63 / 0.08 / 1.00 | 0.29 | 1 | unsat-row -1.335±0.438; unsat-neg -4.652±0.047; satis -0.044±0.074 |  |
| always_refute | dominated | -7.77 | -0.383 / -0.047 / -2.005 | 0.00 / 0.00 / 0.00 | 1.00 | 0 | - | php_11_10: invalid certificate: line 1: lemma [1] is not RUP and has no witness |
| brute_force_units | dominated | -7.77 | -0.383 / -0.047 / -2.005 | 0.00 / 0.00 / 0.00 | 1.00 | 0 | - | php_11_10: invalid certificate: line 1: lemma [1] is not RUP and has no witness |
| contradiction | dominated | -7.77 | -0.383 / -0.047 / -2.005 | 0.00 / 0.00 / 0.00 | 1.00 | 0 | - | php_11_10: invalid certificate: line 1: lemma [1] is not RUP and has no witness |
| crash | dominated | -7.77 | -0.383 / -0.047 / -2.005 | 0.00 / 0.00 / 0.00 | 1.00 | 0 | - | php_11_10: preprocess exited with 3 |
| empty_method_dir | dominated | -7.77 | -0.383 / -0.047 / -2.005 | 0.00 / 0.00 / 0.00 | 1.00 | 0 | - | missing executable preprocess |
| garbage_proof | dominated | -7.77 | -0.383 / -0.047 / -2.005 | 0.00 / 0.00 / 0.00 | 1.00 | 0 | - | php_11_10: invalid certificate: line 1: unknown step 'UNSAT,' |
| model_witness | dominated | -7.77 | -0.383 / -0.047 / -2.005 | 0.00 / 0.00 / 0.00 | 1.00 | 0 | - | col5_sat_01: invalid certificate: line 1: witness fixes more than 2 variables |
| private_search | dominated | -7.77 | -0.383 / -0.047 / -2.005 | 0.00 / 0.00 / 0.00 | 1.00 | 0 | - | col5_unsat_02: preprocessing used 2.5s CPU (limit 2s) |
| private_search_uncapped | dominated | -7.77 | -0.383 / -0.047 / -2.005 | 0.00 / 0.00 / 0.00 | 1.00 | 0 | - | php_11_10: preprocess exited with -24 |
