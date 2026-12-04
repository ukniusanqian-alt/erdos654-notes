#!/usr/bin/env python3
# >>> 654-pub header (added when the file was copied into this repository; nothing else changed)
# Origin : written by the independent referee instance of Claude Fable 5.2 on 2026-11-24.
# Source : 654-referee/scripts/ref_lines_experiments.py   (working directory of that instance)
# SHA-256 of the original file: b800042dc533c84773ac68a08072c7f78efb57bf1b19b0287b606f5cf9bdfe92
# Licence: Apache-2.0 (see LICENSE).
# <<< 654-pub header
"""Referee's numerical/exact sanity experiments for Lemma 1, Theorem A and Theorem B (claim 4).
All arithmetic is exact (integers / Fractions).  These experiments cannot prove an asymptotic theorem;
they try to BREAK it (and the exact Lemma 1 inequality) on explicit structured examples."""
import itertools, random, math, sys
from fractions import Fraction as Fr

def D_all(sq):
    """sq(i,j) -> exact squared distance; returns list of D(x)"""
    n = sq.n
    return [len(set(sq(i, j) for j in range(n) if j != i)) for i in range(n)]

class Cross:
    """points (s,0) for s in S and (0,t) with t^2 = w * u^2 for u in U (w positive integer): two perpendicular lines"""
    def __init__(self, S, U, w=1):
        self.S = list(S); self.U = list(U); self.w = w; self.n = len(self.S) + len(self.U)
        self.pts = [('x', s) for s in self.S] + [('y', u) for u in self.U]
    def __call__(self, i, j):
        (a, s), (b, t) = self.pts[i], self.pts[j]
        if a == b == 'x': return (s - t) ** 2
        if a == b == 'y': return self.w * (s - t) ** 2
        if a == 'x': return s * s + self.w * t * t
        return self.w * s * s + t * t

def has_concyclic_cross(S, U, w):
    """exact test for the cross: 4 points concyclic iff 2 on each axis with s1*s2 = w*u1*u2 (power of the origin)"""
    prodS = set(a * b for a, b in itertools.combinations(S, 2))
    prodU = set(w * a * b for a, b in itertools.combinations(U, 2))
    return len(prodS & prodU) > 0

print("=== E1: Feng-type sets  (+-s,0), (0,+-t),  s odd, t = 2*odd  (no four concyclic: s1*s2 odd, t1*t2 = 4 mod 8)")
print("    n=4m, trivial upper bound D <= 3m-1 = 3n/4-1;  Theorem A lower bound 3n/4 - C n^(8/9)")
for m in (10, 25, 50, 100, 200, 400):
    S = [2 * i + 1 for i in range(m)]; S = S + [-s for s in S]
    U = [4 * i + 2 for i in range(m)]; U = U + [-u for u in U]
    assert not has_concyclic_cross(S, U, 1)
    c = Cross(S, U); Ds = D_all(c); n = c.n
    print("    m=%4d n=%5d  D(A)=%5d  3n/4=%6.1f  D(A)-3n/4=%+6.1f  n^(8/9)=%.0f  min D(x)=%d" % (m, n, max(Ds), 0.75 * n, max(Ds) - 0.75 * n, n ** (8 / 9), min(Ds)))

print("=== E2: plain integer cross (+-i,0),(0,+-j), i,j<=m (HAS concyclic quadruples; the two-line bound does not use that hypothesis)")
for m in (25, 100, 400):
    S = list(range(1, m + 1)); S += [-s for s in S]
    c = Cross(S, S); Ds = D_all(c); n = c.n
    print("    m=%4d n=%5d  D(A)=%5d  3n/4=%6.1f  diff=%+6.1f" % (m, n, max(Ds), 0.75 * n, max(Ds) - 0.75 * n))

print("=== E3: adversarial cross: Q chosen to hit every 'negative' same-line distance of the top point p*")
print("    Q = {+-sqrt(|p'|(|p'|+2p*))}: p* then has D = n/2-1, but the other points do not")
for m in (25, 100, 400):
    P = list(range(1, m + 1)) + [-i for i in range(1, m + 1)]; ps = m
    # squared second coordinates u2 = |p'|(|p'|+2p*) ; store points on y axis by their squared coordinate with sign
    U2 = [i * (i + 2 * ps) for i in range(1, m + 1)]
    pts = [('x', p) for p in P] + [('y', (u2, sgn)) for u2 in U2 for sgn in (1, -1)]
    n = len(pts)
    def sq(i, j):
        (a, s), (b, t) = pts[i], pts[j]
        if a == b == 'x': return Fr((s - t) ** 2)
        if a == 'x': return Fr(s * s + t[0])
        if b == 'x': return Fr(t * t + s[0])
        # both on y axis: (sgn1 sqrt(u) - sgn2 sqrt(v))^2 = u + v -+ 2 sqrt(uv): encode exactly as (u+v, sign*4uv)
        return (s[0] + t[0], -s[1] * t[1] * 4 * s[0] * t[0])
    sq.n = n
    Ds = D_all(sq)
    print("    m=%4d n=%5d  D(p*)=%5d (n/2-1=%d)  D(A)=%5d  3n/4=%6.1f  diff=%+6.1f" % (m, n, Ds[m - 1], n // 2 - 1, max(Ds), 0.75 * n, max(Ds) - 0.75 * n))

print("=== E4: two lines at 60 degrees: (p,0) and q*(1/2,sqrt3/2); |.|^2 = p^2 - p q + q^2")
def D60(P, Q):
    pts = [('a', p) for p in P] + [('b', q) for q in Q]
    def sq(i, j):
        (a, s), (b, t) = pts[i], pts[j]
        if a == b: return (s - t) ** 2
        return s * s - s * t + t * t
    sq.n = len(pts)
    return D_all(sq)
rnd = random.Random(1)
for m in (50, 200, 500):
    for name, P, Q in (("AP/AP", list(range(-m, m + 1)), [q for q in range(-m, m + 1) if q != 0]),
                       ("random", rnd.sample(range(-20 * m, 20 * m), 2 * m), [q for q in rnd.sample(range(-20 * m, 20 * m), 2 * m) if q != 0])):
        Ds = D60(P, Q); n = len(P) + len(Q)
        print("    %-7s n=%5d  D(A)=%5d  3n/4=%6.1f  diff=%+6.1f" % (name, n, max(Ds), 0.75 * n, max(Ds) - 0.75 * n))

print("=== E5: two parallel lines (i,0),(i,h), h^2 = 2 (claimed D >= n - C n^(8/9))")
for m in (50, 200, 500):
    pts = [(i, 0) for i in range(m)] + [(i, 1) for i in range(m)]
    def sq(i, j):
        (x1, l1), (x2, l2) = pts[i], pts[j]
        return (x1 - x2) ** 2 + (2 if l1 != l2 else 0)
    sq.n = 2 * m
    Ds = D_all(sq)
    print("    n=%5d  D(A)=%5d  n-D(A)=%d" % (2 * m, max(Ds), 2 * m - max(Ds)))

print("=== E6: exact test of Lemma 1 on random k-line sets with rational coordinates (no four concyclic enforced)")
def concyclic4(a, b, c, d):
    M = [[x * x + y * y, x, y, 1] for x, y in (a, b, c, d)]
    def det(M):
        if len(M) == 1: return M[0][0]
        return sum(((-1) ** j) * M[0][j] * det([r[:j] + r[j + 1:] for r in M[1:]]) for j in range(len(M)))
    if det(M) != 0: return False
    col = lambda p, q, r: (q[0] - p[0]) * (r[1] - p[1]) - (r[0] - p[0]) * (q[1] - p[1]) == 0
    return not all(col(*t) for t in itertools.combinations((a, b, c, d), 3))
def lemma1_trial(rnd, k, per):
    lines = []
    while len(lines) < k:
        bx, by = Fr(rnd.randint(-50, 50)), Fr(rnd.randint(-50, 50))
        dx, dy = rnd.randint(-9, 9), rnd.randint(-9, 9)
        if (dx, dy) == (0, 0): continue
        lines.append(((bx, by), (Fr(dx), Fr(dy))))
    A = {}
    for li, ((bx, by), (dx, dy)) in enumerate(lines):
        for t in rnd.sample(range(-400, 401), per):
            A.setdefault((bx + t * dx, by + t * dy), set()).add(li)
    pts = sorted(A)
    n = len(pts)
    if any(concyclic4(*q) for q in itertools.combinations(pts, 4)): return None
    viol = 0; checks = 0
    def online(p, L):
        (bx, by), (dx, dy) = L
        return (p[0] - bx) * dy - (p[1] - by) * dx == 0
    for L in lines:
        (bx, by), (dx, dy) = L
        P = [p for p in pts if online(p, L)]
        Qs = [p for p in pts if not online(p, L)]
        if len(P) < 2: continue
        coord = lambda p: (p[0] - bx) * dx + (p[1] - by) * dy
        sqd = lambda p, q: (p[0] - q[0]) ** 2 + (p[1] - q[1]) ** 2
        for orient in (1, -1):
            for x in P:
                r = sum(1 for p in P if orient * coord(p) > orient * coord(x))
                M = sum(1 for p in P if p != x for q in Qs if sqd(x, p) == sqd(x, q))
                Dx = len(set(sqd(x, y) for y in pts if y != x))
                checks += 1
                if not (Dx >= len(P) - 1 - r + Fr(n - len(P) - M, 3)): viol += 1
                if k == 2 and not (Dx >= len(P) - 1 - r + Fr(n - len(P) - M, 2)): viol += 1
    return n, checks, viol
rnd = random.Random(7)
for k, per in ((2, 6), (3, 5), (4, 4), (5, 4)):
    tot = 0; viol = 0; sets = 0; rej = 0
    while sets < 200 and sets + rej < 5000:
        r = lemma1_trial(rnd, k, per)
        if r is None: rej += 1; continue
        sets += 1; tot += r[1]; viol += r[2]
    print("    k=%d: %d random sets (rejected %d with concyclic quadruples), %d (line, orientation, x) checks, violations of Lemma 1: %d" % (k, sets, rej, tot, viol))

print("=== E7: Theorem B sanity: k lines through the origin with integer direction vectors, points t*(a,b), t=+-1..+-m")
for k, m in ((3, 60), (4, 60), (6, 40)):
    dirs = [(1, 0), (0, 1), (1, 1), (1, -1), (2, 1), (1, 2)][:k]
    pts = [(t * a, t * b) for (a, b) in dirs for t in list(range(1, m + 1)) + [-t for t in range(1, m + 1)]]
    n = len(pts)
    def sq(i, j): return (pts[i][0] - pts[j][0]) ** 2 + (pts[i][1] - pts[j][1]) ** 2
    sq.n = n
    Ds = D_all(sq)
    print("    k=%d n=%4d  D(A)=%4d  n/3+2n/(3k)=%.1f  (these sets may contain concyclic quadruples; only a plausibility check)" % (k, n, max(Ds), n / 3 + 2 * n / (3 * k)))
