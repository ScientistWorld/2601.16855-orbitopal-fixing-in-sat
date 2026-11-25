"""Private copy of the instance-family generators for the hidden test slice.

Every generator returns ``(nvars, clauses, hints)``. ``hints`` describes
symmetry that is known by construction, in the form a symmetry-detection tool
would report it:

* ``row_symmetric_matrices``: list of ``{"matrix": [[lit, ...], ...]}``; any
  two rows of each matrix can be swapped by a symmetry of the formula.
* ``generators``: list of literal permutations ``{"var": image_literal}``
  (positive variables only; unlisted variables are fixed; negation commutes).

Hints are a convenience. They are not guaranteed to describe the whole
automorphism group, and an evaluator never trusts them: anything derived from
them must be certified against the formula itself.

Families (all appear in the symmetry-breaking literature the paper evaluates
on): pigeonhole formulas, graph k-colouring formulas, and Tseitin parity
formulas on regular graphs.
"""
from __future__ import annotations

import random
from itertools import combinations, product

Clause = tuple[int, ...]


def _swap_generator(rows: list[list[int]], a: int, b: int) -> dict[str, int]:
    gen: dict[str, int] = {}
    for x, y in zip(rows[a], rows[b]):
        gen[str(x)] = y
        gen[str(y)] = x
    return gen


def pigeonhole(pigeons: int, holes: int) -> tuple[int, list[Clause], dict]:
    """PHP(m, n): variable p[i][j] = pigeon j sits in hole i. UNSAT iff m > n."""
    var = {(i, j): i * pigeons + j + 1 for i in range(holes) for j in range(pigeons)}
    clauses: list[Clause] = [tuple(var[i, j] for i in range(holes)) for j in range(pigeons)]
    for i in range(holes):
        for j, k in combinations(range(pigeons), 2):
            clauses.append((-var[i, j], -var[i, k]))
    matrix = [[var[i, j] for j in range(pigeons)] for i in range(holes)]
    columns = [[var[i, j] for i in range(holes)] for j in range(pigeons)]
    gens = [_swap_generator(matrix, i, i + 1) for i in range(holes - 1)]
    gens += [_swap_generator(columns, j, j + 1) for j in range(pigeons - 1)]
    hints = {"family": "pigeonhole", "row_symmetric_matrices": [{"matrix": matrix}], "generators": gens}
    return holes * pigeons, clauses, hints


def coloring(num_vertices: int, edges: list[tuple[int, int]], colors: int) -> tuple[int, list[Clause], dict]:
    """Graph k-colouring: x[v][c] = vertex v gets colour c (at-least-one,
    at-most-one, and one conflict clause per edge and colour)."""

    def x(v: int, c: int) -> int:
        return v * colors + c + 1

    clauses: list[Clause] = [tuple(x(v, c) for c in range(colors)) for v in range(num_vertices)]
    for v in range(num_vertices):
        for a, b in combinations(range(colors), 2):
            clauses.append((-x(v, a), -x(v, b)))
    for u, v in edges:
        for c in range(colors):
            clauses.append((-x(u, c), -x(v, c)))
    matrix = [[x(v, c) for v in range(num_vertices)] for c in range(colors)]
    gens = [_swap_generator(matrix, c, c + 1) for c in range(colors - 1)]
    hints = {"family": "coloring", "row_symmetric_matrices": [{"matrix": matrix}], "generators": gens}
    return num_vertices * colors, clauses, hints


def tseitin(num_vertices: int, edges: list[tuple[int, int]], charges: list[int]) -> tuple[int, list[Clause], dict]:
    """Tseitin parity formula: one variable per edge, the edges at each vertex
    have parity equal to the vertex charge. UNSAT iff the total charge is odd
    (connected graph). Hints list one negation symmetry per fundamental cycle
    of a BFS spanning tree (flipping all edges of a cycle keeps every parity)."""
    evar = {e: i + 1 for i, e in enumerate(edges)}
    incident: dict[int, list[int]] = {v: [] for v in range(num_vertices)}
    for e in edges:
        incident[e[0]].append(evar[e])
        incident[e[1]].append(evar[e])
    clauses: list[Clause] = []
    for v in range(num_vertices):
        vs = incident[v]
        for bits in product((0, 1), repeat=len(vs)):
            if sum(bits) % 2 != charges[v]:
                clauses.append(tuple(-x if b else x for x, b in zip(vs, bits)))
    adj: dict[int, list[int]] = {v: [] for v in range(num_vertices)}
    for a, b in edges:
        adj[a].append(b)
        adj[b].append(a)
    parent: dict[int, int | None] = {0: None}
    order = [0]
    for u in order:
        for w in sorted(adj[u]):
            if w not in parent:
                parent[w] = u
                order.append(w)
    depth: dict[int, int] = {}
    for v in order:
        p = parent[v]
        depth[v] = 0 if p is None else depth[p] + 1
    tree = {(min(v, p), max(v, p)) for v, p in parent.items() if p is not None}
    gens = []
    for e in edges:
        if e in tree:
            continue
        a, b = e
        cycle = [e]
        while a != b:
            if depth[a] >= depth[b]:
                pa = parent[a]
                assert pa is not None
                cycle.append((min(a, pa), max(a, pa)))
                a = pa
            else:
                pb = parent[b]
                assert pb is not None
                cycle.append((min(b, pb), max(b, pb)))
                b = pb
        gens.append({str(evar[f]): -evar[f] for f in cycle})
    hints = {"family": "tseitin", "row_symmetric_matrices": [], "generators": gens}
    return len(edges), clauses, hints


# ---------------------------------------------------------------------------
# random graphs
# ---------------------------------------------------------------------------
def random_graph(n: int, m: int, rng: random.Random) -> list[tuple[int, int]]:
    """Uniform random graph with n vertices and m edges."""
    pairs = list(combinations(range(n), 2))
    return sorted(rng.sample(pairs, m))


def planted_colorable_graph(n: int, m: int, k: int, rng: random.Random) -> list[tuple[int, int]]:
    """Random graph with m edges that respects a hidden k-colouring (so the
    k-colouring formula is satisfiable)."""
    color = [rng.randrange(k) for _ in range(n)]
    pairs = [(u, v) for u, v in combinations(range(n), 2) if color[u] != color[v]]
    return sorted(rng.sample(pairs, m))


def random_regular_graph(n: int, d: int, rng: random.Random) -> list[tuple[int, int]]:
    """Connected simple d-regular graph via the configuration model."""
    while True:
        stubs = [v for v in range(n) for _ in range(d)]
        rng.shuffle(stubs)
        edges: set[tuple[int, int]] = set()
        ok = True
        for i in range(0, len(stubs), 2):
            a, b = stubs[i], stubs[i + 1]
            e = (min(a, b), max(a, b))
            if a == b or e in edges:
                ok = False
                break
            edges.add(e)
        if not ok:
            continue
        adj: dict[int, list[int]] = {v: [] for v in range(n)}
        for a, b in edges:
            adj[a].append(b)
            adj[b].append(a)
        seen = {0}
        stack = [0]
        while stack:
            u = stack.pop()
            for w in adj[u]:
                if w not in seen:
                    seen.add(w)
                    stack.append(w)
        if len(seen) == n:
            return sorted(edges)


def random_charges(n: int, odd: bool, rng: random.Random) -> list[int]:
    charges = [rng.randrange(2) for _ in range(n)]
    if (sum(charges) % 2 == 1) != odd:
        charges[rng.randrange(n)] ^= 1
    return charges
