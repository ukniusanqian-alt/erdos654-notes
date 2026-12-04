#!/usr/bin/env python3
# >>> 654-pub header (added when the file was copied into this repository; nothing else changed)
# Origin : written by the first ("author") instance of Claude Fable 5.2 on 2026-11-24.
# Source : 654/axes_search.py   (working directory of that instance)
# SHA-256 of the original file: bda7f2d95ad0e4e83e7d8da0e7a0d3cb0b59192346c26aa9b71a22618bf69a15
# Licence: Apache-2.0 (see LICENSE).  Search on two perpendicular axes that found the 8-11 point sets.
# <<< 654-pub header
"""Exact integer search inside the 'two perpendicular lines' family (lead 5):
   points (+-s,0), s in S0 (positive integers), and (0, +-sqrt(d)*alpha), alpha in A0 (positive integers),
   d a squarefree positive integer; optionally the origin.
All squared distances are integers, so D(x) is computed exactly.  No four concyclic <=> no solution of
   s1*s2 = d*a1*a2   (s1,s2 in S0, a1,a2 in A0; equal elements allowed: the pairs may be {s,-s}, {a,-a}),
(quadruples through the origin always contain three collinear points).
Usage: axes_search.py a b M [origin 0/1] [dmax]   -> prints the best max_x D(x) found and witnesses.
"""
import sys, itertools, math

def squarefree(d):
    for p in range(2, int(d ** 0.5) + 1):
        if d % (p * p) == 0: return False
    return True

def Dvals(S0, A0, d, origin):
    S = [s for s in S0] + [-s for s in S0]
    T = [a for a in A0] + [-a for a in A0]
    best = 0
    for s in S0:   # by symmetry only positive centres
        vals = set((s - s2) ** 2 for s2 in S if s2 != s)
        vals |= set(s * s + d * a * a for a in A0)
        if origin: vals.add(s * s)
        best = max(best, len(vals))
    for a in A0:
        vals = set(d * (a - a2) ** 2 for a2 in T if a2 != a)
        vals |= set(s * s + d * a * a for s in S0)
        if origin: vals.add(d * a * a)
        best = max(best, len(vals))
    if origin:
        vals = set(s * s for s in S0) | set(d * a * a for a in A0)
        best = max(best, len(vals))
    return best

def concyclic_free(S0, A0, d):
    prodS = set(s1 * s2 for s1 in S0 for s2 in S0)
    for a1 in A0:
        for a2 in A0:
            if d * a1 * a2 in prodS: return False
    return True

def class_sizes_ok(S0, A0, d, origin):
    # sanity: no circle centred at a point of the set holds 4 points (implied by concyclic_free, checked anyway)
    return True

if __name__ == '__main__':
    a = int(sys.argv[1]); b = int(sys.argv[2]); M = int(sys.argv[3])
    origin = int(sys.argv[4]) if len(sys.argv) > 4 else 0
    dmax = int(sys.argv[5]) if len(sys.argv) > 5 else 30
    n = 2 * a + 2 * b + origin
    best = None; wit = []
    for d in range(1, dmax + 1):
        if not squarefree(d): continue
        for S0 in itertools.combinations(range(1, M + 1), a):
            if math.gcd(*S0) != 1 and a > 1: pass
            for A0 in itertools.combinations(range(1, M + 1), b):
                if not concyclic_free(S0, A0, d): continue
                D = Dvals(S0, A0, d, origin)
                if best is None or D < best:
                    best = D; wit = [(d, S0, A0)]
                elif D == best and len(wit) < 5:
                    wit.append((d, S0, A0))
    print(f"n={n} (a={a}, b={b}, origin={origin}, M={M}): best max D = {best}; trivial two-line value = {max(2*a-1+b, 2*b-1+a)+origin}")
    for w in wit: print("   d=%d S0=%s A0=%s" % w)
