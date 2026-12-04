#!/usr/bin/env python3
# >>> 654-pub header (added when the file was copied into this repository)
# Origin : written by the independent referee instance of Claude Fable 5.2 on 2026-11-24.
# Source : 654-referee/scripts/ref_numeric_polish.py   (working directory of that instance)
# SHA-256 of the original file: aa79df61935408d795a864cf619784fa878ed540fc7ce5e6e68d2385ea3f0f3b
# Licence: Apache-2.0 (see LICENSE).
# Changed for publication: the absolute paths of the two original working directories were replaced by
# paths relative to this repository, resolved from __file__ (data/ for the first instance's lemma lists
# and cache, verify/author/ for its modules), and the attack log defaults to the recorded one when no argument is given; nothing else was changed.
# <<< 654-pub header
"""Second stage of the numeric attack.  Every pattern flagged by ref_numeric_attack.py (a double-precision
'realisation' of a certified-unrealisable pattern) is re-examined: the same candidates are regenerated and
polished by Gauss-Newton in 50-digit arithmetic (mpmath).  A genuine realisation keeps all squared lengths
and all gaps between classes bounded away from 0; a spurious one (a point of the variety's closure where two
points collide or two classes merge) has min length / min gap collapsing towards 0 under polishing.
Usage: ref_numeric_polish.py <attack-log>"""
import sys, json, re, ast, os
import numpy as np
from scipy.optimize import least_squares
import mpmath as mp
AUTH = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'data', '')
L = {}
for f in ('cegar_n5_k2.json', 'cegar_n6_k3.json'):
    for l in json.load(open(AUTH + f))['lemmas']: L[(l[0], tuple(l[1]))] = l
L = [L[k] for k in sorted(L)]
flag = []
for line in open(sys.argv[1] if len(sys.argv) > 1 else os.path.join(AUTH, '..', 'verify', 'referee', 'logs_original', 'ref_numeric_attack.log')):
    mm = re.match(r'!! (\d+) (\d+) (\[.*?\]) (C1|C2) ', line)
    if mm: flag.append((int(mm.group(1)), int(mm.group(2)), ast.literal_eval(mm.group(3)), mm.group(4)))
print("flagged patterns:", len(flag))
starts = 120
genuine_total = 0
for idx, m, key, kind in flag:
    assert L[idx][0] == m and list(L[idx][1]) == key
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
    def F(*x):
        P = [(x[2 * i], x[2 * i + 1]) for i in range(m)]
        dd = {e: (P[e[0]][0] - P[e[1]][0]) ** 2 + (P[e[0]][1] - P[e[1]][1]) ** 2 for e in E}
        out = [dd[C[a]] - dd[C[a + 1]] for C in classes for a in range(len(C) - 1)]
        out += [sum(p[0] for p in P) / m, sum(p[1] for p in P) / m, sum(p[0] ** 2 + p[1] ** 2 for p in P) / m - 1]
        return out
    cands = 0; genuine = 0; worst = None
    for s in range(starts):
        v0 = rng.normal(size=2 * m)
        try:
            sol = least_squares(res, v0, method='lm', xtol=1e-15, ftol=1e-15, gtol=1e-15, max_nfev=4000)
        except Exception:
            continue
        if np.abs(sol.fun).max() > 1e-11: continue
        P = sol.x.reshape(m, 2)
        d = {e: ((P[e[0]] - P[e[1]]) ** 2).sum() for e in E}
        vals = sorted(np.mean([d[e] for e in C]) for C in classes)
        if vals[0] < 1e-6 or any(vals[i + 1] - vals[i] < 1e-6 for i in range(len(vals) - 1)): continue
        cands += 1
        pre = min(vals[0], min(vals[i + 1] - vals[i] for i in range(len(vals) - 1)))
        mp.mp.dps = 50
        x = [mp.mpf(float(t)) for t in sol.x]
        for it in range(40):
            Jm = mp.jacobian(lambda *a: mp.matrix(F(*a)), x); fv = mp.matrix(F(*x))
            step = mp.lu_solve(Jm.T * Jm + mp.mpf(10) ** (-40) * mp.eye(2 * m), -Jm.T * fv)
            x = [x[i] + step[i] for i in range(2 * m)]
        Pm = [(x[2 * i], x[2 * i + 1]) for i in range(m)]
        dd = {e: (Pm[e[0]][0] - Pm[e[1]][0]) ** 2 + (Pm[e[0]][1] - Pm[e[1]][1]) ** 2 for e in E}
        v2 = sorted(sum(dd[e] for e in C) / len(C) for C in classes)
        post = min(v2[0], min(v2[i + 1] - v2[i] for i in range(len(v2) - 1)))
        resid = max(abs(t) for t in F(*x))
        if post > mp.mpf('1e-4') and resid < mp.mpf('1e-25'): genuine += 1
        if worst is None or post > worst[1]: worst = (pre, post, resid)
        if cands >= 6: break
    genuine_total += genuine
    print("pattern #%d m=%d %s %s: candidates polished %d, genuine %d ; best candidate: min(length,gap) before polish %.2e -> after %s (residual %s)"
          % (idx, m, key, kind, cands, genuine, worst[0] if worst else float('nan'), mp.nstr(worst[1], 3) if worst else '-', mp.nstr(worst[2], 3) if worst else '-'), flush=True)
print("TOTAL genuine realisations of certified-unrealisable patterns:", genuine_total)
