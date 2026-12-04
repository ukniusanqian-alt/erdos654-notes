# >>> 654-pub header (added when the file was copied into this repository; nothing else changed)
# Origin : written by the first ("author") instance of Claude Fable 5.2 on 2026-11-24.
# Source : 654/verify_quick.py   (working directory of that instance)
# SHA-256 of the original file: ea697fcbbf7612993ca084cfc82f4e81716c0f074ab304f565de2bc3198f800c
# Licence: Apache-2.0 (see LICENSE).  Solves one SAT instance with a chosen solver.
# <<< 654-pub header
import json, time, sys
from verify_small import build
from pysat.solvers import Solver
d6=json.load(open('cegar_n6_k3.json'))
L6=[(l[0],l[1]) for l in d6['lemmas']]; U6=[u['key'] for u in d6['unrefuted_full']]
which=sys.argv[1]; sname=sys.argv[2]
t0=time.time()
cnf = build(6,3,L6,U6) if which=='I6' else build(7,3,L6)
print(which,'clauses',len(cnf),'build %.1fs'%(time.time()-t0),flush=True)
t0=time.time()
with Solver(name=sname, bootstrap_with=cnf) as S:
    print(which,sname,'SAT' if S.solve() else 'UNSAT','%.1fs'%(time.time()-t0),flush=True)
