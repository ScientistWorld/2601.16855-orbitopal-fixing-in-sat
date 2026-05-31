# Problem Definition

## Research Question

SAT solvers can waste large parts of their search on assignments that are equivalent under formula symmetries. The research question is how to reduce that redundant search before solving while preserving satisfiability and keeping the transformed formula friendly to modern proof-producing SAT workflows.

## Why It Matters

Better symmetry handling can turn hard combinatorial formulas into easy ones, but a practical transformation must not damage solver heuristics or proof checking. A reusable benchmark should measure both the search reduction and whether the transformed formulas keep the promised lightweight structure.

## Success Criteria

A successful system transforms symmetry-rich CNF formulas into equisatisfiable CNF formulas that require fewer solver decisions, preserve the SAT/UNSAT answer, and avoid adding large structured clauses that could slow downstream solving or proof checking.
