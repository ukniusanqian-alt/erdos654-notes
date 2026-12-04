#!/usr/bin/env python3
# >>> 654-pub header (added when the file was copied into this repository; nothing else changed)
# Origin : written by the first ("author") instance of Claude Fable 5.2 on 2026-11-24.
# Source : 654/verify_gp7.py   (working directory of that instance)
# SHA-256 of the original file: 1aafc4a733c959b1efc47d45aa90b5bddadcfc629b9b7c7a263adf16ec491383
# Licence: Apache-2.0 (see LICENSE).  Exact check of the 7-point general-position set.
# <<< 654-pub header
"""Exact verification (in Q(sqrt 7), no floating point) of a 7-point set in GENERAL POSITION
(no three collinear, no four concyclic) in which every point sees at most 4 distinct distances.
The set is given by its matrix of squared distances; existence in the plane is certified by the Gram
matrix being positive semidefinite of rank 2 (all 3x3 minors vanish, all principal 1x1 and 2x2 minors
are >= 0).  Non-collinearity: Heron/Cayley-Menger determinant of every triple is nonzero.
Non-concyclicity: det of the 4x4 squared-distance matrix of every quadruple is nonzero (Ptolemy)."""
from fractions import Fraction as Fr
import itertools
from verify_configs import Q2, det
d = 7
def q(a, b=0): return Q2(a, b, d)
t = [q(1), q(2), q(Fr(3, 2), Fr(1, 2)), q(3, 1), q(5, 1), q(6, 2), q(8, 3)]
lab = ["x511013", "5x35653", "13x3200", "153x345", "0623x03", "15040x1", "330531x"]
n = 7
def T(i, j):
    return q(0) if i == j else t[int(lab[i][j])]
for i in range(n):
    for j in range(n):
        if i != j: assert lab[i][j] == lab[j][i]
def sign(z):
    # sign of a + b sqrt(7), exactly
    a, b = z.a, z.b
    if b == 0: return (a > 0) - (a < 0)
    if a == 0: return (b > 0) - (b < 0)
    if a > 0 and b > 0: return 1
    if a < 0 and b < 0: return -1
    # opposite signs: compare a^2 with 7 b^2
    s = a * a - 7 * b * b
    if a > 0: return (s > 0) - (s < 0)
    return (s < 0) - (s > 0)
G = [[T(0, a) + T(0, b) - T(a, b) for b in range(1, n)] for a in range(1, n)]
ok = True
for rows in itertools.combinations(range(n - 1), 3):
    for cols in itertools.combinations(range(n - 1), 3):
        if not det([[G[r][c] for c in cols] for r in rows]).iszero(): ok = False
print("all 3x3 minors of the Gram matrix vanish:", ok)
psd = all(sign(G[a][a]) > 0 for a in range(n - 1)) and all(sign(G[a][a] * G[b][b] - G[a][b] * G[a][b]) >= 0 for a in range(n - 1) for b in range(a + 1, n - 1))
print("principal minors of order 1,2 nonnegative (PSD of rank<=2):", psd)
noncol = all(not (q(2) * (T(a, b) * T(b, c) + T(b, c) * T(a, c) + T(a, c) * T(a, b)) - (T(a, b) * T(a, b) + T(b, c) * T(b, c) + T(a, c) * T(a, c))).iszero()
             for a, b, c in itertools.combinations(range(n), 3))
print("no three collinear:", noncol)
noncyc = all(not det([[T(a, b) for b in Q] for a in Q]).iszero() for Q in itertools.combinations(range(n), 4))
print("no four concyclic:", noncyc)
Ds = [len(set(T(i, j).key() for j in range(n) if j != i)) for i in range(n)]
distinct = len(set(x.key() for x in t)) == len(t) and all(sign(x) > 0 for x in t)
print("squared distances positive and pairwise distinct:", distinct)
print("D(x) =", Ds, " max =", max(Ds))
print("VERIFIED" if ok and psd and noncol and noncyc and distinct and max(Ds) == 4 else "FAILED")
