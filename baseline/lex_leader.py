from __future__ import annotations

import argparse
import json
from pathlib import Path

from eval.sat_utils import read_dimacs, simplify_formula, write_dimacs


def add_php_lex_units(metadata: dict) -> list[int]:
    # A compact lex-leader-style representative for the PHP matrices: force
    # pigeon j into hole j while available. This is a baseline symmetry breaker
    # that is intentionally not unit-only in general SAT, but here its fixed
    # consequences can be represented as units for comparison.
    units: list[int] = []
    for item in metadata.get("row_symmetric_matrices", []):
        matrix = item["matrix"]
        nrows = len(matrix)
        ncols = len(matrix[0]) if matrix else 0
        for j in range(min(nrows, ncols)):
            units.append(matrix[j][j])
            for i in range(nrows):
                if i != j:
                    units.append(-matrix[i][j])
    return units


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--cnf", required=True)
    parser.add_argument("--metadata", required=True)
    parser.add_argument("--out-cnf", required=True)
    parser.add_argument("--report", required=True)
    args = parser.parse_args()
    nvars, clauses = read_dimacs(args.cnf)
    clauses = simplify_formula(clauses)
    metadata = json.loads(Path(args.metadata).read_text())
    units = []
    for lit in add_php_lex_units(metadata):
        if lit not in units and -lit not in units:
            units.append(lit)
    write_dimacs(args.out_cnf, nvars, clauses + [(lit,) for lit in units])
    Path(args.report).write_text(json.dumps({
        "input": args.cnf,
        "output": args.out_cnf,
        "unit_clauses_added": len(units),
        "nonunit_clauses_added": 0,
        "units": units,
    }, indent=2) + "\n")


if __name__ == "__main__":
    main()
