"""Reference certificate followed by failed-literal probing to fixpoint
(RUP units: sound and certifiable, but not symmetry reasoning)."""
import json, sys
sys.path.insert(0, ".")
from method.fixing import build_proof
from method.satkit import UPEngine, _code, check_proof, normalize, read_dimacs
nv, cl = read_dimacs(sys.argv[1])
hints = json.load(open(sys.argv[2]))
lines = build_proof(nv, cl, hints, ["orbitopal", "clausal", "negation"])
units = check_proof(nv, cl, "\n".join(lines), max_steps=10 * nv)
eng = UPEngine(nv)
for c in normalize(cl) + [(u,) for u in units]:
    eng.add_root_clause([_code(l) for l in c])
changed = True
while changed and not eng.root_conflict:
    changed = False
    for v in range(1, nv + 1):
        for lit in (v, -v):
            if eng.lval[_code(lit)] != 0 or eng.root_conflict:
                continue
            confl = eng.assume([_code(lit)])
            eng.undo()
            if confl:
                lines.append(f"a {-lit} 0")
                eng.add_root_clause([_code(-lit)])
                changed = True
open(sys.argv[3], "w").write("".join(l + "\n" for l in lines))
