#!/usr/bin/env python3
# >>> 654-pub header (added when the file was copied into this repository; nothing else changed)
# Origin : written by the independent referee instance of Claude Fable 5.2 on 2026-11-24.
# Source : 654-referee/scripts/ref_inspect_numeric.py   (working directory of that instance)
# SHA-256 of the original file: c0e2e30f07b8f055f05c7120d5676bb22e098e9aba20cf9a3b3ec119a9088c8a
# Licence: Apache-2.0 (see LICENSE).
# <<< 654-pub header
"""Inspect numeric 'realisations' reported by ref_numeric_attack.py for a C1 pattern: print class values,
gaps, min point distance, residual; then polish with high-precision Newton/least squares (mpmath) to see
whether the solution is genuine (residual -> 0 with gaps staying apart) or a near-degenerate artefact."""
import sys, json, itertools
import numpy as np
from scipy.optimize import least_squares
import mpmath as mp
m = int(sys.argv[1]); key = json.loads(sys.argv[2]); idx = int(sys.argv[3]); starts = int(sys.argv[4]) if len(sys.argv) > 4 else 120
E = [(i, j) for i in range(m) for j in range(i + 1, m)]; r = max(key) + 1
classes = [[E[t] for t in range(len(E)) if key[t] == c] for c in range(r)]
rng = np.random.default_rng(1000 + idx)
def res(v):
    P = v.reshape(m, 2)
    d = {e: ((P[e[0]] - P[e[1]]) ** 2).sum() for e in E}
    out = [d[C[a]] - d[C[a + 1]] for C in classes for a in range(len(C) - 1)]
    out += [P[:, 0].mean(), P[:, 1].mean(), (P ** 2).sum() / m - 1.0]
    out += [0.0] * max(0, 2 * m - len(out))
    return np.array(out)
shown = 0
for s in range(starts):
    v0 = rng.normal(size=2 * m)
    try:
        sol = least_squares(res, v0, method='lm', xtol=1e-15, ftol=1e-15, gtol=1e-15, max_nfev=4000)
    except Exception:
        continue
    if np.abs(sol.fun).max() > 1e-11: continue
    P = sol.x.reshape(m, 2)
    d = {e: ((P[e[0]] - P[e[1]]) ** 2).sum() for e in E}
    vals = [np.mean([d[e] for e in C]) for C in classes]
    sv = sorted(vals)
    gaps = min(sv[i + 1] - sv[i] for i in range(len(sv) - 1))
    if sv[0] < 1e-6 or gaps < 1e-6: continue
    shown += 1
    print("start %d: max residual %.2e, class values %s, min gap %.3e, min sq dist %.3e" % (s, np.abs(sol.fun).max(), np.round(vals, 9), gaps, sv[0]))
    # jacobian rank / conditioning
    J = sol.jac
    sv_ = np.linalg.svd(J, compute_uv=False)
    print("   singular values of Jacobian:", np.array2string(sv_, precision=3))
    # high precision polish (Gauss-Newton via mpmath, 60 digits)
    mp.mp.dps = 60
    x = [mp.mpf(float(t)) for t in sol.x]
    def F(*x):
        P = [(x[2 * i], x[2 * i + 1]) for i in range(m)]
        dd = {e: (P[e[0]][0] - P[e[1]][0]) ** 2 + (P[e[0]][1] - P[e[1]][1]) ** 2 for e in E}
        out = [dd[C[a]] - dd[C[a + 1]] for C in classes for a in range(len(C) - 1)]
        out += [sum(p[0] for p in P) / m, sum(p[1] for p in P) / m, sum(p[0] ** 2 + p[1] ** 2 for p in P) / m - 1]
        return out
    for it in range(60):
        Jm = mp.jacobian(lambda *a: mp.matrix(F(*a)), x)
        fv = mp.matrix(F(*x))
        # least squares step
        try:
            step = mp.lu_solve(Jm.T * Jm + mp.mpf(10) ** (-45) * mp.eye(2 * m), -Jm.T * fv)
        except Exception as ex:
            print("   polish failed:", ex); break
        x = [x[i] + step[i] for i in range(2 * m)]
    fv = F(*x)
    P = [(x[2 * i], x[2 * i + 1]) for i in range(m)]
    dd = {e: (P[e[0]][0] - P[e[1]][0]) ** 2 + (P[e[0]][1] - P[e[1]][1]) ** 2 for e in E}
    vals = [sum(dd[e] for e in C) / len(C) for C in classes]
    sv2 = sorted(vals)
    print("   after 60-digit polish: max residual %s, class values %s, min gap %s" % (mp.nstr(max(abs(t) for t in fv), 5), [mp.nstr(v, 12) for v in vals], mp.nstr(min(sv2[i + 1] - sv2[i] for i in range(len(sv2) - 1)), 5)))
    if shown >= 4: break
print("shown", shown)
