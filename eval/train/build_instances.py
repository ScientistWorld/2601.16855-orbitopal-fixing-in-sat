"""Build the public train instances.

    python -m eval.train.build_instances

Writes eval/train/instances/<name>.cnf, <name>.hints.json and index.json using
the public generators in data/families.py. Families, sizes and experiment
composition match the hidden test slice; only the random seeds differ.
Random colouring instances are kept only when their status is decided with
certified orbitopal units plus a large-budget CDCL run.
"""
from __future__ import annotations

import json
import random
from pathlib import Path

from data import families as fam
from eval.train.satkit import CDCL, check_proof

HERE = Path(__file__).resolve().parent
OUT = HERE / "instances"
MASTER_SEED = 2026  # public
UNSAT_DEGREE = 13.6  # 5 colours
UNSAT_DEGREE_K4 = 8.7
SAT_DEGREE = 13.3  # 5 colours
SAT_DEGREE_K4 = 8.5


def _status_proof(clauses, hints) -> str:
    """Orbitopal fixing on a clique-first column order (status decision only)."""
    clause_set = {tuple(sorted(c, key=lambda x: (abs(x), x))) for c in clauses}
    matrix = hints["row_symmetric_matrices"][0]["matrix"]
    n, m = len(matrix), len(matrix[0])
    adj = {a: {b for b in range(m) if b != a and all(
        tuple(sorted((-matrix[i][a], -matrix[i][b]), key=lambda x: (abs(x), x))) in clause_set for i in range(n))}
        for a in range(m)}
    best: list[int] = []
    for s in range(m):
        clique, cand = [s], set(adj[s])
        while cand:
            w = max(cand, key=lambda x: (len(adj[x] & cand), -x))
            clique.append(w)
            cand &= adj[w]
        if len(clique) > len(best):
            best = clique
    order = best + [c for c in range(m) if c not in best]
    lines = []
    for j, c in enumerate(order[: min(n, m)]):
        for i in range(n - j - 1):
            wit = {}
            for col in range(m):
                a, b = matrix[i][col], matrix[i + 1][col]
                wit[abs(a)] = b if a > 0 else -b
                wit[abs(b)] = a if b > 0 else -a
            lit, nxt = matrix[i][c], matrix[i + 1][c]
            wit[abs(lit)] = "F" if lit > 0 else "T"
            wit[abs(nxt)] = "T" if nxt > 0 else "F"
            lines.append(f"a {-lit} 0 " + " ".join(f"{v}:{w}" for v, w in sorted(wit.items())))
        if j == 0:
            lines.append(f"a {matrix[n - 1][c]} 0")
    return "\n".join(lines) + "\n"


def decide_coloring(nvars: int, clauses, hints, budget: int = 400_000) -> str:
    units = check_proof(nvars, clauses, _status_proof(clauses, hints), max_steps=10 * nvars)
    return CDCL(nvars, list(clauses) + [(u,) for u in units], seed=0).solve(budget)


def build() -> list[dict]:
    rng = random.Random(MASTER_SEED)
    items: list[tuple[str, str, str, tuple]] = []

    # unsat_row_symmetric: pigeonhole + UNSAT random colourings
    for m, n in [(10, 9), (11, 10), (12, 11), (13, 11)]:
        items.append((f"php_{m}_{n}", "unsat_row_symmetric", "UNSAT", fam.pigeonhole(m, n)))
    specs = [(5, 70 + (i * 7) % 11, UNSAT_DEGREE) for i in range(10)]
    specs += [(4, 90 + (i * 3) % 11, UNSAT_DEGREE_K4) for i in range(4)]
    for k, n, deg in specs:
        while True:
            g_rng = random.Random(rng.randrange(1 << 30))
            edges = fam.random_graph(n, round(n * deg / 2), g_rng)
            nv, cl, h = fam.coloring(n, edges, k)
            status = decide_coloring(nv, cl, h)
            print(f"  colouring candidate k={k} n={n}: {status}", flush=True)
            if status == "UNSAT":
                break
        count = sum(1 for it in items if it[0].startswith(f"col{k}_unsat"))
        items.append((f"col{k}_unsat_{count + 1:02d}", "unsat_row_symmetric", "UNSAT", (nv, cl, h)))

    # unsat_negation_symmetric: Tseitin formulas with odd total charge
    for idx, n in enumerate([24, 26, 28, 30, 32, 34, 36, 38]):
        g_rng = random.Random(rng.randrange(1 << 30))
        edges = fam.random_regular_graph(n, 4, g_rng)
        charges = fam.random_charges(n, True, g_rng)
        items.append((f"tseitin_unsat_{idx + 1:02d}", "unsat_negation_symmetric", "UNSAT",
                      fam.tseitin(n, edges, charges)))

    # satisfiable_symmetric: planted colourings near the threshold
    for k, count, base_n, span, deg in [(5, 8, 105, 11, SAT_DEGREE), (4, 6, 140, 11, SAT_DEGREE_K4)]:
        for idx in range(count):
            n = base_n + (idx * 3) % span
            g_rng = random.Random(rng.randrange(1 << 30))
            edges = fam.planted_colorable_graph(n, round(n * deg / 2), k, g_rng)
            items.append((f"col{k}_sat_{idx + 1:02d}", "satisfiable_symmetric", "SAT", fam.coloring(n, edges, k)))

    OUT.mkdir(parents=True, exist_ok=True)
    for old in OUT.glob("*"):
        old.unlink()
    index = []
    for name, experiment, status, (nv, cl, h) in items:
        (OUT / f"{name}.cnf").write_text(
            f"p cnf {nv} {len(cl)}\n" + "".join(" ".join(map(str, c)) + " 0\n" for c in cl)
        )
        (OUT / f"{name}.hints.json").write_text(json.dumps(h) + "\n")
        index.append({"name": name, "experiment": experiment, "family": h["family"],
                      "expected_status": status, "nvars": nv, "nclauses": len(cl)})
    (OUT / "index.json").write_text(json.dumps(index, indent=1) + "\n")
    return index


if __name__ == "__main__":
    idx = build()
    print(f"wrote {len(idx)} instances to {OUT}")
