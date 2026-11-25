# Overview

- **Paper ID:** 2601.16855
- **Title:** Orbitopal Fixing in SAT
- **Domain:** SAT solving / automated reasoning
- **TL;DR:** Static symmetry breaking that adds only unit clauses, each justified by a substitution-redundancy proof step.

## Short Summary

SAT solvers revisit symmetric regions of the search space. The paper proposes three static fixing rules (orbitopal, clausal, negation fixing) that exploit formula symmetries together with cardinality facts, add only unit clauses, and come with succinct sr proofs. Implemented in satsuma, they improve CaDiCaL on SAT Competition and synthetic symmetry-rich suites with negligible preprocessing cost and small regressions on satisfiable formulas.

## This benchmark

A preprocessor receives a CNF formula plus symmetry hints and returns a certificate. The benchmark checks the certificate against the original formula, adds the certified unit clauses, and counts the conflicts a fixed CDCL solver needs (hardware independent). Three experiments: unsatisfiable row-symmetric formulas (pigeonhole, colouring), unsatisfiable negation-symmetric formulas (Tseitin), and satisfiable colouring formulas (regression check). The hidden test runs every registered preprocessor on formulas only the test holds.

## Key Results (paper)

- Synthetic suite: average CaDiCaL time 3138.6 s unprocessed, 1250.0 s with all fixing rules, 1486.6 s with lex-leader constraints.
- SAT Competition 2025: 1882.9 s → 1694.3 s with all fixing rules.
- Average sr proof checking time a few seconds (dsr-trim), negligible preprocessing time.
