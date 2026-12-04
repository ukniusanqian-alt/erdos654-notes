#!/usr/bin/env python3
# >>> 654-pub header (added when the file was copied into this repository; nothing else changed)
# Origin : written by the independent referee instance of Claude Fable 5.2 on 2026-11-24.
# Source : 654-referee/scripts/ref_enum.py   (working directory of that instance)
# SHA-256 of the original file: ef1e0ca128dbac89b523774bc674f2079549283661bce0c9e9dd6ebb4032eb84
# Licence: Apache-2.0 (see LICENSE).
# <<< 654-pub header
"""Referee's own search, WITHOUT any SAT solver: orderly generation of exact distance patterns by adding
one vertex at a time.

Exact pattern on m points = partition of the edges of K_m ("equal length").  Necessary conditions for a
pattern coming from an m-subset of an n-point set A with D(A) <= k and no four concyclic points:
  (V) at every vertex: no class occurs on 4 incident edges (4 points on a circle centred at a point of A),
      and at most k classes occur;
  (L) no sub-pattern (on any vertex subset, any labelling) is one of the refuted patterns ("lemmas").
Both are hereditary (pass to vertex subsets), so every (m+1)-pattern satisfying them is a one-vertex
extension of an m-pattern satisfying them.  The script generates ALL patterns level by level.
If level n is empty, no n-point set with D <= k exists (given the lemmas).

Usage: ref_enum.py n k lemmafile.json[,more.json] [extra-forbidden-json-file]
"""
import sys, json, itertools, time

def edges_of(m):
    return [(i, j) for i in range(m) for j in range(i + 1, m)]

_tabs = {}
def perm_tables(m):
    if m not in _tabs:
        E = edges_of(m); idx = {e: t for t, e in enumerate(E)}
        tabs = []
        for p in itertools.permutations(range(m)):
            # position t of the relabelled pattern reads old edge (p[i],p[j]) where E[t]=(i,j)
            tabs.append([idx[(p[i], p[j]) if p[i] < p[j] else (p[j], p[i])] for (i, j) in E])
        _tabs[m] = tabs
    return _tabs[m]

_canon_cache = {}
def canon(m, col):
    """canonical representative (lexicographically least first-occurrence relabelling over all vertex
    permutations) of the pattern col (tuple over edges_of(m))."""
    ck = (m, col)
    if ck in _canon_cache: return _canon_cache[ck]
    best = None
    for tab in perm_tables(m):
        ren = {}; out = []
        worse = False
        for pos, t in enumerate(tab):
            c = col[t]
            v = ren.get(c)
            if v is None:
                v = len(ren); ren[c] = v
            out.append(v)
            if best is not None and not worse:
                if v > best[pos]:
                    worse = True; break
                if v < best[pos]:
                    best = None   # will be replaced; keep building
        if worse: continue
        out = tuple(out)
        if best is None or out < best: best = out
    _canon_cache[ck] = best
    return best

def normal(col):
    ren = {}; out = []
    for c in col:
        if c not in ren: ren[c] = len(ren)
        out.append(ren[c])
    return tuple(out)

def sub_pattern(m_full, col, W):
    """restriction of pattern col on K_{m_full} to the vertex list W (in that order)"""
    idx = sub_pattern.idx.setdefault(m_full, {e: t for t, e in enumerate(edges_of(m_full))})
    s = len(W)
    return normal(tuple(col[idx[(W[i], W[j]) if W[i] < W[j] else (W[j], W[i])]] for i in range(s) for j in range(i + 1, s)))
sub_pattern.idx = {}

def vertex_ok(m, col, k):
    E = edges_of(m)
    for v in range(m):
        cnt = {}
        for t, (i, j) in enumerate(E):
            if i == v or j == v: cnt[col[t]] = cnt.get(col[t], 0) + 1
        if len(cnt) > k or max(cnt.values()) > 3: return False
    return True

def extensions(m, key, k):
    """all (m+1)-patterns (as raw tuples over edges_of(m+1)) extending key and satisfying (V)."""
    E = edges_of(m); En = edges_of(m + 1); idxn = {e: t for t, e in enumerate(En)}
    r = max(key) + 1
    vc = [dict() for _ in range(m)]
    for t, (i, j) in enumerate(E):
        vc[i][key[t]] = vc[i].get(key[t], 0) + 1; vc[j][key[t]] = vc[j].get(key[t], 0) + 1
    out = []
    assign = [None] * m
    def rec(v, newcnt, top):
        if v == m:
            full = [None] * len(En)
            for t, e in enumerate(E): full[idxn[e]] = key[t]
            for u in range(m): full[idxn[(u, m)]] = assign[u]
            out.append(tuple(full)); return
        for c in range(top + 1):          # old classes 0..r-1, new classes r..top-1 already used, 'top' = fresh
            if c < r:
                cv = vc[v].get(c, 0)
                if cv >= 3: continue
                if cv == 0 and len(vc[v]) >= k: continue
            else:
                if len(vc[v]) >= k: continue      # a class new to the old pattern is new at v
            nc = newcnt.get(c, 0)
            if nc >= 3: continue
            if nc == 0 and len(newcnt) >= k: continue
            assign[v] = c; newcnt[c] = nc + 1
            rec(v + 1, newcnt, top + 1 if c == top else top)
            if nc == 0: del newcnt[c]
            else: newcnt[c] = nc
    rec(0, {}, r)
    return out

def run(n, k, lemma_by_m, log=print):
    level = {3: set(canon(3, normal(c)) for c in itertools.product(range(3), repeat=3))}
    log("level 3: %d patterns" % len(level[3]))
    counts = {3: len(level[3])}
    for m in range(3, n):
        t0 = time.time(); nxt = set(); raw = 0; killed = 0
        for key in sorted(level[m]):
            for full in extensions(m, key, k):
                raw += 1
                assert vertex_ok(m + 1, full, k)
                bad = False
                for s in range(4, m + 2):
                    if s not in lemma_by_m: continue
                    LS = lemma_by_m[s]
                    for rest in itertools.combinations(range(m), s - 1):
                        W = rest + (m,)
                        if canon(s, sub_pattern(m + 1, full, W)) in LS:
                            bad = True; break
                    if bad: break
                if bad: killed += 1; continue
                nxt.add(canon(m + 1, normal(full)))
        level[m + 1] = nxt; counts[m + 1] = len(nxt)
        log("level %d: raw extensions %d, killed by lemmas %d, surviving patterns up to isomorphism %d  (%.1fs)"
            % (m + 1, raw, killed, len(nxt), time.time() - t0))
    return level, counts

if __name__ == '__main__':
    n = int(sys.argv[1]); k = int(sys.argv[2])
    lemma_by_m = {}
    nl = 0
    for f in sys.argv[3].split(','):
        for l in json.load(open(f))['lemmas']:
            m = l[0]
            if m > n: continue
            lemma_by_m.setdefault(m, set()).add(canon(m, normal(tuple(l[1])))); nl += 1
    print("n=%d k=%d ; lemma patterns read: %d ; distinct canonical: %s" % (n, k, nl, {m: len(s) for m, s in sorted(lemma_by_m.items())}), flush=True)
    level, counts = run(n, k, lemma_by_m, log=lambda s: print(s, flush=True))
    print("RESULT n=%d k=%d : surviving %d-point patterns = %d" % (n, k, n, counts[n]))
    json.dump({'n': n, 'k': k, 'counts': counts, 'final': [list(x) for x in sorted(level[n])],
               'levels': {str(m): [list(x) for x in sorted(v)] for m, v in level.items() if len(v) <= 2000}},
              open('logs/ref_enum_n%d_k%d.json' % (n, k), 'w'))
