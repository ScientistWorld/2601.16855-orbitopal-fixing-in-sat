# Experiment Overview

All experiments run the submitted preprocessor on each formula, verify its certificate against the original formula, and compare the search effort of a fixed CDCL solver on the certified formula with the effort on the unprocessed formula (fixed solver seeds, conflict budget with PAR-2). A run that breaks any constraint (invalid certificate, crash, CPU limit) gets the worst value of every metric.

## unsat_row_symmetric (weight 0.50)
Establishes whether certified preprocessing removes redundant search on unsatisfiable formulas whose variables form interchangeable rows: pigeonhole formulas that are out of reach for the unprocessed solver, and random 4- and 5-colouring formulas near the colourability threshold, where search remains after symmetry is handled and better symmetry handling still shows up as fewer conflicts. This is the paper's main synthetic-suite claim.

## unsat_negation_symmetric (weight 0.20)
Establishes whether preprocessing exploits symmetries that map literals to their negations, on unsatisfiable Tseitin parity formulas over random 4-regular graphs. Unprocessed, the solver mostly exhausts its budget; the paper reports that this kind of symmetry makes such formulas easy.

## satisfiable_symmetric (weight 0.30)
The constraint side: satisfiable colouring formulas with a planted colouring near the threshold. Symmetry breaking cannot remove an unsatisfiable search space here and may steer the solver away from easy solutions, so the experiment measures whether the same preprocessing slows solving of satisfiable formulas (a negative mean log speedup), as the paper's claim of small regressions requires. Solver effort on satisfiable formulas is heavy-tailed, so this experiment uses more formulas and solver seeds and ranks only the symmetric speedup.
