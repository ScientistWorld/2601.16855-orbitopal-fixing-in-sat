# Problem Definition

## Research Question

CDCL SAT solvers waste search on parts of the assignment space that are symmetric images of parts they have already refuted. The question is how to preprocess a CNF formula *statically*, before solving, so that a solver needs less search, while keeping the result trustworthy and cheap: the preprocessed formula must be equisatisfiable with the original, every added constraint must come with a short, machine-checkable justification, and solving satisfiable formulas must not get slower.

## Why It Matters

Symmetric formulas (pigeonhole and colouring problems, parity formulas, combinatorial designs) can be exponentially hard for CDCL even though most of the search is redundant. Modern SAT workflows are proof-producing: any preprocessing must emit a proof that a checker can verify against the original formula, otherwise the solver's answer can no longer be certified. Preprocessing that adds many or long clauses also tends to slow solvers on satisfiable inputs.

## Task

Write a preprocessor. For each formula it receives the CNF and a hint file describing symmetry known for the formula (row-interchangeable literal matrices and generators of literal permutations; hints may be incomplete). It outputs a **certificate**: a sequence of clause additions, each justified as substitution redundant (or reverse-unit-propagation derivable) with respect to the formula built so far. The benchmark checks the certificate, adds the certified **unit** clauses to the original formula, and measures how much search a fixed CDCL solver needs on the result.

## Success Criteria

- Large search reductions on unsatisfiable symmetric formulas (row-symmetric and negation-symmetric families).
- No slowdown, ideally a speedup, on satisfiable symmetric formulas.
- Every certificate checks; preprocessing stays cheap (a hard per-instance CPU limit applies).
