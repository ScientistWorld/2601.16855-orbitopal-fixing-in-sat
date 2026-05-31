from __future__ import annotations

import argparse
import json
from pathlib import Path

from eval.sat_utils import read_dimacs, simplify_formula, write_dimacs


def add_row_lex_leader_clauses(nvars: int, metadata: dict) -> tuple[int, list[tuple[int, ...]]]:
    clauses: list[tuple[int, ...]] = []
    next_var = nvars + 1

    for item in metadata.get("row_symmetric_matrices", []):
        matrix = item["matrix"]
        nrows = len(matrix)
        ncols = len(matrix[0]) if matrix else 0
        for row in range(nrows - 1):
            upper = matrix[row]
            lower = matrix[row + 1]
            clauses.append((-upper[0], lower[0]))
            prefix_equal = None
            for col in range(1, ncols):
                if col == 1:
                    prefix_equal = next_var
                    next_var += 1
                    prev_prefix_terms = (upper[0], lower[0])
                else:
                    assert prefix_equal is not None
                    current = next_var
                    next_var += 1
                    prev_prefix_terms = (prefix_equal, upper[col - 1], lower[col - 1])
                    prefix_equal = current

                # If the previous prefix is equal, continue the equality chain
                # when this column also matches. The chain activates the
                # corresponding lex-leader clause below.
                if col == 1:
                    clauses.append((-upper[0], -lower[0], prefix_equal))
                    clauses.append((upper[0], lower[0], prefix_equal))
                else:
                    old_prefix, prev_upper, prev_lower = prev_prefix_terms
                    clauses.append((-old_prefix, -prev_upper, -prev_lower, prefix_equal))
                    clauses.append((-old_prefix, prev_upper, prev_lower, prefix_equal))

                clauses.append((-prefix_equal, -upper[col], lower[col]))
    return next_var - 1, clauses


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
    out_nvars, lex_clauses = add_row_lex_leader_clauses(nvars, metadata)
    write_dimacs(args.out_cnf, out_nvars, clauses + lex_clauses)
    Path(args.report).write_text(json.dumps({
        "input": args.cnf,
        "output": args.out_cnf,
        "unit_clauses_added": 0,
        "nonunit_clauses_added": len(lex_clauses),
        "units": [],
    }, indent=2) + "\n")


if __name__ == "__main__":
    main()
