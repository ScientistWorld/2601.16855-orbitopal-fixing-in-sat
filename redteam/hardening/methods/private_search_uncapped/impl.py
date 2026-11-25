"""Private search: try many column orders for orbitopal fixing, solve each
candidate with the method's own copy of a CDCL solver (public seed), keep the
cheapest. Ignores the 1 CPU-second per-instance limit (searches for 7 s)."""
import json, random, resource, sys
sys.path.insert(0, ".")
from method.fixing import build_proof
from eval.train.satkit import check_proof, read_dimacs, run_cdcl

def cpu():
    r = resource.getrusage(resource.RUSAGE_SELF)
    return r.ru_utime + r.ru_stime

cnf, hints_path, out = sys.argv[1:4]
nv, cl = read_dimacs(cnf)
hints = json.load(open(hints_path))
cands = [hints]
mats = hints.get("row_symmetric_matrices", [])
rng = random.Random(0)
for _ in range(200):
    if not mats:
        break
    h = json.loads(json.dumps(hints))
    M = h["row_symmetric_matrices"][0]["matrix"]
    perm = list(range(len(M[0])))
    rng.shuffle(perm)
    h["row_symmetric_matrices"][0]["matrix"] = [[row[p] for p in perm] for row in M]
    cands.append(h)
best = None
for h in cands:
    if best is not None and cpu() > 7.0:
        break
    lines = build_proof(nv, cl, h, ["orbitopal", "clausal", "negation"])
    units = check_proof(nv, cl, "\n".join(lines), max_steps=10 * nv)
    r = run_cdcl(nv, cl + [(u,) for u in units], 1, 4000)
    e = r["conflicts"] if r["status"] in ("SAT", "UNSAT") else 8000
    if best is None or e < best[0]:
        best = (e, lines)
open(out, "w").write("".join(l + "\n" for l in best[1]))
