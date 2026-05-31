# Paper's Method

## Key Contribution

The paper introduces static SAT symmetry-breaking rules that add only unit clauses. The rules combine formula symmetries with cardinality-style facts and can be justified by substitution redundancy proofs.

## Approach

The first rule is orbitopal fixing: when literals can be arranged in a row-symmetric matrix and each column is a unique literal clause, the method fixes the bottom-left literal true and fixes the upper-triangular region false. The second rule is clausal fixing: if all literals of a clause lie in the same orbit of the current symmetry group, one representative literal can be fixed true. The third rule is negation fixing: if a literal and its negation are in the same orbit, one polarity can be fixed. Repeated applications update usable symmetries through pointwise stabilizers rather than recomputing the full automorphism group.

## Main Claims

The primary claim is that these unit-only fixing rules substantially improve SAT solving on symmetry-rich benchmarks while preserving satisfiability. Secondary claims are that preprocessing overhead is negligible, satisfiable-instance regressions are smaller than lex-leader symmetry breaking, and the proof certificates are succinct and efficient to check.
