#!/usr/bin/env python3
# >>> 654-pub header (added when the file was copied into this repository; nothing else changed)
# Origin : written by the first ("author") instance of Claude Fable 5.2 on 2026-11-24.
# Source : 654/recheck_lemmas.py   (working directory of that instance)
# SHA-256 of the original file: ddc7a353b52f18cd56a9459eaf79f687fb68dbe640f77428de3b55ef9e1b6363
# Licence: Apache-2.0 (see LICENSE).  Parallel sympy re-check of all certificates.
# <<< 654-pub header
"""Re-check all certificates used for f(5)>=3 and f(7)>=4 with sympy's Groebner bases (independent of
python-flint), in parallel.  Usage: recheck_lemmas.py [nproc]"""
import json, sys, time, os
from multiprocessing import Pool
from verify_small import sympy_certificate, HERE
def work(l):
    m, key, kind, info = l
    t0 = time.time()
    try: res = sympy_certificate(m, tuple(key), kind, info)
    except Exception as ex: res = 'EXC ' + repr(ex)
    return (m, key, kind, info, res, time.time() - t0)
if __name__ == '__main__':
    nproc = int(sys.argv[1]) if len(sys.argv) > 1 else 6
    L = {}
    for f in ('cegar_n5_k2.json', 'cegar_n6_k3.json'):
        for l in json.load(open(os.path.join(HERE, f)))['lemmas']: L[(l[0], tuple(l[1]))] = l
    L = list(L.values())
    print(len(L), 'lemmas', flush=True)
    bad = []; done = 0; t0 = time.time()
    with Pool(nproc) as pool:
        for r in pool.imap_unordered(work, L):
            done += 1
            if r[4] is not True: bad.append(r); print('NOT CONFIRMED', r, flush=True)
            if done % 40 == 0: print(f"  {done}/{len(L)} t={time.time()-t0:.0f}s not confirmed={len(bad)}", flush=True)
    print(f"finished: {len(L)} lemmas, confirmed {len(L)-len(bad)}, not confirmed {len(bad)}, time {time.time()-t0:.0f}s")
    json.dump([[r[0], r[1], r[2], r[3], str(r[4])] for r in bad], open(os.path.join(HERE, 'recheck_not_confirmed.json'), 'w'))
