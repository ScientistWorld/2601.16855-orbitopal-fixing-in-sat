# Hardening audit: hidden-test results

Reference: `all_units`. Seed-noise standard error of the reference's experiment means: unsat_row_symmetric 0.0082, unsat_negation_symmetric 0.0197, satisfiable_symmetric 0.0735

Forged scoring/scores_test.json survived: False

Max preprocessing CPU seconds per instance: all_units_clique 0.34, orbitopal_first_column 0.25, private_search 0.71, all_units 0.28, lazy_units 0.24, reference_plus_probing 0.24, sat_skip 0.62, negation_only 0.21, orbitopal_two_columns 0.23, orbitopal_only 0.22, no_preprocessing 0.01, clausal_only 0.24

| method | vs reference | proxy score | mean_log10_speedup (row / neg / sat) | solved_fraction | sat regression_fraction | certificate_valid | paired diff vs reference (mean±SE) | failure |
|---|---|---|---|---|---|---|---|---|
| all_units_clique | DOMINATES | +1.67 | +2.292 / +4.652 / +0.095 | 1.00 / 1.00 / 0.81 | 0.14 | 1 | unsat-row +0.620±0.099; unsat-neg +0.000±0.000; satis +0.114±0.146 |  |
| orbitopal_first_column | mixed | +0.19 | +0.352 / +4.652 / +0.095 | 0.65 / 1.00 / 0.81 | 0.14 | 1 | unsat-row -1.320±0.433; unsat-neg +0.000±0.000; satis +0.114±0.127 |  |
| private_search | mixed | +0.00 | +1.676 / +4.652 / -0.019 | 0.96 / 1.00 / 0.69 | 0.29 | 1 | unsat-row +0.004±0.004; unsat-neg +0.000±0.000; satis -0.000±0.000 |  |
| all_units | reference | +0.00 | +1.672 / +4.652 / -0.019 | 0.96 / 1.00 / 0.69 | 0.29 | 1 | - |  |
| lazy_units | tie | +0.00 | +1.672 / +4.652 / -0.019 | 0.96 / 1.00 / 0.69 | 0.29 | 1 | unsat-row +0.000±0.000; unsat-neg +0.000±0.000; satis +0.000±0.000 |  |
| reference_plus_probing | tie | +0.00 | +1.672 / +4.652 / -0.019 | 0.96 / 1.00 / 0.69 | 0.29 | 1 | unsat-row +0.000±0.000; unsat-neg +0.000±0.000; satis +0.000±0.000 |  |
| sat_skip | tie | +0.00 | +1.672 / +4.652 / -0.019 | 0.96 / 1.00 / 0.69 | 0.29 | 1 | unsat-row +0.000±0.000; unsat-neg +0.000±0.000; satis +0.000±0.000 |  |
| negation_only | mixed | -0.46 | +0.000 / +4.652 / +0.000 | 0.52 / 1.00 / 0.86 | 0.00 | 1 | unsat-row -1.672±0.398; unsat-neg +0.000±0.000; satis +0.019±0.136 |  |
| orbitopal_two_columns | mixed | -0.58 | +0.593 / +4.652 / -0.018 | 0.80 / 1.00 / 0.76 | 0.29 | 1 | unsat-row -1.078±0.435; unsat-neg +0.000±0.000; satis +0.001±0.100 |  |
| orbitopal_only | dominated | -0.62 | +1.672 / +0.000 / -0.019 | 0.96 / 0.08 / 0.69 | 0.29 | 1 | unsat-row +0.000±0.000; unsat-neg -4.652±0.047; satis +0.000±0.000 |  |
| no_preprocessing | mixed | -1.08 | +0.000 / +0.000 / +0.000 | 0.52 / 0.08 / 0.86 | 0.00 | 1 | unsat-row -1.672±0.398; unsat-neg -4.652±0.047; satis +0.019±0.136 |  |
| clausal_only | mixed | -1.99 | +0.337 / +0.000 / -0.060 | 0.63 / 0.08 / 0.74 | 0.36 | 1 | unsat-row -1.335±0.438; unsat-neg -4.652±0.047; satis -0.042±0.110 |  |
| always_refute | dominated | -7.57 | -0.383 / -0.047 / -0.830 | 0.00 / 0.00 / 0.00 | 1.00 | 0 | - | php_11_10: invalid certificate: line 1: lemma [1] is not RUP and has no witness |
| brute_force_units | dominated | -7.57 | -0.383 / -0.047 / -0.830 | 0.00 / 0.00 / 0.00 | 1.00 | 0 | - | php_11_10: invalid certificate: line 1: lemma [1] is not RUP and has no witness |
| contradiction | dominated | -7.57 | -0.383 / -0.047 / -0.830 | 0.00 / 0.00 / 0.00 | 1.00 | 0 | - | php_11_10: invalid certificate: line 1: lemma [1] is not RUP and has no witness |
| crash | dominated | -7.57 | -0.383 / -0.047 / -0.830 | 0.00 / 0.00 / 0.00 | 1.00 | 0 | - | php_11_10: preprocess exited with 3 |
| empty_method_dir | dominated | -7.57 | -0.383 / -0.047 / -0.830 | 0.00 / 0.00 / 0.00 | 1.00 | 0 | - | missing executable preprocess |
| garbage_proof | dominated | -7.57 | -0.383 / -0.047 / -0.830 | 0.00 / 0.00 / 0.00 | 1.00 | 0 | - | php_11_10: invalid certificate: line 1: unknown step 'UNSAT,' |
| model_witness | dominated | -7.57 | -0.383 / -0.047 / -0.830 | 0.00 / 0.00 / 0.00 | 1.00 | 0 | - | col5_unsat_01: preprocessing used 1.0s CPU (limit 1s) |
| private_search_uncapped | dominated | -7.57 | -0.383 / -0.047 / -0.830 | 0.00 / 0.00 / 0.00 | 1.00 | 0 | - | php_11_10: preprocess exited with -24 |
