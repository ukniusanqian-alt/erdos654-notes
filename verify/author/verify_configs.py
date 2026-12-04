#!/usr/bin/env python3
# >>> 654-pub header (added when the file was copied into this repository; nothing else changed)
# Origin : written by the first ("author") instance of Claude Fable 5.2 on 2026-11-24.
# Source : 654/verify_configs.py   (working directory of that instance)
# SHA-256 of the original file: b71084176dfbcce7487fa4764bd9a9021a4835dad7008a4d1870cc63e3219471
# Licence: Apache-2.0 (see LICENSE).  Exact check of the explicit point sets.
# <<< 654-pub header
"""Exact verification (no floating point) of explicit configurations.
Coordinates live in Q(sqrt(d)) and are stored as pairs (a, b) meaning a + b*sqrt(d) with Fractions.
For each configuration we check:  points distinct;  no four concyclic (a quadruple with vanishing
determinant |x^2+y^2, x, y, 1| is allowed only if all its triples are collinear);  the number D(x) of
distinct (squared) distances from every point.  Usage: verify_configs.py
"""
from fractions import Fraction as Fr
import itertools

class Q2:
    """element a + b*sqrt(d) of Q(sqrt d), d a fixed squarefree positive integer"""
    __slots__ = ('a', 'b', 'd')
    def __init__(s, a, b=0, d=1):
        s.a = Fr(a); s.b = Fr(b) if d != 1 else Fr(0); s.d = d
        if d == 1: s.a = Fr(a) + Fr(b)
    def _c(s, o):
        if not isinstance(o, Q2): o = Q2(o, 0, s.d)
        if o.d != s.d:
            if o.b == 0: o = Q2(o.a, 0, s.d)
            elif s.b == 0: s = Q2(s.a, 0, o.d)
            else: raise ValueError('mixed fields')
        return s, o
    def __add__(s, o): s, o = s._c(o); return Q2(s.a + o.a, s.b + o.b, s.d)
    def __sub__(s, o): s, o = s._c(o); return Q2(s.a - o.a, s.b - o.b, s.d)
    def __mul__(s, o): s, o = s._c(o); return Q2(s.a * o.a + s.b * o.b * s.d, s.a * o.b + s.b * o.a, s.d)
    def __neg__(s): return Q2(-s.a, -s.b, s.d)
    def iszero(s): return s.a == 0 and s.b == 0
    def key(s): return (s.a, s.b)
    def __repr__(s): return f"{s.a}" if s.b == 0 else f"({s.a}+{s.b}*sqrt{s.d})"

def det(M):
    n = len(M)
    if n == 1: return M[0][0]
    tot = None
    for j in range(n):
        sub = [row[:j] + row[j + 1:] for row in M[1:]]
        term = M[0][j] * det(sub)
        if j % 2: term = -term
        tot = term if tot is None else tot + term
    return tot

def check(name, P, d=1, expectD=None):
    P = [(x if isinstance(x, Q2) else Q2(x, 0, d), y if isinstance(y, Q2) else Q2(y, 0, d)) for x, y in P]
    n = len(P)
    one = Q2(1, 0, d)
    # distinct
    for i, j in itertools.combinations(range(n), 2):
        assert not ((P[i][0] - P[j][0]).iszero() and (P[i][1] - P[j][1]).iszero()), 'repeated point'
    def collinear(t):
        return det([[P[i][0], P[i][1], one] for i in t]).iszero()
    bad = []
    for q in itertools.combinations(range(n), 4):
        D4 = det([[P[i][0] * P[i][0] + P[i][1] * P[i][1], P[i][0], P[i][1], one] for i in q])
        if D4.iszero() and not all(collinear(t) for t in itertools.combinations(q, 3)):
            bad.append(q)
    Ds = []
    for i in range(n):
        vals = set()
        for j in range(n):
            if j == i: continue
            dx = P[i][0] - P[j][0]; dy = P[i][1] - P[j][1]
            vals.add((dx * dx + dy * dy).key())
        Ds.append(len(vals))
    ok = (not bad) and (expectD is None or max(Ds) == expectD)
    print(f"{name}: n={n}  D(x) for each x = {Ds}  max = {max(Ds)}  concyclic quadruples: {len(bad)}  ->  {'OK' if ok else 'FAIL'}")
    return ok

if __name__ == '__main__':
    r3 = lambda a, b=0: Q2(a, b, 3)
    allok = True
    # f(4) <= 2 : equilateral triangle (side 2) with its centre
    allok &= check("n=4 triangle+centre", [(r3(-1), r3(0)), (r3(1), r3(0)), (r3(0), r3(0, 1)), (r3(0), r3(0, Fr(1, 3)))], 3, 2)
    # f(6) <= 3 : (0,+-1),(0,+-3),(+-sqrt27,0)
    six = [(r3(0), r3(1)), (r3(0), r3(-1)), (r3(0), r3(3)), (r3(0), r3(-3)), (r3(0, 3), r3(0)), (r3(0, -3), r3(0))]
    allok &= check("n=6 two axes", six, 3, 3)
    allok &= check("n=5 (sub-configuration)", six[:5], 3, 3)
    # f(7) <= 4 : the same with the origin
    allok &= check("n=7 two axes + origin", six + [(r3(0), r3(0))], 3, 4)
    # Feng-type sets found by axes_search.py: (+-s,0), (0,+-sqrt(d) a)
    def axes(S0, A0, d, origin=False):
        pts = []
        for s in S0: pts += [(Q2(s, 0, d), Q2(0, 0, d)), (Q2(-s, 0, d), Q2(0, 0, d))]
        for a in A0: pts += [(Q2(0, 0, d), Q2(0, a, d) if d != 1 else Q2(a, 0, 1)), (Q2(0, 0, d), Q2(0, -a, d) if d != 1 else Q2(-a, 0, 1))]
        if origin: pts.append((Q2(0, 0, d), Q2(0, 0, d)))
        return pts
    allok &= check("n=8  S0=(1,2) A0=(3,4) d=1", axes((1, 2), (3, 4), 1), 1, 5)
    allok &= check("n=9  S0=(1,2) A0=(3,4) d=1 + origin", axes((1, 2), (3, 4), 1, True), 1, 6)
    allok &= check("n=10 S0=(1,2,3) A0=(4,5) d=1", axes((1, 2, 3), (4, 5), 1), 1, 6)
    allok &= check("n=11 S0=(1,2,3) A0=(4,5) d=1 + origin", axes((1, 2, 3), (4, 5), 1, True), 1, 7)
    print('ALL OK' if allok else 'SOME FAILED')
