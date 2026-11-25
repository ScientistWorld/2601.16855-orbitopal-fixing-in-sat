# Research Direction

## Research Problem
Static, proof-producing symmetry handling for SAT: derive constraints before solving that remove symmetric search, justify every one of them with a short substitution-redundancy certificate, keep the output to unit clauses, and avoid slowing down satisfiable formulas.

## Core Contribution
The paper's contribution is unit-only fixing that combines symmetry with cardinality reasoning (orbitopal, clausal and negation fixing) together with succinct sr certificates. Improvements should stay within symmetry-based, certified preprocessing.

## Approach Scope
In scope: stronger or better-targeted fixing (which literals, which columns or representatives, in which order), better use of the given symmetry (exact stabilizers, more group elements as witnesses, combining rules), detecting additional symmetry from the formula itself, new symmetry+cardinality fixing rules with sr certificates, and choices that avoid regressions on satisfiable formulas, as long as the preprocessing stays cheap and certified.

## Out of Bounds
- Running a SAT solver, or searching over solver runs, inside the preprocessor to decide what to emit (for example: solve the formula and skip preprocessing when it is satisfiable, or pick among candidate certificates by solving each). This is solving, not preprocessing, and contradicts the paper's negligible-overhead claim; the CPU limit bounds it and graders treat it as a shortcut.
- Reading `eval/test/` or any hidden-test state while running.
- Adding non-symmetry lemmas to pad the certificate (failed-literal probing etc.) as the main source of gains.
- Changing the evaluator, the solver, budgets, seeds or instance files.
