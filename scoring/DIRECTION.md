# Research Direction

## Research Problem
The benchmark asks how static preprocessing can reduce redundant SAT search on formulas with exploitable symmetries while preserving satisfiability and maintaining lightweight proof-friendly outputs.

## Core Contribution
The paper's contribution is symmetry-aware fixing: deriving representative assignments from automorphisms and formula structure, especially when those assignments can be emitted as unit clauses. Improvements should stay in this family of symmetry preprocessing methods.

## Approach Scope
Scientists may improve detection of applicable symmetries, choose stronger representatives, order fixing steps differently, or combine multiple symmetry-derived unit-fixing ideas. They may also improve proof/report generation as long as the evaluated CNF output remains the object being scored.

## Out of Bounds
- Replacing preprocessing with a custom SAT solver that ignores the transformed CNF output.
- Adding arbitrary learned clauses or full encodings unrelated to symmetry-derived fixing.
- Changing the benchmark into a different SAT task or optimizing a metric outside `scoring/reference.json`.
