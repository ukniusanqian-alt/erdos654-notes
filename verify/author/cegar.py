#!/usr/bin/env python3
# >>> 654-pub header (added when the file was copied into this repository; nothing else changed)
# Origin : written by the first ("author") instance of Claude Fable 5.2 on 2026-11-24.
# Source : 654/cegar.py   (working directory of that instance)
# SHA-256 of the original file: 00b6c574457748696ac9e74b05f337634024cdac6a68850b1c0c2fe84859e514
# Licence: Apache-2.0 (see LICENSE).  Search that produced the lemma lists in data/ (not re-run by verify_all.py).
# <<< 654-pub header
"""CEGAR search / refutation for:  "there is an n-point planar set, no four points concyclic, in which
every point sees at most k distinct distances".

Combinatorial side (SAT): an *exact distance pattern* = equivalence relation on the edges of K_n
(equal length), such that at every vertex at most k classes occur and no class occurs 4 times.
Geometric side: an exact pattern induced on a subset W of points must be realizable by |W| distinct
points with exactly these equalities and no four concyclic (non-collinear) points.  Sub-patterns are
tested (cache by canonical form):
   numeric realisation found            -> 'ok'   (no claim)
   otherwise exact Groebner certificates -> 'bad' (rigorous) if
        (C1) 1 in <3x3 Gram minors> saturated by t_c != 0, t_c != t_c',   or
        (C2) some quadruple q has det[t_ij]_{i,j in q} = 0 on all such solutions while some triple of q
             is never collinear (so q is concyclic & not collinear in every realisation)
   anything else -> 'ok' (unrefuted; logged).
Every 'bad' pattern is excluded on all vertex subsets/labelings.  UNSAT at the end = rigorous
non-existence, relying only on the certificates listed in the lemma log (re-checkable independently).
Usage: cegar.py n k [maxiter] [timeout_per_gb_sec]
"""
import sys, json, itertools, math, time, os, random
import numpy as np
import multiprocessing as mp
from pysat.solvers import Solver

HERE = os.path.dirname(os.path.abspath(__file__))

# ---------------------------------------------------------------- pattern utilities
def edges_of(m):
    return [(i, j) for i in range(m) for j in range(i + 1, m)]

_perm_cache = {}
def canon(m, cls):
    """cls: dict edge->class id on K_m. canonical key under vertex permutations + class renaming."""
    E = edges_of(m)
    if m not in _perm_cache:
        idx = {e: t for t, e in enumerate(E)}
        tabs = []
        for p in itertools.permutations(range(m)):
            tabs.append([idx[(min(p[i], p[j]), max(p[i], p[j]))] for (i, j) in E])
        _perm_cache[m] = tabs
    base = [cls[e] for e in E]
    best = None
    for tab in _perm_cache[m]:
        # new edge t gets colour of old edge s where tab[s]=t  -> build newcol
        newcol = [0] * len(E)
        for s, t in enumerate(tab): newcol[t] = base[s]
        ren = {}; key = []
        for c in newcol:
            if c not in ren: ren[c] = len(ren)
            key.append(ren[c])
        key = tuple(key)
        if best is None or key < best: best = key
    return best

# ---------------------------------------------------------------- numeric realiser
def numeric_realise(m, key, tries=40, seed=0):
    E = edges_of(m)
    r = max(key) + 1
    classes = [[E[t] for t in range(len(E)) if key[t] == c] for c in range(r)]
    eqs = []
    for C in classes:
        for a in range(len(C) - 1): eqs.append((C[a], C[a + 1]))
    rng = np.random.default_rng(seed)
    ne = len(eqs)
    A1 = np.array([e[0][0] for e in eqs], dtype=int) if ne else np.zeros(0, dtype=int)
    B1 = np.array([e[0][1] for e in eqs], dtype=int) if ne else np.zeros(0, dtype=int)
    A2 = np.array([e[1][0] for e in eqs], dtype=int) if ne else np.zeros(0, dtype=int)
    B2 = np.array([e[1][1] for e in eqs], dtype=int) if ne else np.zeros(0, dtype=int)
    rows = np.arange(ne)
    def resjac(P):
        u = P[A1] - P[B1]; v = P[A2] - P[B2]
        rr = (u ** 2).sum(1) - (v ** 2).sum(1)
        J = np.zeros((ne + 3, 2 * m))
        for c in range(2):
            np.add.at(J, (rows, 2 * A1 + c), 2 * u[:, c]); np.add.at(J, (rows, 2 * B1 + c), -2 * u[:, c])
            np.add.at(J, (rows, 2 * A2 + c), -2 * v[:, c]); np.add.at(J, (rows, 2 * B2 + c), 2 * v[:, c])
        cen = P.mean(0)
        rr = np.concatenate([rr, cen, [np.mean((P ** 2).sum(1)) - 1.0]])
        J[ne, 0::2] = 1.0 / m; J[ne + 1, 1::2] = 1.0 / m
        J[ne + 2, 0::2] = 2 * P[:, 0] / m; J[ne + 2, 1::2] = 2 * P[:, 1] / m
        return rr, J
    for tr in range(tries):
        P = rng.normal(size=(m, 2)); P -= P.mean(0); P /= math.sqrt(np.mean((P ** 2).sum(1)))
        lam = 1e-2
        rr, J = resjac(P); cost = rr @ rr
        for it in range(200):
            try:
                step = np.linalg.solve(J.T @ J + lam * np.eye(2 * m), -J.T @ rr)
            except np.linalg.LinAlgError:
                lam *= 10; continue
            Pn = P + step.reshape(m, 2)
            rn, Jn = resjac(Pn); cn = rn @ rn
            if cn < cost:
                P, rr, J, cost = Pn, rn, Jn, cn; lam = max(lam / 5, 1e-13)
                if cost < 1e-28: break
            else:
                lam *= 4
                if lam > 1e10: break
        if cost > 1e-22: continue
        D2 = ((P[:, None, :] - P[None, :, :]) ** 2).sum(-1)
        vals = [np.mean([D2[e] for e in C]) for C in classes]
        if min(vals) < 1e-5: continue
        sv = sorted(vals)
        if any(sv[i + 1] - sv[i] < 1e-5 * max(1.0, sv[i + 1]) for i in range(len(sv) - 1)): continue
        # no four concyclic (non-collinear)
        okc = True
        for q in itertools.combinations(range(m), 4):
            M = np.array([[P[i][0] ** 2 + P[i][1] ** 2, P[i][0], P[i][1], 1.0] for i in q])
            if abs(np.linalg.det(M)) < 1e-6:
                col = all(abs(np.linalg.det(np.array([[P[i][0], P[i][1], 1.0] for i in t3]))) < 1e-6
                          for t3 in itertools.combinations(q, 3))
                if not col: okc = False; break
        if not okc: continue
        return P.tolist()
    return None

# ---------------------------------------------------------------- exact certificates (flint)
def certify_bad(args):
    """returns (verdict, info): verdict in {'C1','C2',None}"""
    m, key = args
    import flint
    from gbtools import make_ctx, is_one
    E = edges_of(m)
    cls = {e: key[t] for t, e in enumerate(E)}
    r = max(key) + 1
    base = cls[(0, 1)]
    names = ['t%d' % c for c in range(r) if c != base] + ['z', 'w']
    ctx = make_ctx(names)
    gens = ctx.gens()
    one = ctx.from_dict({tuple([0] * len(names)): 1})
    zero = one - one
    tv = []; gi = 0
    for c in range(r):
        if c == base: tv.append(one)
        else: tv.append(gens[gi]); gi += 1
    z = gens[gi]; w = gens[gi + 1]
    def t(i, j):
        if i == j: return zero
        if i > j: i, j = j, i
        return tv[cls[(i, j)]]
    G = [[t(0, a + 1) + t(0, b + 1) - t(a + 1, b + 1) for b in range(m - 1)] for a in range(m - 1)]
    minors = []; seen = set()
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
    if any(p.is_constant() for p in minors): return ('C1', 'constant minor')
    prod = one
    for c in range(r):
        if c != base: prod = prod * tv[c]
    for c in range(r):
        for c2 in range(c + 1, r):
            prod = prod * (tv[c] - tv[c2])
    I = minors + [one - z * prod]
    def has_one(polys):
        gb = flint.fmpz_mpoly_vec(polys, ctx).buchberger_naive()
        return is_one(list(gb))
    if has_one(I): return ('C1', 'unit ideal')
    if m < 4: return (None, None)
    def det4(q):
        M = [[t(a, b) for b in q] for a in q]
        # 4x4 determinant by cofactor expansion
        def det3(A):
            return (A[0][0] * (A[1][1] * A[2][2] - A[1][2] * A[2][1]) - A[0][1] * (A[1][0] * A[2][2] - A[1][2] * A[2][0])
                    + A[0][2] * (A[1][0] * A[2][1] - A[1][1] * A[2][0]))
        tot = zero
        for j in range(4):
            sub = [[M[i][jj] for jj in range(4) if jj != j] for i in range(1, 4)]
            term = M[0][j] * det3(sub)
            tot = tot + term if j % 2 == 0 else tot - term
        return tot
    def cm3(tr):
        a, b, c = tr
        x, y, zz = t(a, b), t(b, c), t(a, c)
        return 2 * (x * y + y * zz + zz * x) - (x * x + y * y + zz * zz)
    for q in itertools.combinations(range(m), 4):
        d4 = det4(q)
        if d4.is_zero() or has_one(I + [one - w * d4]):
            for tr in itertools.combinations(q, 3):
                c3 = cm3(tr)
                if c3.is_zero(): continue
                if has_one(I + [c3]):
                    return ('C2', {'quad': q, 'triple': tr})
    return (None, None)

class Certifier:
    def __init__(self, timeout):
        self.timeout = timeout
        self.pool = mp.Pool(1)
    def run(self, m, key):
        res = self.pool.apply_async(certify_bad, ((m, key),))
        try:
            return res.get(self.timeout)
        except mp.TimeoutError:
            self.pool.terminate(); self.pool = mp.Pool(1)
            return ('TIMEOUT', None)
    def close(self):
        self.pool.terminate()

# ---------------------------------------------------------------- main loop
def main():
    n = int(sys.argv[1]); k = int(sys.argv[2])
    maxiter = int(sys.argv[3]) if len(sys.argv) > 3 else 100000
    gbto = float(sys.argv[4]) if len(sys.argv) > 4 else 30.0
    tag = f"n{n}_k{k}"
    E = edges_of(n); ne = len(E); eidx = {e: t for t, e in enumerate(E)}
    var = {}
    for a in range(ne):
        for b in range(a + 1, ne): var[(a, b)] = len(var) + 1
    def q(a, b):
        return var[(a, b)] if a < b else var[(b, a)]
    S = Solver(name='cadical153')
    ncl = 0
    for a, b, c in itertools.combinations(range(ne), 3):
        S.add_clause([-q(a, b), -q(b, c), q(a, c)]); S.add_clause([-q(a, b), -q(a, c), q(b, c)]); S.add_clause([-q(a, c), -q(b, c), q(a, b)])
        ncl += 3
    inc = [[eidx[(min(v, u), max(v, u))] for u in range(n) if u != v] for v in range(n)]
    for v in range(n):
        for four in itertools.combinations(inc[v], 4):
            S.add_clause([-q(four[0], four[1]), -q(four[1], four[2]), -q(four[2], four[3])]); ncl += 1
        if k + 1 <= n - 1:
            for sub in itertools.combinations(inc[v], k + 1):
                S.add_clause([q(a, b) for a, b in itertools.combinations(sub, 2)]); ncl += 1
    print(f"[{tag}] base clauses {ncl}", flush=True)
    cert = Certifier(gbto)
    cache = {}       # (m,key) -> verdict
    lemmas = []      # (m,key,verdict,info)
    cachefile = os.path.join(HERE, 'cegar_cache.json')
    if os.path.exists(cachefile):
        for m_, key_, v0, v1 in json.load(open(cachefile)):
            if v0 == 'ok-timeout': continue
            cache[(m_, tuple(key_))] = (v0, v1)
            if v0 == 'bad': lemmas.append((m_, list(key_), v1[0], str(v1[1])))
        print(f"[{tag}] loaded cache {len(cache)}", flush=True)
    def save_cache():
        json.dump([[m_, list(key_), v[0], v[1]] for (m_, key_), v in cache.items()], open(cachefile + '.tmp', 'w'))
        os.replace(cachefile + '.tmp', cachefile)
    unrefuted_full = []
    addedcl = set()
    def forbid(m, key):
        """forbid exact pattern key (on vertices 0..m-1) on all injections into [n]"""
        Em = edges_of(m)
        r = max(key) + 1
        classes = [[Em[t] for t in range(len(Em)) if key[t] == c] for c in range(r)]
        cnt = 0
        for phi in itertools.permutations(range(n), m):
            def img(e):
                a, b = phi[e[0]], phi[e[1]]
                return eidx[(min(a, b), max(a, b))]
            lits = []
            for C in classes:
                ims = [img(e) for e in C]
                for i in range(len(ims) - 1): lits.append(-q(ims[i], ims[i + 1]))
            reps = [img(C[0]) for C in classes]
            for i in range(r):
                for j in range(i + 1, r): lits.append(q(reps[i], reps[j]))
            fz = frozenset(lits)
            if fz in addedcl: continue
            addedcl.add(fz); S.add_clause(lits); cnt += 1
        return cnt
    def verdict(m, key):
        ck = (m, key)
        if ck in cache: return cache[ck]
        P = numeric_realise(m, key, tries=25 if m <= 5 else 40)
        if P is not None:
            cache[ck] = ('ok-numeric', P); return cache[ck]
        r = max(key) + 1
        if r - 1 > 7:
            cache[ck] = ('ok-skipped', None); return cache[ck]
        tg = time.time()
        v, info = cert.run(m, key)
        print(f"   cert m={m} r={r} -> {v} {time.time()-tg:.1f}s", flush=True)
        if v in ('C1', 'C2'):
            cache[ck] = ('bad', (v, info)); lemmas.append((m, list(key), v, str(info)))
        else:
            cache[ck] = ('ok-unrefuted' if v is None else 'ok-timeout', None)
        return cache[ck]
    pre = 0
    for (m_, key_), v_ in list(cache.items()):
        if v_[0] == 'bad' and m_ <= n: pre += forbid(m_, key_)
    print(f"[{tag}] preloaded lemma clauses: {pre}", flush=True)
    t0 = time.time(); it = 0
    status = None
    while it < maxiter:
        it += 1
        if not S.solve():
            status = 'UNSAT'; break
        model = S.get_model()
        true = set(l for l in model if l > 0)
        # classes
        parent = list(range(ne))
        def find(x):
            while parent[x] != x:
                parent[x] = parent[parent[x]]; x = parent[x]
            return x
        for (a, b), vv in var.items():
            if vv in true: parent[find(a)] = find(b)
        cl = [find(a) for a in range(ne)]
        full = {E[t]: cl[t] for t in range(ne)}
        found_bad = False
        for m in range(4, n + 1):
            for W in itertools.combinations(range(n), m):
                sub = {}
                for i in range(m):
                    for j in range(i + 1, m): sub[(i, j)] = full[(W[i], W[j])]
                key = canon(m, sub)
                v = verdict(m, key)
                if v[0] == 'bad':
                    c = forbid(m, key); found_bad = True
                    break
            if found_bad: break
        if not found_bad:
            key = canon(n, full)
            v = cache[(n, key)]
            unrefuted_full.append({'key': list(key), 'verdict': v[0], 'P': v[1]})
            forbid(n, key)
            print(f"[{tag}] it={it} UNREFUTED full pattern {v[0]} key={key}", flush=True)
        if it % 50 == 0:
            save_cache()
            nb = sum(1 for x in cache.values() if x[0] == 'bad')
            print(f"[{tag}] it={it} t={time.time()-t0:.0f}s cache={len(cache)} bad={nb} clauses+={len(addedcl)} unrefuted_full={len(unrefuted_full)}", flush=True)
            json.dump({'n': n, 'k': k, 'lemmas': lemmas, 'unrefuted_full': unrefuted_full, 'status': 'running', 'iters': it},
                      open(os.path.join(HERE, f"cegar_{tag}.json"), 'w'))
    cert.close()
    save_cache()
    stats = {}
    for (m, key), v in cache.items():
        stats[(m, v[0])] = stats.get((m, v[0]), 0) + 1
    print(f"[{tag}] finished status={status} iters={it} time={time.time()-t0:.0f}s")
    print(f"[{tag}] cache stats: {sorted(stats.items())}")
    print(f"[{tag}] unrefuted full patterns: {len(unrefuted_full)}")
    json.dump({'n': n, 'k': k, 'lemmas': lemmas, 'unrefuted_full': unrefuted_full, 'status': status, 'iters': it,
               'cache_stats': {f"{m}:{v}": c for (m, v), c in stats.items()},
               'suspicious': [[m, list(key), v[0]] for (m, key), v in cache.items() if v[0] in ('ok-unrefuted', 'ok-timeout', 'ok-skipped')]},
              open(os.path.join(HERE, f"cegar_{tag}.json"), 'w'))

if __name__ == '__main__':
    main()
