#!/usr/bin/env python3
# >>> 654-pub header (added when the file was copied into this repository; nothing else changed)
# Origin : written by the first ("author") instance of Claude Fable 5.2 on 2026-11-24.
# Source : 654/extend.py   (working directory of that instance)
# SHA-256 of the original file: 54a368e71e4e4ecb1900e5fdd588aaa20ed457aecfe210efc47f9d79466ce043
# Licence: Apache-2.0 (see LICENSE).  One-point extension step 6 -> 7 (not re-run by verify_all.py).
# <<< 654-pub header
"""One-point extension step.
Input : the complete list OK_m of exact distance patterns on m points (each vertex <= k colours, <= 3 per
        colour) that were NOT refuted (file cegar_n{m}_k{k}.json, field 'unrefuted_full').
Fact  : in an (m+1)-point configuration with D <= k (no four concyclic) every m-subset is an m-point
        configuration in which every point sees <= k distances, so its exact pattern lies in OK_m.
Output: all exact patterns on m+1 points (vertex constraint k) all of whose m-subsets are in OK_m,
        up to isomorphism, each with a verdict (numeric realisation / exact Groebner refutation).
Usage: extend.py m k [gb_timeout]
"""
import sys, json, itertools, os, time
from cegar import edges_of, canon, numeric_realise, Certifier, HERE

def main():
    m = int(sys.argv[1]); k = int(sys.argv[2]); gbto = float(sys.argv[3]) if len(sys.argv) > 3 else 60
    src = json.load(open(os.path.join(HERE, f"cegar_n{m}_k{k}.json")))
    assert src['status'] == 'UNSAT', "the m-point classification must be complete"
    ok = set(tuple(u['key']) for u in src['unrefuted_full'])
    print(f"OK_{m} has {len(ok)} patterns")
    Em = edges_of(m); n = m + 1; En = edges_of(n)
    cands = set()
    raw = 0
    for key in sorted(ok):
        base = {Em[t]: key[t] for t in range(len(Em))}
        r = max(key) + 1
        vcol = []
        for v in range(m):
            d = {}
            for u in range(m):
                if u == v: continue
                c = base[(min(u, v), max(u, v))]
                d[c] = d.get(c, 0) + 1
            vcol.append(d)
        # options for new edge (v, m)
        def rec(v, assign, newcount, top):
            nonlocal raw
            if v == m:
                raw += 1
                full = dict(base)
                for u in range(m): full[(u, m)] = assign[u]
                # every m-subset containing the new vertex must be in OK
                for drop in range(m):
                    W = [x for x in range(n) if x != drop]
                    sub = {}
                    for i in range(m):
                        for j in range(i + 1, m): sub[(i, j)] = full[(W[i], W[j])]
                    if canon(m, sub) not in ok: return
                cands.add(canon(n, full))
                return
            opts = list(range(r)) + list(range(r, top + 1))   # old classes, used new classes, one fresh
            for c in opts:
                cv = vcol[v].get(c, 0)
                if cv >= 3: continue
                if cv == 0 and len(vcol[v]) >= k: continue
                nc = newcount.get(c, 0)
                if nc >= 3: continue
                if nc == 0 and len(newcount) >= k: continue
                assign.append(c); newcount[c] = nc + 1
                rec(v + 1, assign, newcount, max(top, c + 1) if c >= r else top)
                assign.pop()
                if nc == 0: del newcount[c]
                else: newcount[c] = nc
        rec(0, [], {}, r)
    print(f"raw extensions examined: {raw}; candidate {n}-point patterns (all {m}-subsets OK): {len(cands)}")
    cert = Certifier(gbto)
    out = []
    for key in sorted(cands):
        P = numeric_realise(n, key, tries=60)
        if P is not None:
            out.append({'key': list(key), 'verdict': 'ok-numeric', 'P': P}); print('  numeric realisation:', key); continue
        v, info = cert.run(n, key)
        if v in ('C1', 'C2'):
            out.append({'key': list(key), 'verdict': 'bad', 'cert': [v, str(info)]})
        else:
            out.append({'key': list(key), 'verdict': 'ok-unrefuted' if v is None else 'ok-timeout', 'P': None})
            print('  NOT refuted:', key, v)
    cert.close()
    stats = {}
    for o in out: stats[o['verdict']] = stats.get(o['verdict'], 0) + 1
    print("verdicts:", stats)
    json.dump({'n': n, 'k': k, 'from': m, 'patterns': out}, open(os.path.join(HERE, f"extend_n{n}_k{k}.json"), 'w'))

if __name__ == '__main__':
    main()
