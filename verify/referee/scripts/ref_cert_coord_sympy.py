#!/usr/bin/env python3
# >>> 654-pub header (added when the file was copied into this repository; nothing else changed)
# Origin : written by the independent referee instance of Claude Fable 5.2 on 2026-11-24.
# Source : 654-referee/scripts/ref_cert_coord_sympy.py   (working directory of that instance)
# SHA-256 of the original file: 256096998bc5f105a59f9688c8ada9f2e8ae16e8b93d18fa8748504844678583
# Licence: Apache-2.0 (see LICENSE).
# <<< 654-pub header
"""Same coordinate formulation as ref_cert_coord.py but with sympy's Groebner engine (QQ, grevlex),
to make the referee's re-check independent of python-flint for a random sample of certificates.
Usage: ref_cert_coord_sympy.py one <m> <key-json> <kind> <info>"""
import sys, json, itertools, ast
import sympy as sp

def edges_of(m): return [(i, j) for i in range(m) for j in range(i + 1, m)]

def check(m, key, kind, info):
    E = edges_of(m); cls = {e: key[t] for t, e in enumerate(E)}
    r = max(key) + 1; base = cls[(0, 1)]
    xs = {i: sp.Symbol('x%d' % i) for i in range(2, m)}; ys = {i: sp.Symbol('y%d' % i) for i in range(2, m)}
    ts = {c: (sp.Integer(1) if c == base else sp.Symbol('t%d' % c)) for c in range(r)}
    z, w = sp.symbols('z w')
    P = [(sp.Integer(0), sp.Integer(0)), (sp.Integer(1), sp.Integer(0))] + [(xs[i], ys[i]) for i in range(2, m)]
    d2 = lambda i, j: (P[i][0] - P[j][0]) ** 2 + (P[i][1] - P[j][1]) ** 2
    gens = []
    for e in E:
        p = sp.expand(d2(*e) - ts[cls[e]])
        if p == 0: continue
        if p.is_number: return True, 'constant generator'
        gens.append(p)
    prod = sp.Integer(1)
    for c in range(r):
        if c != base: prod *= ts[c]
    for c in range(r):
        for c2 in range(c + 1, r): prod *= (ts[c] - ts[c2])
    J = gens + [1 - z * prod]
    var = [v for i in range(2, m) for v in (xs[i], ys[i])] + [ts[c] for c in range(r) if c != base] + [z]
    def unit(polys, vs):
        G = sp.groebner(polys, *vs, order='grevlex', domain=sp.QQ)
        return list(G.exprs) == [1]
    if kind == 'C1': return unit(J, var), 'unit ideal (coordinates, sympy)'
    info = ast.literal_eval(info); Q = info['quad']; T = info['triple']
    inc = sp.expand(sp.Matrix([[P[i][0] ** 2 + P[i][1] ** 2, P[i][0], P[i][1], 1] for i in Q]).det())
    ori = sp.expand(sp.Matrix([[P[i][0], P[i][1], 1] for i in T]).det())
    okA = (inc == 0) or unit(J + [1 - w * inc], var + [w])
    if not okA: return False, 'incircle not forced'
    if ori == 0: return False, 'triple identically collinear'
    okB = ori.is_number or unit(J + [ori], var)
    return bool(okB), 'C2 (coordinates, sympy)'

if __name__ == '__main__':
    m = int(sys.argv[2]); key = json.loads(sys.argv[3])
    ok, why = check(m, key, sys.argv[4], sys.argv[5])
    print('CONFIRMED' if ok else 'NOT', why)
