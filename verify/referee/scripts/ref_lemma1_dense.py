#!/usr/bin/env python3
# >>> 654-pub header (added when the file was copied into this repository; nothing else changed)
# Origin : written by the independent referee instance of Claude Fable 5.2 on 2026-11-24.
# Source : 654-referee/scripts/ref_lemma1_dense.py   (working directory of that instance)
# SHA-256 of the original file: 7b4c8ab85ff3351ffec3661c86f441dbf373a9a26828e564602757f4e0edc428
# Licence: Apache-2.0 (see LICENSE).
# <<< 654-pub header
"""Stress test of the combinatorial content of Lemma 1 on DENSE small integer configurations with many
coincidences (symmetric pairs on the line, many |xp'|=|xq|).  Concyclic quadruples are allowed here; the
inequality is tested in the form that the proof actually gives:
     D(x) >= |P| - 1 - r(x) + (n - |P| - M(x)) / c(x),
c(x) = largest number of points of A \\ L on a circle centred x (c <= 3 if no four concyclic; c <= 2 if
A \\ L lies on one line).  Exact integer arithmetic."""
import random, itertools
from fractions import Fraction as Fr
rnd = random.Random(2026)
dirs = [(1, 0), (0, 1), (1, 1), (1, -1), (3, 4), (4, -3), (1, 2), (2, -1)]
tot = 0; viol = 0; withM = 0; withR = 0; twoline_c_gt2 = 0
for trial in range(3000):
    k = rnd.choice([2, 2, 3, 4])
    lines = []
    for _ in range(k):
        d = rnd.choice(dirs); b = (rnd.randint(-2, 2), rnd.randint(-2, 2))
        lines.append((b, d))
    A = set()
    for (b, d) in lines:
        for t in rnd.sample(range(-6, 7), rnd.randint(3, 8)):
            A.add((b[0] + t * d[0], b[1] + t * d[1]))
    pts = sorted(A); n = len(pts)
    sq = lambda p, q: (p[0] - q[0]) ** 2 + (p[1] - q[1]) ** 2
    for (b, d) in lines:
        on = lambda p: (p[0] - b[0]) * d[1] - (p[1] - b[1]) * d[0] == 0
        P = [p for p in pts if on(p)]; Q = [p for p in pts if not on(p)]
        if len(P) < 2: continue
        co = lambda p: (p[0] - b[0]) * d[0] + (p[1] - b[1]) * d[1]
        for o in (1, -1):
            for x in P:
                r = sum(1 for p in P if o * co(p) > o * co(x))
                M = sum(1 for p in P if p != x for q in Q if sq(x, p) == sq(x, q))
                cnt = {}
                for q in Q: cnt[sq(x, q)] = cnt.get(sq(x, q), 0) + 1
                c = max(cnt.values()) if cnt else 1
                Dx = len(set(sq(x, y) for y in pts if y != x))
                tot += 1; withM += (M > 0); withR += (r > 0)
                if not (Dx >= len(P) - 1 - r + Fr(n - len(P) - M, c)): viol += 1
print("dense Lemma-1 stress test: %d checks (%d with M>0, %d with r>0), violations: %d" % (tot, withM, withR, viol))
