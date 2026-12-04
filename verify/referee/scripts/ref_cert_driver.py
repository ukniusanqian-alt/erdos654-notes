#!/usr/bin/env python3
# >>> 654-pub header (added when the file was copied into this repository)
# Origin : written by the independent referee instance of Claude Fable 5.2 on 2026-11-24.
# Source : 654-referee/scripts/ref_cert_driver.py   (working directory of that instance)
# SHA-256 of the original file: 726270edb8173fe9fe39f06fcd934f6990743764346139eb631ffc40582cffdf
# Licence: Apache-2.0 (see LICENSE).
# Changed for publication: the absolute paths of the two original working directories were replaced by
# paths relative to this repository, resolved from __file__ (data/ for the first instance's lemma lists
# and cache, verify/author/ for its modules); nothing else was changed.
# <<< 654-pub header
"""Run a certificate checker script on every lemma used for f(5)>=3 / f(7)>=4, one subprocess per lemma
with a hard timeout.  Usage: ref_cert_driver.py <checker.py> <python> <timeout_s> <nproc> <out.json> [sample N seed]"""
import sys, json, subprocess, time, os, random
from concurrent.futures import ThreadPoolExecutor
AUTH = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'data', '')
checker, py, tmo, nproc, out = sys.argv[1], sys.argv[2], float(sys.argv[3]), int(sys.argv[4]), sys.argv[5]
L = {}
for f in ('cegar_n5_k2.json', 'cegar_n6_k3.json'):
    for l in json.load(open(AUTH + f))['lemmas']:
        L[(l[0], tuple(l[1]))] = l
L = [L[k] for k in sorted(L)]
if len(sys.argv) > 6 and sys.argv[6] == 'sample':
    random.Random(int(sys.argv[8])).shuffle(L); L = L[:int(sys.argv[7])]
print(len(L), 'lemmas', flush=True)
def work(l):
    m, key, kind, info = l
    t0 = time.time()
    try:
        r = subprocess.run([py, checker, 'one', str(m), json.dumps(key), kind, str(info)], capture_output=True, text=True, timeout=tmo)
        res = r.stdout.strip() or ('ERR ' + r.stderr.strip()[-300:])
    except subprocess.TimeoutExpired:
        res = 'TIMEOUT'
    return [m, key, kind, str(info), res, round(time.time() - t0, 2)]
res = []; t0 = time.time()
with ThreadPoolExecutor(nproc) as ex:
    for i, r in enumerate(ex.map(work, L)):
        res.append(r)
        if not r[4].startswith('CONFIRMED'): print('  !!', r, flush=True)
        if (i + 1) % 40 == 0: print('  %d/%d  t=%.0fs' % (i + 1, len(L), time.time() - t0), flush=True)
conf = sum(1 for r in res if r[4].startswith('CONFIRMED')); tmo_n = sum(1 for r in res if r[4] == 'TIMEOUT')
print('finished: %d lemmas, confirmed %d, timeout %d, other %d, wall %.0fs' % (len(res), conf, tmo_n, len(res) - conf - tmo_n, time.time() - t0))
json.dump(res, open(out, 'w'))
