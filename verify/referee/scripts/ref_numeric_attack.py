#!/usr/bin/env python3
# >>> 654-pub header (added when the file was copied into this repository)
# Origin : written by the independent referee instance of Claude Fable 5.2 on 2026-11-24.
# Source : 654-referee/scripts/ref_numeric_attack.py   (working directory of that instance)
# SHA-256 of the original file: a3549d139e34ac095a7168a5ee7836cd30357ea80c052ee6f8d7b9d201a602d3
# Licence: Apache-2.0 (see LICENSE).
# Changed for publication: the absolute paths of the two original working directories were replaced by
# paths relative to this repository, resolved from __file__ (data/ for the first instance's lemma lists
# and cache, verify/author/ for its modules); nothing else was changed.
# <<< 654-pub header
"""Adversarial numeric attack on the author's 'bad' patterns (engine-independent sanity check).
For every lemma pattern try hard (many random starts, Levenberg-Marquardt via scipy) to find a real
realisation with: all classes equal inside (residual ~ 1e-13), all class values pairwise separated,
all points separated.  Expected:
   C1 lemmas: no realisation at all;
   C2 lemmas: every realisation found has the named quadruple concyclic (incircle determinant ~ 0)
              and the named triple far from collinear.
Anything else would contradict the exact certificate.  Usage: ref_numeric_attack.py [starts] [nproc]"""
import json, sys, itertools, ast, os
import numpy as np
from scipy.optimize import least_squares
from multiprocessing import Pool
AUTH = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'data', '')

def edges_of(m): return [(i, j) for i in range(m) for j in range(i + 1, m)]

def attack(args):
    idx, (m, key, kind, info), starts = args
    E = edges_of(m); r = max(key) + 1
    classes = [[E[t] for t in range(len(E)) if key[t] == c] for c in range(r)]
    rng = np.random.default_rng(1000 + idx)
    def res(v):
        P = v.reshape(m, 2)
        d = {e: ((P[e[0]] - P[e[1]]) ** 2).sum() for e in E}
        out = []
        for C in classes:
            for a in range(len(C) - 1): out.append(d[C[a]] - d[C[a + 1]])
        out += [P[:, 0].mean(), P[:, 1].mean(), (P ** 2).sum() / m - 1.0]
        out += [0.0] * max(0, 2 * m - len(out))      # MINPACK 'lm' needs #residuals >= #unknowns
        return np.array(out)
    found = []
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
        if vals[0] < 1e-6: continue
        if any(vals[i + 1] - vals[i] < 1e-6 for i in range(len(vals) - 1)): continue
        found.append(P)
    verdict = 'none-found'
    if found:
        if kind == 'C1':
            verdict = 'CONTRADICTION: realisation of a C1 pattern'
        else:
            inf = ast.literal_eval(info); Q = inf['quad']; T = inf['triple']
            worst_inc = 0.0; min_ori = 1e9
            for P in found:
                M = np.array([[P[i][0] ** 2 + P[i][1] ** 2, P[i][0], P[i][1], 1.0] for i in Q])
                worst_inc = max(worst_inc, abs(np.linalg.det(M)))
                O = np.array([[P[i][0], P[i][1], 1.0] for i in T])
                min_ori = min(min_ori, abs(np.linalg.det(O)))
            verdict = 'C2-consistent' if (worst_inc < 1e-7 and min_ori > 1e-4) else 'CONTRADICTION: C2 quad not concyclic (inc=%.2e, ori=%.2e)' % (worst_inc, min_ori)
    return idx, m, kind, len(found), verdict

if __name__ == '__main__':
    starts = int(sys.argv[1]) if len(sys.argv) > 1 else 150
    nproc = int(sys.argv[2]) if len(sys.argv) > 2 else 6
    L = {}
    for f in ('cegar_n5_k2.json', 'cegar_n6_k3.json'):
        for l in json.load(open(AUTH + f))['lemmas']: L[(l[0], tuple(l[1]))] = l
    L = [L[k] for k in sorted(L)]
    stats = {}
    with Pool(nproc) as pool:
        for idx, m, kind, nf, verdict in pool.imap_unordered(attack, [(i, l, starts) for i, l in enumerate(L)]):
            key = (kind, verdict if not verdict.startswith('CONTRADICTION') else 'CONTRADICTION')
            stats[key] = stats.get(key, 0) + 1
            if verdict.startswith('CONTRADICTION'): print('!!', idx, m, L[idx][1], kind, verdict, flush=True)
    print('lemmas attacked: %d, starts each: %d' % (len(L), starts))
    for k in sorted(stats): print('  ', k, stats[k])
