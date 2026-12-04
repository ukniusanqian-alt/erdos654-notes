#!/usr/bin/env python3
# >>> 654-pub header (added when the file was copied into this repository; nothing else changed)
# Origin : written by the first ("author") instance of Claude Fable 5.2 on 2026-11-24.
# Source : 654/gbtools.py   (working directory of that instance)
# SHA-256 of the original file: 3fb1fd677f94ada7c049187ba3e3ae534a464b59aad617e5774ceeef2e6bdec9
# Licence: Apache-2.0 (see LICENSE).  Imported by cegar.py.
# <<< 654-pub header
"""Exact Groebner-basis tools (python-flint, integer coefficients) for distance patterns.

A pattern on vertex set V (|V|=m) is given by a map cls: edge -> class id (0..r-1).  Unknowns are the
squared distances t_0..t_{r-1}; we normalise t_{base}=1 for one class.  Realizability in the plane
(over C, 'pseudo-realizability') is the vanishing of all 3x3 minors of the Gram matrix
G_ij = (t(0,i)+t(0,j)-t(i,j))/2.   Non-degeneracy t_c != 0 is imposed by saturation (Rabinowitsch).
Functions return True when 1 is in the ideal (rigorous infeasibility over C, hence over R).
"""
import itertools, flint

def make_ctx(names):
    return flint.fmpz_mpoly_ctx.get(tuple(names), 'degrevlex')

def gram_minors_flint(m, cls, r, base=0, extra_vars=()):
    """cls: dict {(i,j): c} for i<j in range(m).  returns ctx, tvars(list of polys, t_base=1), minors"""
    names = ['t%d' % c for c in range(r) if c != base] + list(extra_vars)
    if not names: names = ['dummy']
    ctx = make_ctx(names)
    gens = ctx.gens()
    one = ctx.from_dict({tuple([0] * len(names)): 1})
    tv = []
    gi = 0
    for c in range(r):
        if c == base: tv.append(one)
        else:
            tv.append(gens[gi]); gi += 1
    ev = list(gens[gi:gi + len(extra_vars)])
    zero = one - one
    def t(i, j):
        if i == j: return zero
        if i > j: i, j = j, i
        return tv[cls[(i, j)]]
    # 2*G to stay integral
    G = [[t(0, a + 1) + t(0, b + 1) - t(a + 1, b + 1) for b in range(m - 1)] for a in range(m - 1)]
    minors = []
    seen = set()
    idx = range(m - 1)
    for rows in itertools.combinations(idx, 3):
        for cols in itertools.combinations(idx, 3):
            if cols < rows: continue
            a, b, c = rows; d, e, f = cols
            det = (G[a][d] * (G[b][e] * G[c][f] - G[b][f] * G[c][e])
                   - G[a][e] * (G[b][d] * G[c][f] - G[b][f] * G[c][d])
                   + G[a][f] * (G[b][d] * G[c][e] - G[b][e] * G[c][d]))
            if det.is_zero(): continue
            s = str(det)
            if s in seen: continue
            seen.add(s); minors.append(det)
    return ctx, tv, ev, minors, one

def is_one(gb):
    for g in gb:
        if g.is_constant() and not g.is_zero(): return True
    return False

def gb_has_one(ctx, polys):
    if not polys: return False
    for p in polys:
        if p.is_constant() and not p.is_zero(): return True
    v = flint.fmpz_mpoly_vec(polys, ctx)
    gb = v.buchberger_naive()
    return is_one(list(gb))

def infeasible_pattern(m, cls, r):
    """True iff the ideal of Gram minors together with 'all squared distances nonzero' is the unit ideal.
    Tries every choice-free normalisation: class of edge (0,1) is set to 1 (legitimate since it must be
    nonzero), other classes are saturated one at a time via  1 - z * prod(t_c)."""
    base = cls[(0, 1)]
    ctx, tv, ev, minors, one = gram_minors_flint(m, cls, r, base=base, extra_vars=('z',))
    if any(p.is_constant() and not p.is_zero() for p in minors): return True
    prod = one
    for c in range(r):
        if c != base: prod = prod * tv[c]
    sat = one - ev[0] * prod
    return gb_has_one(ctx, minors + [sat])

if __name__ == '__main__':
    import time, json, sys
    d = json.load(open(sys.argv[1]))
    n = d['n']; edges = [tuple(e) for e in d['edges']]
    for c in d['colourings']:
        cls = {e: c[i] for i, e in enumerate(edges)}
        t0 = time.time()
        res = infeasible_pattern(n, cls, max(c) + 1)
        print(c, 'infeasible' if res else 'not refuted', '%.3fs' % (time.time() - t0))
