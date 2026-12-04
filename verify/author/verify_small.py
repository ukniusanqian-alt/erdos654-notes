#!/usr/bin/env python3
# >>> 654-pub header (added when the file was copied into this repository; nothing else changed)
# Origin : written by the first ("author") instance of Claude Fable 5.2 on 2026-11-24.
# Source : 654/verify_small.py   (working directory of that instance)
# SHA-256 of the original file: 0369783bbc282a74815384831e78526e57b0852328305fba91d0511adefa28a9
# Licence: Apache-2.0 (see LICENSE).  Rebuilds the SAT instances and re-checks the certificates with sympy.
# <<< 654-pub header
"""Independent re-verification of  f(5) >= 3  and  f(7) >= 4.

(1) Re-checks every exact certificate ('lemma') recorded by cegar.py with a second computer-algebra
    implementation (sympy's Groebner bases over QQ instead of python-flint).
(2) Rebuilds the SAT instances from scratch and solves them with two SAT solvers:
      I5 : n=5,k=2 : base + lemmas(n5_k2)                         expected UNSAT   => f(5) >= 3
      I6 : n=6,k=3 : base + lemmas(n6_k3) + forbid(8 patterns)    expected UNSAT   => OK_6 is complete
      I7 : n=7,k=3 : base + lemmas(n6_k3)                         expected UNSAT   => f(7) >= 4
    (In I7 every model would have all its 6-subsets free of refuted sub-patterns, i.e. in OK_6; the
     instance is nevertheless UNSAT, i.e. the eight 6-point patterns do not glue to 7 points.)
Usage: verify_small.py [skip-sympy]
"""
import sys, json, itertools, os, time
import sympy as sp
from pysat.solvers import Solver
HERE = os.path.dirname(os.path.abspath(__file__))

def edges_of(m): return [(i, j) for i in range(m) for j in range(i + 1, m)]

def sympy_certificate(m, key, kind, info):
    E = edges_of(m); cls = {e: key[t] for t, e in enumerate(E)}
    r = max(key) + 1
    base = cls[(0, 1)]
    names = [sp.Symbol('t%d' % c) for c in range(r)]
    tv = [sp.Integer(1) if c == base else names[c] for c in range(r)]
    unk = [names[c] for c in range(r) if c != base]
    z, w = sp.symbols('z w')
    def t(i, j):
        if i == j: return sp.Integer(0)
        if i > j: i, j = j, i
        return tv[cls[(i, j)]]
    G = sp.Matrix(m - 1, m - 1, lambda a, b: t(0, a + 1) + t(0, b + 1) - t(a + 1, b + 1))
    minors = set()
    for rows in itertools.combinations(range(m - 1), 3):
        for cols in itertools.combinations(range(m - 1), 3):
            if cols < rows: continue
            d = sp.expand(G.extract(list(rows), list(cols)).det())
            if d != 0: minors.add(d)
    minors = list(minors)
    if any(mn.is_number for mn in minors): return True
    prod = sp.Integer(1)
    for c in range(r):
        if c != base: prod *= tv[c]
    for c in range(r):
        for c2 in range(c + 1, r): prod *= (tv[c] - tv[c2])
    I = minors + [1 - z * prod]
    def unit(polys, gens):
        gb = sp.groebner(polys, *gens, order='grevlex', domain=sp.QQ)
        return list(gb.exprs) == [1]
    if kind == 'C1':
        return unit(I, unk + [z])
    # C2
    info = eval(info)
    q = info['quad']; tr = info['triple']
    D4 = sp.Matrix(4, 4, lambda a, b: t(q[a], q[b])).det()
    D4 = sp.expand(D4)
    x, y, zz = t(tr[0], tr[1]), t(tr[1], tr[2]), t(tr[0], tr[2])
    c3 = sp.expand(2 * (x * y + y * zz + zz * x) - (x * x + y * y + zz * zz))
    okA = (D4 == 0) or unit(I + [1 - w * D4], unk + [z, w])
    okB = (c3 != 0) and unit(I + [c3], unk + [z])
    return okA and okB

def build(n, k, lemma_keys, forbid_full=()):
    E = edges_of(n); ne = len(E); eidx = {e: t for t, e in enumerate(E)}
    var = {}
    for a in range(ne):
        for b in range(a + 1, ne): var[(a, b)] = len(var) + 1
    q = lambda a, b: var[(a, b)] if a < b else var[(b, a)]
    cnf = []
    for a, b, c in itertools.combinations(range(ne), 3):
        cnf += [[-q(a, b), -q(b, c), q(a, c)], [-q(a, b), -q(a, c), q(b, c)], [-q(a, c), -q(b, c), q(a, b)]]
    for v in range(n):
        inc = [eidx[(min(v, u), max(v, u))] for u in range(n) if u != v]
        for four in itertools.combinations(inc, 4):
            cnf.append([-q(four[0], four[1]), -q(four[1], four[2]), -q(four[2], four[3])])
        if k + 1 <= n - 1:
            for sub in itertools.combinations(inc, k + 1):
                cnf.append([q(a, b) for a, b in itertools.combinations(sub, 2)])
    seen = set()
    def forbid(m, key):
        Em = edges_of(m); r = max(key) + 1
        classes = [[Em[t] for t in range(len(Em)) if key[t] == c] for c in range(r)]
        for phi in itertools.permutations(range(n), m):
            img = lambda e: eidx[(min(phi[e[0]], phi[e[1]]), max(phi[e[0]], phi[e[1]]))]
            lits = []
            for C in classes:
                ims = [img(e) for e in C]
                lits += [-q(ims[i], ims[i + 1]) for i in range(len(ims) - 1)]
            reps = [img(C[0]) for C in classes]
            lits += [q(reps[i], reps[j]) for i in range(r) for j in range(i + 1, r)]
            fz = frozenset(lits)
            if fz not in seen:
                seen.add(fz); cnf.append(lits)
    for (m, key) in lemma_keys:
        if m <= n: forbid(m, tuple(key))
    for key in forbid_full: forbid(n, tuple(key))
    return cnf

def solve_all(name, cnf):
    res = []
    solvers = os.environ.get('SOLVERS', 'cadical153').split(',')
    for sname in solvers:
        t0 = time.time()
        with Solver(name=sname, bootstrap_with=cnf) as S:
            sat = S.solve()
        res.append((sname, 'SAT' if sat else 'UNSAT', round(time.time() - t0, 1)))
    print(f"{name}: clauses={len(cnf)}  {res}", flush=True)
    return all(r[1] == 'UNSAT' for r in res)

if __name__ == '__main__':
    d5 = json.load(open(os.path.join(HERE, 'cegar_n5_k2.json')))
    d6 = json.load(open(os.path.join(HERE, 'cegar_n6_k3.json')))
    assert d5['status'] == 'UNSAT' and d6['status'] == 'UNSAT'
    L5 = [(l[0], l[1]) for l in d5['lemmas']]; L6 = [(l[0], l[1]) for l in d6['lemmas']]
    U6 = [u['key'] for u in d6['unrefuted_full']]
    print(f"lemmas: n5_k2 {len(L5)}, n6_k3 {len(L6)}; unrefuted 6-point patterns {len(U6)}", flush=True)
    ok = True
    ok &= solve_all('I5 (n=5,k=2)', build(5, 2, L5))
    ok &= solve_all('I6 (n=6,k=3, eight patterns forbidden)', build(6, 3, L6, U6))
    ok &= solve_all('I7 (n=7,k=3)', build(7, 3, L6))
    print('SAT part:', 'ALL UNSAT' if ok else 'PROBLEM')
    if len(sys.argv) > 1 and sys.argv[1] == 'skip': sys.exit(0)
    bad = 0; t0 = time.time()
    allL = {(l[0], tuple(l[1])): l for l in d5['lemmas'] + d6['lemmas']}
    for i, ((m, key), l) in enumerate(sorted(allL.items())):
        try:
            res = sympy_certificate(m, key, l[2], l[3])
        except Exception as ex:
            res = False; print('   exception', ex)
        if not res:
            bad += 1; print('   NOT CONFIRMED by sympy:', m, key, l[2], l[3], flush=True)
        if (i + 1) % 50 == 0: print(f"   sympy re-check {i+1}/{len(allL)} t={time.time()-t0:.0f}s not confirmed={bad}", flush=True)
    print(f"sympy re-check finished: {len(allL)} lemmas, not confirmed: {bad}")
