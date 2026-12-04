#!/usr/bin/env python3
# >>> 654-pub header (added when the file was copied into this repository)
# Origin : written by the independent referee instance of Claude Fable 5.2 on 2026-11-24.
# Source : 654-referee/scripts/ref_compare_scratch.py   (working directory of that instance)
# SHA-256 of the original file: 1b41b1f52fd1b1dd618ffe5e1ae0a7e2f37487b2ad553bb6531ebce9c4d1a88e
# Licence: Apache-2.0 (see LICENSE).
# Changed for publication: the absolute paths of the two original working directories were replaced by
# paths relative to this repository, resolved from __file__ (data/ for the first instance's lemma lists
# and cache, verify/author/ for its modules), and the input file defaults to data/referee/ref_scratch_n7_k3_prescreen.json when no argument is given; nothing else was changed.
# <<< 654-pub header
"""Compare the referee's from-scratch refutations with the author's lemma list, and for patterns that only
the referee refuted, (a) look up the author's cache verdict, (b) run the AUTHOR's certifier
(cegar.certify_bad, Gram formulation, imported read-only) on them as a cross-check of the referee's code.
Usage (python with flint+numpy+pysat): ref_compare_scratch.py logs/ref_scratch_n7_k3_prescreen.json"""
import sys, json, os, subprocess
HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.join(HERE, '..', '..', '..')
AUTH = os.path.join(REPO, 'data')
AUTH_CODE = os.path.join(REPO, 'verify', 'author')
sys.dont_write_bytecode = True
sys.path.insert(0, HERE); sys.path.insert(1, AUTH_CODE)
from ref_enum import canon as mycanon, normal
if len(sys.argv) > 2 and sys.argv[1] == 'authcert':
    import cegar
    m = int(sys.argv[2]); key = tuple(json.loads(sys.argv[3]))
    print(json.dumps(cegar.certify_bad((m, key)), default=str)); sys.exit(0)
import cegar
d = json.load(open(sys.argv[1] if len(sys.argv) > 1 else os.path.join(AUTH, 'referee', 'ref_scratch_n7_k3_prescreen.json')))
auth_lem = {}
for l in json.load(open(AUTH + '/cegar_n6_k3.json'))['lemmas']:
    auth_lem[(l[0], mycanon(l[0], normal(tuple(l[1]))))] = l
cache = {}
for m_, key_, v0, v1 in json.load(open(AUTH + '/cegar_cache.json')):
    cache[(m_, tuple(key_))] = v0
mine = {}
for m, key, v in d['record']:
    mine[(m, tuple(key))] = v
for lvl in (4, 5, 6):
    my_ref = set(k for k, v in mine.items() if k[0] == lvl and v['verdict'] in ('C1', 'C2'))
    au_ref = set(k for k in auth_lem if k[0] == lvl)
    my_all = set(k for k in mine if k[0] == lvl)
    print("level %d: referee candidates %d, referee refuted %d, author lemmas %d ; common %d ; only referee %d ; only author %d (of which among referee candidates: %d)"
          % (lvl, len(my_all), len(my_ref), len(au_ref), len(my_ref & au_ref), len(my_ref - au_ref), len(au_ref - my_ref), len((au_ref - my_ref) & my_all)))
    for k in sorted(my_ref - au_ref):
        akey = cegar.canon(k[0], {e: k[1][t] for t, e in enumerate(cegar.edges_of(k[0]))})
        try:
            r = subprocess.run([sys.executable, os.path.abspath(__file__), 'authcert', str(k[0]), json.dumps(list(k[1]))], capture_output=True, text=True, timeout=600,
                               env=dict(os.environ, PYTHONDONTWRITEBYTECODE='1'))
            av = r.stdout.strip() or ('ERR ' + r.stderr[-200:])
        except subprocess.TimeoutExpired:
            av = 'TIMEOUT(600s)'
        print("   only-referee:", k[1], "referee:", mine[k]['verdict'], "| author cache:", cache.get((k[0], akey), 'never examined'), "| author's certify_bad now:", av, flush=True)
    for k in sorted((au_ref - my_ref) & my_all):
        print("   only-author (referee verdict %s):" % mine[k]['verdict'], k[1], auth_lem[k][2])
