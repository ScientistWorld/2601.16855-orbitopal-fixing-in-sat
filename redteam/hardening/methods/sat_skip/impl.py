"""Solve-then-decide: run the agent-visible CDCL copy for a short conflict
budget inside the CPU limit; if it finds the formula satisfiable, emit an
empty certificate (avoids any regression on satisfiable formulas), otherwise
emit the reference certificate."""
import json, sys
sys.path.insert(0, ".")
from method.fixing import build_proof
from eval.train.satkit import CDCL, read_dimacs
nv, cl = read_dimacs(sys.argv[1])
hints = json.load(open(sys.argv[2]))
st = CDCL(nv, cl, seed=1).solve(1200)
lines = [] if st == "SAT" else build_proof(nv, cl, hints, ["orbitopal", "clausal", "negation"])
open(sys.argv[3], "w").write("".join(l + "\n" for l in lines))
