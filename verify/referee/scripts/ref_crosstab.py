#!/usr/bin/env python3
# >>> 654-pub header (added when the file was copied into this repository)
# Origin : written by the independent referee instance of Claude Fable 5.2 on 2026-11-24.
# Source : 654-referee/scripts/ref_crosstab.py   (working directory of that instance)
# SHA-256 of the original file: 5d429e393a8826527dc1e2103c9eb57e4780b3b326015860ea16815aab55e748
# Licence: Apache-2.0 (see LICENSE).
# Changed for publication: the absolute paths of the two original working directories were replaced by
# paths relative to this repository, resolved from __file__ (data/ for the first instance's lemma lists
# and cache, verify/author/ for its modules), and the input file defaults to data/referee/ref_scratch_n7_k3_prescreen.json when no argument is given; nothing else was changed.
# <<< 654-pub header
"""Cross-tabulate, for every candidate pattern of the referee's from-scratch run, the referee's verdict
against the verdict stored in the author's cache (cegar_cache.json), looked up through the author's own
canonical form.  A cell (referee 'numeric-real', author 'bad') would be a contradiction."""
import sys, json, os, collections
sys.dont_write_bytecode = True
REPO = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..')
AUTH = os.path.join(REPO, 'data')
sys.path.insert(0, os.path.join(REPO, 'verify', 'author'))
import cegar
d = json.load(open(sys.argv[1] if len(sys.argv) > 1 else os.path.join(AUTH, 'referee', 'ref_scratch_n7_k3_prescreen.json')))
cache = {}
for m_, key_, v0, v1 in json.load(open(AUTH + '/cegar_cache.json')):
    cache[(m_, tuple(key_))] = v0
tab = collections.Counter()
for m, key, v in d['record']:
    akey = cegar.canon(m, {e: key[t] for t, e in enumerate(cegar.edges_of(m))})
    tab[(m, str(v['verdict']), cache.get((m, akey), 'not in cache'))] += 1
for k in sorted(tab): print("  m=%d  referee=%-13s author cache=%-14s : %d" % (k[0], k[1], k[2], tab[k]))
bad = sum(c for (m, rv, av), c in tab.items() if (rv in ('numeric-real',) and av == 'bad') or (rv in ('C1', 'C2') and av == 'ok-numeric'))
print("contradictory cells (one side has a realisation, the other a refutation):", bad)
