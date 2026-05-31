# Overview

- **Paper ID:** 2601.16855
- **Title:** Orbitopal Fixing in SAT
- **Domain:** SAT solving / automated reasoning
- **TL;DR:** The paper adapts orbitopal and related fixing rules to SAT so symmetry breaking can be done by adding only unit clauses.

## Short Summary

SAT solvers often revisit symmetric regions of the search space. This paper proposes three static symmetry-breaking rules that exploit formula symmetries and cardinality facts while adding only unit clauses. Implemented in satsuma, the rules improve CaDiCaL performance on SAT Competition and synthetic symmetry-rich suites with low preprocessing overhead and proof-checkable certificates.

## Key Results

- On the synthetic suite, the all-unit configuration reduces average runtime from 3138.6 seconds for base CaDiCaL to 1250.0 seconds.
- On SAT Competition 2025 benchmarks, all-units reduces average runtime from 1882.9 seconds to 1694.3 seconds.
- The method adds no non-unit symmetry-breaking clauses and reports low average proof-checking times.
