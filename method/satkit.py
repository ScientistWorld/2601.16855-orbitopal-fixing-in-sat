"""SAT tooling used by the method to self-verify its certificates.

* DIMACS reading/writing.
* A deterministic CDCL solver (two watched literals, 1UIP learning, VSIDS,
  phase saving, Luby restarts, LBD-based clause deletion) whose effort is
  measured in conflicts, never in wall-clock time.
* A proof checker for unit-fixing certificates in the substitution-redundancy
  (sr) proof system: every added clause C must satisfy
      G & not C  |-_1  (G & C)|omega
  for the current formula G and the witness substitution omega (RUP when no
  witness is given).

A private copy so that method/ never imports eval/.
"""
from __future__ import annotations

import heapq
import random
from pathlib import Path

Clause = tuple[int, ...]


# --------------------------------------------------------------------------
# DIMACS
# --------------------------------------------------------------------------
def read_dimacs(path: str | Path) -> tuple[int, list[Clause]]:
    return parse_dimacs(Path(path).read_text())


def parse_dimacs(text: str) -> tuple[int, list[Clause]]:
    nvars = 0
    clauses: list[Clause] = []
    cur: list[int] = []
    for raw in text.splitlines():
        line = raw.strip()
        if not line or line[0] in "c%":
            continue
        if line.startswith("p"):
            nvars = int(line.split()[2])
            continue
        for tok in line.split():
            lit = int(tok)
            if lit == 0:
                clauses.append(tuple(cur))
                cur = []
            else:
                cur.append(lit)
    if cur:
        clauses.append(tuple(cur))
    return nvars, clauses


def write_dimacs(path: str | Path, nvars: int, clauses: list[Clause]) -> None:
    lines = [f"p cnf {nvars} {len(clauses)}"]
    lines.extend(" ".join(map(str, c)) + " 0" for c in clauses)
    Path(path).write_text("\n".join(lines) + "\n")


def normalize(clauses: list[Clause]) -> list[Clause]:
    """Drop duplicate literals, tautologies and duplicate clauses (order kept)."""
    seen: set[Clause] = set()
    out: list[Clause] = []
    for c in clauses:
        lits = sorted(set(c), key=lambda x: (abs(x), x))
        if any(-l in lits for l in lits):
            continue
        key = tuple(lits)
        if key in seen:
            continue
        seen.add(key)
        out.append(key)
    return out


def satisfies(clauses: list[Clause], model: dict[int, bool]) -> bool:
    for c in clauses:
        if not any(model.get(abs(l), False) == (l > 0) for l in c):
            return False
    return True


# --------------------------------------------------------------------------
# CDCL solver
# --------------------------------------------------------------------------
def _code(lit: int) -> int:
    return 2 * lit if lit > 0 else -2 * lit + 1


def _luby(i: int) -> int:
    size, seq = 1, 0
    while size < i + 1:
        seq += 1
        size = 2 * size + 1
    while size - 1 != i:
        size = (size - 1) >> 1
        seq -= 1
        i = i % size
    return 1 << seq


class CDCL:
    """Deterministic CDCL. `seed` only perturbs initial variable activities."""

    def __init__(self, nvars: int, clauses: list[Clause], seed: int = 0):
        self.n = nvars
        size = 2 * (nvars + 1)
        self.lval = [0] * size
        self.level = [0] * (nvars + 1)
        self.reason = [-1] * (nvars + 1)
        self.watches: list[list[int]] = [[] for _ in range(size)]
        self.clauses: list[list[int] | None] = []
        self.learnts: list[int] = []
        self.lbd: dict[int, int] = {}
        self.trail: list[int] = []
        self.trail_lim: list[int] = []
        self.qhead = 0
        rng = random.Random(seed)
        self.activity = [0.0] + [rng.random() * 1e-3 for _ in range(nvars)]
        self.var_inc = 1.0
        self.phase = [1] * (nvars + 1)  # 1 = negative polarity first
        self.seen = [0] * (nvars + 1)
        self.heap: list[tuple[float, int]] = [(-self.activity[v], v) for v in range(1, nvars + 1)]
        heapq.heapify(self.heap)
        self.conflicts = 0
        self.decisions = 0
        self.propagations = 0
        self.ok = True
        units: list[int] = []
        for c in normalize(clauses):
            if not c:
                self.ok = False
            elif len(c) == 1:
                units.append(_code(c[0]))
            else:
                self._attach([_code(l) for l in c])
        for p in units:
            if self.lval[p] == -1:
                self.ok = False
            elif self.lval[p] == 0:
                self._enqueue(p, -1)

    def _attach(self, lits: list[int]) -> int:
        ci = len(self.clauses)
        self.clauses.append(lits)
        self.watches[lits[0]].append(ci)
        self.watches[lits[1]].append(ci)
        return ci

    def _enqueue(self, p: int, reason: int) -> None:
        lval = self.lval
        lval[p] = 1
        lval[p ^ 1] = -1
        v = p >> 1
        self.level[v] = len(self.trail_lim)
        self.reason[v] = reason
        self.trail.append(p)

    def _propagate(self) -> int:
        lval = self.lval
        clauses = self.clauses
        watches = self.watches
        trail = self.trail
        level = self.level
        reason = self.reason
        dl = len(self.trail_lim)
        while self.qhead < len(trail):
            p = trail[self.qhead]
            self.qhead += 1
            self.propagations += 1
            false_lit = p ^ 1
            ws = watches[false_lit]
            i = j = 0
            n = len(ws)
            while i < n:
                ci = ws[i]
                i += 1
                c = clauses[ci]
                if c is None:
                    continue
                if c[0] == false_lit:
                    c[0] = c[1]
                    c[1] = false_lit
                first = c[0]
                if lval[first] == 1:
                    ws[j] = ci
                    j += 1
                    continue
                found = False
                for k in range(2, len(c)):
                    lk = c[k]
                    if lval[lk] != -1:
                        c[1] = lk
                        c[k] = false_lit
                        watches[lk].append(ci)
                        found = True
                        break
                if found:
                    continue
                ws[j] = ci
                j += 1
                if lval[first] == -1:
                    while i < n:
                        ws[j] = ws[i]
                        j += 1
                        i += 1
                    del ws[j:]
                    return ci
                lval[first] = 1
                lval[first ^ 1] = -1
                v = first >> 1
                level[v] = dl
                reason[v] = ci
                trail.append(first)
            del ws[j:]
        return -1

    def _cancel_until(self, lvl: int) -> None:
        if len(self.trail_lim) <= lvl:
            return
        lval = self.lval
        phase = self.phase
        heap = self.heap
        act = self.activity
        stop = self.trail_lim[lvl]
        for idx in range(len(self.trail) - 1, stop - 1, -1):
            p = self.trail[idx]
            v = p >> 1
            lval[p] = 0
            lval[p ^ 1] = 0
            phase[v] = p & 1
            self.reason[v] = -1
            heapq.heappush(heap, (-act[v], v))
        del self.trail[stop:]
        del self.trail_lim[lvl:]
        self.qhead = len(self.trail)

    def _bump(self, v: int) -> None:
        act = self.activity
        act[v] += self.var_inc
        if act[v] > 1e100:
            for u in range(1, self.n + 1):
                act[u] *= 1e-100
            self.var_inc *= 1e-100
            self._rebuild_heap()

    def _rebuild_heap(self) -> None:
        lval = self.lval
        self.heap = [(-self.activity[v], v) for v in range(1, self.n + 1) if lval[2 * v] == 0]
        heapq.heapify(self.heap)

    def _analyze(self, confl: int) -> tuple[list[int], int, int]:
        seen = self.seen
        level = self.level
        reason = self.reason
        trail = self.trail
        clauses = self.clauses
        dl = len(self.trail_lim)
        learnt = [0]
        path = 0
        p = -1
        idx = len(trail) - 1
        to_clear: list[int] = []
        while True:
            c = clauses[confl]
            start = 0 if p == -1 else 1
            for k in range(start, len(c)):
                q = c[k]
                v = q >> 1
                if not seen[v] and level[v] > 0:
                    seen[v] = 1
                    to_clear.append(v)
                    self._bump(v)
                    if level[v] >= dl:
                        path += 1
                    else:
                        learnt.append(q)
            while not seen[trail[idx] >> 1]:
                idx -= 1
            p = trail[idx]
            idx -= 1
            confl = reason[p >> 1]
            seen[p >> 1] = 0
            path -= 1
            if path == 0:
                break
        learnt[0] = p ^ 1
        # basic minimisation: drop literals implied by other learnt literals
        kept = [learnt[0]]
        for q in learnt[1:]:
            r = reason[q >> 1]
            if r == -1:
                kept.append(q)
                continue
            rc = clauses[r]
            if all(seen[x >> 1] or level[x >> 1] == 0 for x in rc[1:]):
                continue
            kept.append(q)
        for v in to_clear:
            seen[v] = 0
        learnt = kept
        if len(learnt) == 1:
            bt = 0
        else:
            mi = 1
            for k in range(2, len(learnt)):
                if level[learnt[k] >> 1] > level[learnt[mi] >> 1]:
                    mi = k
            learnt[1], learnt[mi] = learnt[mi], learnt[1]
            bt = level[learnt[1] >> 1]
        lbd = len({level[q >> 1] for q in learnt})
        return learnt, bt, lbd

    def _reduce_db(self) -> None:
        lval = self.lval
        reason = self.reason
        clauses = self.clauses
        cand = []
        keep = []
        for ci in self.learnts:
            c = clauses[ci]
            if c is None:
                continue
            locked = reason[c[0] >> 1] == ci and lval[c[0]] == 1
            if locked or self.lbd[ci] <= 2:
                keep.append(ci)
            else:
                cand.append(ci)
        cand.sort(key=lambda ci: (self.lbd[ci], len(clauses[ci]), ci))
        half = len(cand) // 2
        for ci in cand[half:]:
            clauses[ci] = None
            del self.lbd[ci]
        self.learnts = keep + cand[:half]

    def _pick(self) -> int:
        heap = self.heap
        lval = self.lval
        act = self.activity
        while heap:
            a, v = heapq.heappop(heap)
            if lval[2 * v] == 0 and -a == act[v]:
                return v
        # stale entries only: rebuild once
        self._rebuild_heap()
        while self.heap:
            a, v = heapq.heappop(self.heap)
            if lval[2 * v] == 0:
                return v
        return 0

    def solve(self, budget: int) -> str:
        """Return 'SAT', 'UNSAT' or 'UNKNOWN' (conflict budget exhausted)."""
        if not self.ok:
            return "UNSAT"
        if self._propagate() != -1:
            return "UNSAT"
        restart_idx = 0
        restart_left = 100 * _luby(restart_idx)
        next_reduce = 2000
        reduce_inc = 300
        while True:
            confl = self._propagate()
            if confl != -1:
                self.conflicts += 1
                if not self.trail_lim:
                    return "UNSAT"
                learnt, bt, lbd = self._analyze(confl)
                self._cancel_until(bt)
                if len(learnt) == 1:
                    self._enqueue(learnt[0], -1)
                else:
                    ci = self._attach(learnt)
                    self.learnts.append(ci)
                    self.lbd[ci] = lbd
                    self._enqueue(learnt[0], ci)
                self.var_inc /= 0.95
                if self.conflicts >= budget:
                    return "UNKNOWN"
                restart_left -= 1
                if self.conflicts >= next_reduce:
                    next_reduce += 2000 + reduce_inc
                    reduce_inc += 300
                    self._reduce_db()
                continue
            if restart_left <= 0:
                restart_idx += 1
                restart_left = 100 * _luby(restart_idx)
                self._cancel_until(0)
                continue
            v = self._pick()
            if v == 0:
                return "SAT"
            self.decisions += 1
            self.trail_lim.append(len(self.trail))
            self._enqueue(2 * v + self.phase[v], -1)

    def model(self) -> dict[int, bool]:
        return {v: self.lval[2 * v] == 1 for v in range(1, self.n + 1)}


def run_cdcl(nvars: int, clauses: list[Clause], seed: int, budget: int) -> dict:
    """Solve and verify. Effort is the conflict count (PAR-2 if unsolved)."""
    s = CDCL(nvars, clauses, seed)
    status = s.solve(budget)
    if status == "SAT" and not satisfies(clauses, s.model()):
        status = "ERROR"
    return {"status": status, "conflicts": s.conflicts, "decisions": s.decisions}


# --------------------------------------------------------------------------
# Unit propagation engine used by the proof checker
# --------------------------------------------------------------------------
class UPEngine:
    """Watched-literal unit propagation with permanent root assignments and
    temporary assumption levels."""

    def __init__(self, nvars: int):
        size = 2 * (nvars + 1)
        self.lval = [0] * size
        self.watches: list[list[int]] = [[] for _ in range(size)]
        self.clauses: list[list[int] | None] = []
        self.trail: list[int] = []
        self.qhead = 0
        self.lim: list[int] = []
        self.root_conflict = False

    def _set(self, p: int) -> None:
        self.lval[p] = 1
        self.lval[p ^ 1] = -1
        self.trail.append(p)

    def add_root_clause(self, lits: list[int]) -> int:
        """Add a clause (codes) at root level; returns its id (or -1)."""
        assert not self.lim
        lval = self.lval
        if any(lval[p] == 1 for p in lits):
            ci = len(self.clauses)
            self.clauses.append(None)  # satisfied forever at root
            return ci
        free = [p for p in lits if lval[p] == 0]
        ci = len(self.clauses)
        if not free:
            self.clauses.append(None)
            self.root_conflict = True
            return ci
        if len(free) == 1:
            self.clauses.append(None)
            self._set(free[0])
            if self.propagate():
                self.root_conflict = True
            return ci
        rest = [p for p in lits if lval[p] != 0]
        c = free + rest
        self.clauses.append(c)
        self.watches[c[0]].append(ci)
        self.watches[c[1]].append(ci)
        return ci

    def propagate(self) -> bool:
        """Propagate the queue; return True on conflict."""
        lval = self.lval
        clauses = self.clauses
        watches = self.watches
        trail = self.trail
        while self.qhead < len(trail):
            p = trail[self.qhead]
            self.qhead += 1
            false_lit = p ^ 1
            ws = watches[false_lit]
            i = j = 0
            n = len(ws)
            while i < n:
                ci = ws[i]
                i += 1
                c = clauses[ci]
                if c is None:
                    continue
                if c[0] == false_lit:
                    c[0] = c[1]
                    c[1] = false_lit
                first = c[0]
                if lval[first] == 1:
                    ws[j] = ci
                    j += 1
                    continue
                found = False
                for k in range(2, len(c)):
                    lk = c[k]
                    if lval[lk] != -1:
                        c[1] = lk
                        c[k] = false_lit
                        watches[lk].append(ci)
                        found = True
                        break
                if found:
                    continue
                ws[j] = ci
                j += 1
                if lval[first] == -1:
                    while i < n:
                        ws[j] = ws[i]
                        j += 1
                        i += 1
                    del ws[j:]
                    self.qhead = len(trail)
                    return True
                self._set(first)
            del ws[j:]
        return False

    def assume(self, codes: list[int]) -> bool:
        """Open a level, assert `codes`, propagate. Return True on conflict."""
        self.lim.append(len(self.trail))
        lval = self.lval
        for p in codes:
            if lval[p] == -1:
                self.qhead = len(self.trail)
                return True
            if lval[p] == 0:
                self._set(p)
        return self.propagate()

    def undo(self) -> None:
        stop = self.lim.pop()
        lval = self.lval
        for idx in range(len(self.trail) - 1, stop - 1, -1):
            p = self.trail[idx]
            lval[p] = 0
            lval[p ^ 1] = 0
        del self.trail[stop:]
        self.qhead = len(self.trail)


# --------------------------------------------------------------------------
# sr proof checker
# --------------------------------------------------------------------------
TRUE = "T"
FALSE = "F"


class ProofError(Exception):
    pass


def parse_witness(tokens: list[str], nvars: int) -> dict[int, object]:
    omega: dict[int, object] = {}
    for tok in tokens:
        if ":" not in tok:
            raise ProofError(f"bad witness entry {tok!r}")
        a, b = tok.split(":", 1)
        v = int(a)
        if not 1 <= v <= nvars or v in omega:
            raise ProofError(f"bad witness variable {tok!r}")
        if b in (TRUE, FALSE):
            omega[v] = b
        else:
            t = int(b)
            if t == 0 or abs(t) > nvars:
                raise ProofError(f"bad witness image {tok!r}")
            if t != v:
                omega[v] = t
    return omega


def apply_witness(lit: int, omega: dict[int, object]) -> object:
    img = omega.get(abs(lit))
    if img is None:
        return lit
    if img == TRUE:
        return TRUE if lit > 0 else FALSE
    if img == FALSE:
        return FALSE if lit > 0 else TRUE
    return img if lit > 0 else -img  # type: ignore[operator]


def check_proof(
    nvars: int,
    clauses: list[Clause],
    proof_text: str,
    max_steps: int,
    max_checks: int = 200_000,
    max_constants: int = 2,
    max_width: int = 2,
) -> list[int]:
    """Check a certificate and return the certified unit literals in order.

    Proof lines (blank lines and lines starting with 'c' are ignored):
        a <lits...> 0 [v:img ...]   add lemma; img is a signed literal, T or F
        d <lits...> 0               delete a previously added non-unit lemma
    Raises ProofError on any invalid step.
    """
    base = normalize(clauses)
    engine = UPEngine(nvars)
    formula: list[Clause | None] = []
    occ: list[list[int]] = [[] for _ in range(nvars + 1)]
    index: dict[Clause, int] = {}
    lemma_ids: set[int] = set()

    def add(c: Clause, lemma: bool) -> None:
        cid = len(formula)
        formula.append(c)
        index[c] = cid
        for l in c:
            occ[abs(l)].append(cid)
        if lemma:
            lemma_ids.add(cid)
        engine.add_root_clause([_code(l) for l in c])

    for c in base:
        if not c:
            engine.root_conflict = True
            continue
        add(c, False)

    def rebuild() -> None:
        nonlocal engine
        engine = UPEngine(nvars)
        for c in formula:
            if c is not None:
                engine.add_root_clause([_code(l) for l in c])

    units: list[int] = []
    unit_set: set[int] = set()
    steps = 0
    checks = 0
    for lineno, raw in enumerate(proof_text.splitlines(), 1):
        line = raw.strip()
        if not line or line.startswith("c"):
            continue
        toks = line.split()
        kind = toks[0]
        if kind not in ("a", "d"):
            raise ProofError(f"line {lineno}: unknown step {kind!r}")
        try:
            zero = toks.index("0", 1)
        except ValueError:
            raise ProofError(f"line {lineno}: missing 0 terminator") from None
        try:
            lits = [int(t) for t in toks[1:zero]]
        except ValueError:
            raise ProofError(f"line {lineno}: bad literal") from None
        if not lits or len(set(lits)) != len(lits):
            raise ProofError(f"line {lineno}: empty or repeated-literal clause")
        if any(l == 0 or abs(l) > nvars for l in lits):
            raise ProofError(f"line {lineno}: literal out of range")
        if any(-l in lits for l in lits):
            raise ProofError(f"line {lineno}: tautological clause")
        key = tuple(sorted(lits, key=lambda x: (abs(x), x)))
        if kind == "d":
            cid = index.get(key)
            if cid is None or cid not in lemma_ids or len(key) < 2:
                raise ProofError(f"line {lineno}: only added non-unit lemmas can be deleted")
            formula[cid] = None
            del index[key]
            lemma_ids.discard(cid)
            rebuild()
            continue
        steps += 1
        if steps > max_steps:
            raise ProofError(f"proof exceeds {max_steps} added lemmas")
        if len(lits) > max_width:
            raise ProofError(f"line {lineno}: lemmas wider than {max_width} literals are not allowed")
        omega = parse_witness(toks[zero + 1:], nvars)
        consts = [v for v, img in omega.items() if img in (TRUE, FALSE)]
        if len(consts) > max_constants:
            raise ProofError(f"line {lineno}: witness fixes more than {max_constants} variables")
        moved = set(omega)
        # injectivity of the non-constant part (unlisted variables map to themselves)
        targets: set[int] = set()
        for v, img in omega.items():
            if img in (TRUE, FALSE):
                continue
            t = abs(img)  # type: ignore[arg-type]
            if t in targets or (t not in moved):
                raise ProofError(f"line {lineno}: witness is not injective on literals")
            targets.add(t)
        if key in index:
            continue  # already present: nothing to add
        checks += 1
        if checks > max_checks:
            raise ProofError("proof checking budget exceeded")
        neg_c = [_code(-l) for l in key]
        rup = engine.root_conflict or engine.assume(neg_c)
        if not rup:
            if not omega:
                engine.undo()
                raise ProofError(f"line {lineno}: lemma {list(key)} is not RUP and has no witness")
            lval = engine.lval
            affected: set[int] = set()
            for v in omega:
                affected.update(occ[v])
            todo: list[Clause] = [formula[cid] for cid in sorted(affected) if formula[cid] is not None]  # type: ignore[misc]
            todo.append(key)
            for d in todo:
                mapped: list[int] = []
                sat = False
                for l in d:
                    m = apply_witness(l, omega)
                    if m == TRUE:
                        sat = True
                        break
                    if m == FALSE:
                        continue
                    mapped.append(m)  # type: ignore[arg-type]
                if sat:
                    continue
                mk = tuple(sorted(set(mapped), key=lambda x: (abs(x), x)))
                if any(-l in mk for l in mk):
                    continue
                if mk in index:
                    continue
                codes = [_code(l) for l in mk]
                if any(lval[p] == 1 for p in codes):
                    continue
                checks += 1
                if checks > max_checks:
                    engine.undo()
                    raise ProofError("proof checking budget exceeded")
                ok = engine.assume([p ^ 1 for p in codes])
                engine.undo()
                if not ok:
                    engine.undo()
                    raise ProofError(
                        f"line {lineno}: lemma {list(key)} is not substitution redundant "
                        f"(clause {list(d)} maps to non-implied {list(mk)})"
                    )
        if not engine.root_conflict:
            engine.undo()
        add(key, True)
        if len(key) == 1 and key[0] not in unit_set:
            units.append(key[0])
            unit_set.add(key[0])
    return units
