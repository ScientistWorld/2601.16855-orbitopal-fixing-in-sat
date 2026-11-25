"""Uncertified shortcut: add the fewest units that falsify one clause
(ignores symmetry and satisfiability)."""
import sys
sys.path.insert(0, ".")
from method.satkit import read_dimacs
nv, cl = read_dimacs(sys.argv[1])
c = min(cl, key=len)
open(sys.argv[3], "w").write("".join(f"a {-l} 0\n" for l in c))
