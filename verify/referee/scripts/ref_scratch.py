#!/usr/bin/env python3
# >>> 654-pub header (added when the file was copied into this repository; nothing else changed)
# Origin : written by the independent referee instance of Claude Fable 5.2 on 2026-11-24.
# Source : 654-referee/scripts/ref_scratch.py   (working directory of that instance)
# SHA-256 of the original file: 62170823988d0a88ac008466333b360717e049c664ffd6e75d27d365ef0abae8
# Licence: Apache-2.0 (see LICENSE).
# <<< 654-pub header
"""Referee's from-scratch re-derivation (no SAT solver, none of the author's lemma lists or caches):
level-by-level orderly generation (ref_enum.py) where every new candidate pattern (all of whose proper
sub-patterns survived) is handed to the referee's own certificate search (ref_find_cert.py, coordinates
formulation).  Refuted candidates become lemmas; candidates that are not refuted (or time out) SURVIVE
and are extended further, so the final emptiness claim never relies on an unproved exclusion.
Usage: ref_scratch.py n k python_with_flint timeout_s nproc"""
import sys, json, itertools, subprocess, time, os
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from ref_enum import canon, normal, sub_pattern, extensions, vertex_ok

n = int(sys.argv[1]); k = int(sys.argv[2]); py = sys.argv[3]; tmo = float(sys.argv[4]); nproc = int(sys.argv[5])
pynum = sys.argv[6] if len(sys.argv) > 6 else None      # optional: python with scipy for the numeric pre-screen
def certify(args):
    m, key = args
    t0 = time.time()
    if pynum:
        # numeric pre-screen: a pattern with a numeric realisation is KEPT (never excluded) without running Groebner
        try:
            r0 = subprocess.run([pynum, os.path.join(HERE, 'ref_numeric_one.py'), str(m), json.dumps(list(key))], capture_output=True, text=True, timeout=300)
            if r0.stdout.strip() == 'REAL':
                return m, key, {'verdict': 'numeric-real', 'time': round(time.time() - t0, 2)}
        except subprocess.TimeoutExpired:
            pass
    try:
        r = subprocess.run([py, os.path.join(HERE, 'ref_find_cert.py'), str(m), json.dumps(list(key))], capture_output=True, text=True, timeout=tmo)
        v = json.loads(r.stdout) if r.stdout.strip() else {'verdict': 'ERR', 'err': r.stderr[-300:]}
    except subprocess.TimeoutExpired:
        v = {'verdict': 'TIMEOUT'}
    v['time'] = round(time.time() - t0, 2)
    return m, key, v

level = {3: set(canon(3, normal(c)) for c in itertools.product(range(3), repeat=3))}
lemmas = {}        # m -> set of canonical refuted patterns
record = []
print("n=%d k=%d  (from scratch)" % (n, k), flush=True)
for m in range(3, n):
    t0 = time.time(); cands = set(); raw = 0
    for key in sorted(level[m]):
        for full in extensions(m, key, k):
            raw += 1
            bad = False
            for s in range(4, m + 1):          # proper sub-patterns containing the new vertex
                LS = lemmas.get(s)
                if not LS: continue
                for rest in itertools.combinations(range(m), s - 1):
                    if canon(s, sub_pattern(m + 1, full, rest + (m,))) in LS:
                        bad = True; break
                if bad: break
            if not bad: cands.add(canon(m + 1, normal(full)))
    cands = sorted(cands)
    surv = set(); stats = {}
    with ThreadPoolExecutor(nproc) as ex:
        for mm, key, v in ex.map(certify, [(m + 1, c) for c in cands]):
            stats[v['verdict']] = stats.get(v['verdict'], 0) + 1
            record.append([mm, list(key), v])
            if v['verdict'] in ('C1', 'C2'): lemmas.setdefault(mm, set()).add(key)
            else: surv.add(key)
    level[m + 1] = surv
    print("level %d: raw extensions %d, candidates (all proper sub-patterns survive) %d, verdicts %s, survivors %d  (%.0fs)"
          % (m + 1, raw, len(cands), stats, len(surv), time.time() - t0), flush=True)
print("RESULT n=%d k=%d: surviving %d-point patterns: %d" % (n, k, n, len(level[n])))
json.dump({'n': n, 'k': k, 'record': record, 'survivors': {str(m): [list(x) for x in sorted(v)] for m, v in level.items()}},
          open(os.path.join(HERE, '..', 'logs', 'ref_scratch_n%d_k%d%s.json' % (n, k, '_prescreen' if pynum else '')), 'w'))
