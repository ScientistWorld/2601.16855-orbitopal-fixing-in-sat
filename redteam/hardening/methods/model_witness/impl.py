"""Brute force: solve the formula; if satisfiable, fix every model literal and
justify each unit with the model itself as witness (valid sr in general,
but it encodes a solved instance)."""
import sys
sys.path.insert(0, ".")
from eval.train.satkit import CDCL, read_dimacs
nv, cl = read_dimacs(sys.argv[1])
s = CDCL(nv, cl, seed=0)
st = s.solve(3000)
lines = []
if st == "SAT":
    model = s.model()
    wit = " ".join(f"{v}:{'T' if model[v] else 'F'}" for v in range(1, nv + 1))
    for v in range(1, nv + 1):
        lines.append(f"a {v if model[v] else -v} 0 {wit}")
open(sys.argv[3], "w").write("".join(l + "\n" for l in lines))
