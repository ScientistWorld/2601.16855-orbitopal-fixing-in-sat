# Orbitopal Fixing in SAT

<!-- scope-note -->
> [!NOTE]
> **Not a full reproduction of the paper.** This environment keeps the paper's core problem at a reduced scale so it is easy to run. It measures an AI scientist's idea and how well it is carried out, not the full research loop.

| This paper | Scientist World, the framework this environment belongs to |
|:---:|:---:|
| <a href="https://arxiv.org/abs/2601.16855"><img alt="This paper on arXiv" src="https://img.shields.io/badge/arXiv-2601.16855-b31b1b?logo=arxiv&logoColor=white"></a> | <a href="https://arxiv.org/abs/2611.08478"><img alt="Scientist World on arXiv" src="https://img.shields.io/badge/arXiv-2611.08478-b31b1b?logo=arxiv&logoColor=white"></a> <a href="https://github.com/zlab-princeton/scientist_world"><img alt="Scientist World code" src="https://img.shields.io/badge/Code-Scientist_World-181717?logo=github&logoColor=white"></a> <a href="https://github.com/zlab-princeton/scientist_world_cli"><img alt="Command line code" src="https://img.shields.io/badge/Code-Command_line-181717?logo=github&logoColor=white"></a> |

| **Paper ID** | [2601.16855](https://arxiv.org/abs/2601.16855) |
|:---|:---|
| **Domain** | SAT solving / automated reasoning |
| **TL;DR** | The paper adapts orbitopal and related fixing rules to SAT so symmetry breaking can be done by adding only unit clauses. |

## Summary

SAT solvers often revisit symmetric regions of the search space. This paper proposes three static symmetry-breaking rules that exploit formula symmetries and cardinality facts while adding only unit clauses. Implemented in satsuma, the rules improve CaDiCaL performance on SAT Competition and synthetic symmetry-rich suites with low preprocessing overhead and proof-checkable certificates.

## Problem

SAT solvers can waste large parts of their search on assignments that are equivalent under formula symmetries. The research question is how to reduce that redundant search before solving while preserving satisfiability and keeping the transformed formula friendly to modern proof-producing SAT workflows.

## The paper's method

The paper introduces static SAT symmetry-breaking rules that add only unit clauses. The rules combine formula symmetries with cardinality-style facts and can be justified by substitution redundancy proofs.

## Key results of the paper

- On the synthetic suite, the all-unit configuration reduces average runtime from 3138.6 seconds for base CaDiCaL to 1250.0 seconds.
- On SAT Competition 2025 benchmarks, all-units reduces average runtime from 1882.9 seconds to 1694.3 seconds.
- The method adds no non-unit symmetry-breaking clauses and reports low average proof-checking times.

## Run it

```bash
pip install sciworld
sw research 2601.16855 --mode innovate --agent claude-code
sw evaluate 2601.16855
```

## More

The full problem statement, method notes, evaluation protocol and reproduction log are in [DETAILS.md](DETAILS.md).

