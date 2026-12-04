#!/usr/bin/env python3
# >>> 654-pub header (added when the file was copied into this repository; nothing else changed)
# Origin : written by the independent referee instance of Claude Fable 5.2 on 2026-11-24.
# Source : 654-referee/scripts/ref_find_cert.py   (working directory of that instance)
# SHA-256 of the original file: 712c8b2d11602c702c595fafda23a6262dc00a8221b9665a9b6077f2212f23d1
# Licence: Apache-2.0 (see LICENSE).
# <<< 654-pub header
"""Referee's own certificate SEARCH (coordinates formulation, see ref_cert_coord.py for the ideal J).
Given a pattern, look for
   C1: 1 in J
   C2: a quadruple Q with incircle(Q) vanishing on V(J) and a triple T of Q with orient(T) nowhere zero on V(J)
Prints a JSON verdict.  Usage: ref_find_cert.py <m> <key-json>"""
import sys, json, itertools

def edges_of(m):
    return [(i, j) for i in range(m) for j in range(i + 1, m)]

def find(m, key):
    import flint
    E = edges_of(m)
    cls = {e: key[t] for t, e in enumerate(E)}
    r = max(key) + 1
    base = cls[(0, 1)]
    names = []
    for i in range(2, m): names += ['x%d' % i, 'y%d' % i]
    names += ['t%d' % c for c in range(r) if c != base] + ['z', 'w']
    ctx = flint.fmpz_mpoly_ctx.get(tuple(names), 'degrevlex')
    g = dict(zip(names, ctx.gens()))
    one = ctx.from_dict({tuple([0] * len(names)): 1}); zero = one - one
    P = [(zero, zero), (one, zero)] + [(g['x%d' % i], g['y%d' % i]) for i in range(2, m)]
    tv = {c: (one if c == base else g['t%d' % c]) for c in range(r)}
    def d2(i, j):
        dx = P[i][0] - P[j][0]; dy = P[i][1] - P[j][1]
        return dx * dx + dy * dy
    gens = []
    for e in E:
        p = d2(*e) - tv[cls[e]]
        if p.is_zero(): continue
        if p.is_constant(): return {'verdict': 'C1', 'why': 'constant generator'}
        gens.append(p)
    prod = one
    for c in range(r):
        if c != base: prod = prod * tv[c]
    for c in range(r):
        for c2 in range(c + 1, r): prod = prod * (tv[c] - tv[c2])
    J = gens + [one - g['z'] * prod]
    def gb(polys):
        return list(flint.fmpz_mpoly_vec(polys, ctx).buchberger_naive())
    def has_one(G):
        return any(p.is_constant() and not p.is_zero() for p in G)
    GJ = gb(J)
    if has_one(GJ): return {'verdict': 'C1', 'why': 'unit ideal'}
    if m < 4: return {'verdict': None}
    def det3(M):
        return (M[0][0] * (M[1][1] * M[2][2] - M[1][2] * M[2][1]) - M[0][1] * (M[1][0] * M[2][2] - M[1][2] * M[2][0])
                + M[0][2] * (M[1][0] * M[2][1] - M[1][1] * M[2][0]))
    def det4(M):
        tot = zero
        for j in range(4):
            sub = [[M[i][jj] for jj in range(4) if jj != j] for i in range(1, 4)]
            term = M[0][j] * det3(sub)
            tot = tot + term if j % 2 == 0 else tot - term
        return tot
    for Q in itertools.combinations(range(m), 4):
        inc = det4([[P[i][0] * P[i][0] + P[i][1] * P[i][1], P[i][0], P[i][1], one] for i in Q])
        if inc.is_zero() or has_one(gb(GJ + [one - g['w'] * inc])):
            for T in itertools.combinations(Q, 3):
                ori = det3([[P[i][0], P[i][1], one] for i in T])
                if ori.is_zero(): continue
                if (ori.is_constant()) or has_one(gb(GJ + [ori])):
                    return {'verdict': 'C2', 'quad': Q, 'triple': T}
    return {'verdict': None}

if __name__ == '__main__':
    print(json.dumps(find(int(sys.argv[1]), json.loads(sys.argv[2]))))
