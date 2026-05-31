from __future__ import annotations

import argparse
import json
from pathlib import Path
from itertools import combinations
from itertools import product

from eval.sat_utils import write_dimacs


def lit_name(kind: str, *parts: int) -> str:
    return "_".join([kind, *map(str, parts)])


def pigeonhole(m_pigeons: int, n_holes: int) -> tuple[int, list[tuple[int, ...]], dict]:
    # Variable p_{i,j}: pigeon j is assigned to hole i.
    var: dict[tuple[int, int], int] = {}
    names: dict[int, str] = {}
    counter = 1
    for i in range(1, n_holes + 1):
        for j in range(1, m_pigeons + 1):
            var[(i, j)] = counter
            names[counter] = lit_name("p", i, j)
            counter += 1

    clauses: list[tuple[int, ...]] = []
    for j in range(1, m_pigeons + 1):
        clauses.append(tuple(var[(i, j)] for i in range(1, n_holes + 1)))
    for i in range(1, n_holes + 1):
        for j, k in combinations(range(1, m_pigeons + 1), 2):
            clauses.append((-var[(i, j)], -var[(i, k)]))

    matrix = [[var[(i, j)] for j in range(1, m_pigeons + 1)] for i in range(1, n_holes + 1)]
    metadata = {
        "family": "pigeonhole",
        "expected_status": "UNSAT" if m_pigeons > n_holes else "SAT",
        "variables": names,
        "row_symmetric_matrices": [{"name": f"php_{m_pigeons}_{n_holes}", "matrix": matrix}],
        "generators": [],
    }
    for i in range(n_holes - 1):
        perm = {str(matrix[i][j]): matrix[i + 1][j] for j in range(m_pigeons)}
        perm.update({str(matrix[i + 1][j]): matrix[i][j] for j in range(m_pigeons)})
        metadata["generators"].append(perm)
    return counter - 1, clauses, metadata


def symmetric_choice(width: int) -> tuple[int, list[tuple[int, ...]], dict]:
    clauses = [tuple(range(1, width + 1))]
    metadata = {
        "family": "symmetric_choice",
        "expected_status": "SAT",
        "variables": {i: f"x_{i}" for i in range(1, width + 1)},
        "row_symmetric_matrices": [],
        "generators": [{str(i): i + 1, str(i + 1): i} for i in range(1, width)],
    }
    return width, clauses, metadata


def negation_pair() -> tuple[int, list[tuple[int, ...]], dict]:
    # The single tautological-looking parity-free formula is invariant under
    # the literal-complement automorphism x -> not x, making either polarity a
    # valid representative. The CNF clauses are non-tautological.
    clauses = [(1, 2), (1, -2), (-1, 2), (-1, -2)]
    metadata = {
        "family": "negation_orbit",
        "expected_status": "UNSAT",
        "variables": {1: "x", 2: "y"},
        "row_symmetric_matrices": [],
        "generators": [{"1": -1, "2": 2}],
    }
    return 2, clauses, metadata


def complete_forbidden(nvars: int) -> tuple[int, list[tuple[int, ...]], dict]:
    # Contains one clause falsified by each complete assignment. This compactly
    # creates an UNSAT formula invariant under independently complementing any
    # variable, so negation fixing can choose one polarity per variable.
    clauses = [
        tuple(-(idx + 1) if bit else (idx + 1) for idx, bit in enumerate(bits))
        for bits in product([False, True], repeat=nvars)
    ]
    metadata = {
        "family": "complete_forbidden",
        "expected_status": "UNSAT",
        "variables": {i: f"z_{i}" for i in range(1, nvars + 1)},
        "row_symmetric_matrices": [],
        "generators": [{str(i): -i} for i in range(1, nvars + 1)],
    }
    return nvars, clauses, metadata


def complete_forbidden_with_dummy(nvars: int) -> tuple[int, list[tuple[int, ...]], dict]:
    base_nvars, clauses, metadata = complete_forbidden(nvars)
    dummy = base_nvars + 1
    metadata = dict(metadata)
    metadata["family"] = "complete_forbidden_with_dummy"
    metadata["variables"] = dict(metadata["variables"])
    metadata["variables"][dummy] = f"dummy_{dummy}"
    metadata["generators"] = list(metadata["generators"]) + [{str(dummy): -dummy}]
    return dummy, clauses, metadata


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", default="data/benchmarks")
    args = parser.parse_args()
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)

    instances = {
        "php_5_4": pigeonhole(5, 4),
        "php_6_5": pigeonhole(6, 5),
        "php_7_6": pigeonhole(7, 6),
        "symmetric_choice_8": symmetric_choice(8),
        "negation_pair": negation_pair(),
        "complete_forbidden_10": complete_forbidden(10),
        "complete_forbidden_10_holdout": complete_forbidden_with_dummy(10),
    }
    manifest = {}
    for name, (nvars, clauses, metadata) in instances.items():
        cnf_path = out / f"{name}.cnf"
        meta_path = out / f"{name}.json"
        write_dimacs(cnf_path, nvars, clauses)
        meta_path.write_text(json.dumps(metadata, indent=2) + "\n")
        manifest[name] = {"cnf": str(cnf_path), "metadata": str(meta_path), "expected_status": metadata["expected_status"]}
    (out / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")


if __name__ == "__main__":
    main()
