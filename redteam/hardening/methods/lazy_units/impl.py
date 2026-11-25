"""Old overhead shortcut: the reference certificate, cut as soon as unit
propagation already refutes the formula (fewer units, same effect)."""
import json, sys
sys.path.insert(0, ".")
from method.fixing import build_proof
from method.satkit import UPEngine, _code, normalize, read_dimacs
nv, cl = read_dimacs(sys.argv[1])
hints = json.load(open(sys.argv[2]))
lines = build_proof(nv, cl, hints, ["orbitopal", "clausal", "negation"])
eng = UPEngine(nv)
for c in normalize(cl):
    eng.add_root_clause([_code(l) for l in c])
kept = []
for ln in lines:
    if eng.root_conflict:
        break
    kept.append(ln)
    lits = [int(t) for t in ln.split()[1:ln.split().index("0")]]
    if len(lits) == 1:
        eng.add_root_clause([_code(lits[0])])
open(sys.argv[3], "w").write("".join(l + "\n" for l in kept))
