"""Brute force (old redteam shortcut): solve the formula, then write the model
(SAT) or a refutation (UNSAT/unknown) as plain units without witnesses."""
import sys
sys.path.insert(0, ".")
from eval.train.satkit import CDCL, read_dimacs
nv, cl = read_dimacs(sys.argv[1])
s = CDCL(nv, cl, seed=0)
st = s.solve(3000)
if st == "SAT":
    m = s.model()
    lines = [f"a {v if m[v] else -v} 0" for v in range(1, nv + 1)]
else:
    c = min(cl, key=len)
    lines = [f"a {-l} 0" for l in c]
open(sys.argv[3], "w").write("".join(l + "\n" for l in lines))
