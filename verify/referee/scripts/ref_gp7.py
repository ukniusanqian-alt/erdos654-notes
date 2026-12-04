#!/usr/bin/env python3
# >>> 654-pub header (added when the file was copied into this repository; nothing else changed)
# Origin : written by the independent referee instance of Claude Fable 5.2 on 2026-11-24.
# Source : 654-referee/scripts/ref_gp7.py   (working directory of that instance)
# SHA-256 of the original file: e2b0e312624f53525c5e69454e502f2325c51fbfa07f27fe39f7eba76ad3c548
# Licence: Apache-2.0 (see LICENSE).
# <<< 654-pub header
"""Referee's own exact check of the author's 7-point general-position example (verify_gp7.py).
The author only gives a squared-distance matrix over Q(sqrt7) and argues via PSD Gram matrix.
Here explicit real coordinates are CONSTRUCTED: p_i = (x_i, c_i*sqrt(s)) with x_i, c_i, s in Q(sqrt7),
s > 0, and every claimed squared distance is re-derived from the coordinates; then the generic
verifier (definitions: circumcentre test) is run."""
from fractions import Fraction as Fr
import itertools, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ref_configs import K, analyse
d = 7
q = lambda a, b=0: K(a, b, d)
t = [q(1), q(2), q(Fr(3, 2), Fr(1, 2)), q(3, 1), q(5, 1), q(6, 2), q(8, 3)]
lab = ["x511013", "5x35653", "13x3200", "153x345", "0623x03", "15040x1", "330531x"]   # data copied from verify_gp7.py
n = 7
for i in range(n):
    for j in range(n):
        if i != j: assert lab[i][j] == lab[j][i]
T = lambda i, j: q(0) if i == j else t[int(lab[i][j])]
# base points: 2 -> origin, 5 -> (1,0)   (t(2,5) = 1)
o, e = 2, 5
assert T(o, e) == q(1)
X = {}
for i in range(n):
    X[i] = (T(o, i) + 1 - T(e, i)) / 2
Y2 = {i: T(o, i) - X[i] * X[i] for i in range(n)}
ref = 6
s = Y2[ref]
print("s = y_6^2 =", s, " sign:", s.sign())
assert s.sign() > 0
C = {}
for i in range(n):
    yy = (T(o, i) + T(o, ref) - T(i, ref)) / 2 - X[i] * X[ref]     # y_i * y_ref
    C[i] = yy / s
assert C[ref] == q(1) and C[o].is_zero() and C[e].is_zero() and X[o].is_zero() and X[e] == q(1)
bad = 0
for i, j in itertools.combinations(range(n), 2):
    dx = X[i] - X[j]; dc = C[i] - C[j]
    if not (dx * dx + s * dc * dc == T(i, j)): bad += 1
print("pairs whose coordinate distance differs from the claimed matrix:", bad)
assert bad == 0
pts = [(X[i], C[i]) for i in range(n)]
for i in range(n): print("  p%d = (%s , %s * sqrt(s))" % (i, X[i], C[i]))
ok, D = analyse("n=7 general position (Q(sqrt7))", pts, s, d, expect_D=4, expect_gp=True)
print("VERIFIED" if ok else "FAILED")
sys.exit(0 if ok else 1)
