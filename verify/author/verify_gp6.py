#!/usr/bin/env python3
# >>> 654-pub header (added when the file was copied into this repository; nothing else changed)
# Origin : written by the first ("author") instance of Claude Fable 5.2 on 2026-11-24.
# Source : 654/verify_gp6.py   (working directory of that instance)
# SHA-256 of the original file: a40397c838568568c06a09d6758dc7aedc5dbeedb1acc4aa05897e58b4bd9d67
# Licence: Apache-2.0 (see LICENSE).  Exact check of the 6-point general-position set.
# <<< 654-pub header
"""Exact check (Q(sqrt 3)) of a 6-point set in general position with D = 3: the 'prism'
(unit equilateral triangle and its translate by a unit vector (3/5,4/5))."""
from fractions import Fraction as Fr
import itertools
from verify_configs import Q2, det
r3 = lambda a, b=0: Q2(a, b, 3)
tri = [(r3(0), r3(0)), (r3(1), r3(0)), (r3(Fr(1, 2)), r3(0, Fr(1, 2)))]
v = (r3(Fr(3, 5)), r3(Fr(4, 5)))
P = tri + [(x + v[0], y + v[1]) for x, y in tri]
n = len(P); one = r3(1)
col = [t for t in itertools.combinations(range(n), 3) if det([[P[i][0], P[i][1], one] for i in t]).iszero()]
cyc = [q for q in itertools.combinations(range(n), 4) if det([[P[i][0] * P[i][0] + P[i][1] * P[i][1], P[i][0], P[i][1], one] for i in q]).iszero()]
Ds = [len(set(((P[i][0] - P[j][0]) * (P[i][0] - P[j][0]) + (P[i][1] - P[j][1]) * (P[i][1] - P[j][1])).key() for j in range(n) if j != i)) for i in range(n)]
print("collinear triples:", col, " concyclic-or-collinear quadruples:", cyc, " D(x) =", Ds)
print("VERIFIED" if not col and not cyc and max(Ds) == 3 else "FAILED")
for sub in itertools.combinations(range(n), 5):
    Ds5 = [len(set(((P[i][0] - P[j][0]) * (P[i][0] - P[j][0]) + (P[i][1] - P[j][1]) * (P[i][1] - P[j][1])).key() for j in sub if j != i)) for i in sub]
    print("  5-subset", sub, "D =", Ds5)
    break
