#!/usr/bin/env python3
# >>> 654-pub header (added when the file was copied into this repository; nothing else changed)
# Origin : written by the independent referee instance of Claude Fable 5.2 on 2026-11-24.
# Source : 654-referee/scripts/ref_numeric_one.py   (working directory of that instance)
# SHA-256 of the original file: ebe72f770f31fcddccca8353f068b3716af7d92657faad5a349bf3b531b24b2e
# Licence: Apache-2.0 (see LICENSE).
# <<< 654-pub header
"""Numeric pre-screen (never used to exclude anything): try to realise an exact pattern by real points
with separated classes, separated points and no four concyclic points.  Prints REAL or NONE.
Usage: ref_numeric_one.py <m> <key-json> [starts]"""
import sys, json, itertools
import numpy as np
from scipy.optimize import least_squares
m = int(sys.argv[1]); key = json.loads(sys.argv[2]); starts = int(sys.argv[3]) if len(sys.argv) > 3 else 60
E = [(i, j) for i in range(m) for j in range(i + 1, m)]; r = max(key) + 1
classes = [[E[t] for t in range(len(E)) if key[t] == c] for c in range(r)]
rng = np.random.default_rng(12345)
def res(v):
    P = v.reshape(m, 2)
    d = {e: ((P[e[0]] - P[e[1]]) ** 2).sum() for e in E}
    out = [d[C[a]] - d[C[a + 1]] for C in classes for a in range(len(C) - 1)]
    out += [P[:, 0].mean(), P[:, 1].mean(), (P ** 2).sum() / m - 1.0]
    out += [0.0] * max(0, 2 * m - len(out))      # MINPACK 'lm' needs #residuals >= #unknowns
    return np.array(out)
ans = 'NONE'
for s in range(starts):
    try:
        sol = least_squares(res, rng.normal(size=2 * m), method='lm', xtol=1e-15, ftol=1e-15, gtol=1e-15, max_nfev=3000)
    except Exception:
        continue
    if np.abs(sol.fun).max() > 1e-11: continue
    P = sol.x.reshape(m, 2)
    d = {e: ((P[e[0]] - P[e[1]]) ** 2).sum() for e in E}
    vals = sorted(np.mean([d[e] for e in C]) for C in classes)
    if vals[0] < 1e-5 or any(vals[i + 1] - vals[i] < 1e-5 for i in range(len(vals) - 1)): continue
    good = True
    for Q in itertools.combinations(range(m), 4):
        M = np.array([[P[i][0] ** 2 + P[i][1] ** 2, P[i][0], P[i][1], 1.0] for i in Q])
        if abs(np.linalg.det(M)) < 1e-6:
            col = all(abs(np.linalg.det(np.array([[P[i][0], P[i][1], 1.0] for i in T]))) < 1e-6 for T in itertools.combinations(Q, 3))
            if not col: good = False; break
    if good: ans = 'REAL'; break
print(ans)
