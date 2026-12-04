#!/usr/bin/env python3
"""Compare the three lists of six-point patterns that survive all refutations (k = 3):
  (A) the author's list ('unrefuted_full' in data/cegar_n6_k3.json, from the SAT-based search),
  (E) level 6 of the referee's SAT-free generation with the author's lemma list (just recomputed),
  (S) level 6 of the referee's from-scratch run (data/referee/ref_scratch_n7_k3_prescreen.json).
All three are put in the referee's canonical form before comparison.  The script also checks two
statements made in the note: the exact patterns of the six-point sets X6, E6 and G6 of
data/point_sets.json are among the eight survivors, and the only five-point pattern with a
certificate of type C2 in data/cegar_n5_k2.json is the pattern of the regular pentagon.

Written for this repository by the instance that assembled it; it compares lists and computes
patterns of explicit sets in exact arithmetic (class K of the referee's ref_configs.py).
Usage: compare_survivors.py <data dir> <ref_enum_n7_k3.json just produced> <dir of ref_enum.py>
"""
import json, os, sys
from fractions import Fraction as Fr
D, enum_json, RS = sys.argv[1], sys.argv[2], sys.argv[3]
sys.path.insert(0, RS)
from ref_enum import canon, normal, edges_of   # noqa: E402
from ref_configs import K                      # noqa: E402

a = set(canon(6, normal(tuple(u['key']))) for u in json.load(open(os.path.join(D, 'cegar_n6_k3.json')))['unrefuted_full'])
b = set(canon(6, normal(tuple(x))) for x in json.load(open(enum_json))['levels']['6'])
c = set(canon(6, normal(tuple(x))) for x in json.load(open(os.path.join(D, 'referee', 'ref_scratch_n7_k3_prescreen.json')))['survivors']['6'])
print('author: %d   referee (author lemmas): %d   referee (from scratch): %d' % (len(a), len(b), len(c)))
for key in sorted(a | b | c):
    print('  ', ''.join(map(str, key)), ' in:', ''.join(n for n, S in (('A', a), ('E', b), ('S', c)) if key in S))
ok = (a == b == c) and len(a) == 8


def pattern(S):
    d = S['d']
    P = [(K(Fr(x[0]), Fr(x[1]), d), K(Fr(y[0]), Fr(y[1]), d)) for x, y in S['points']]
    vals = []; col = []
    for i, j in edges_of(len(P)):
        dx = P[i][0] - P[j][0]; dy = P[i][1] - P[j][1]
        v = dx * dx + dy * dy
        for t, w in enumerate(vals):
            if w == v:
                col.append(t); break
        else:
            vals.append(v); col.append(len(vals) - 1)
    return canon(len(P), normal(tuple(col)))


sets = {S['name'].split(':')[0]: S for S in json.load(open(os.path.join(D, 'point_sets.json')))['sets']}
for name in ('X6', 'E6', 'G6'):
    key = pattern(sets[name])
    print('pattern of %s: %s  among the eight survivors: %s' % (name, ''.join(map(str, key)), key in a))
    ok &= key in a
E5 = edges_of(5)
pent = canon(5, normal(tuple(0 if (j - i) % 5 in (1, 4) else 1 for i, j in E5)))
c2 = [l for l in json.load(open(os.path.join(D, 'cegar_n5_k2.json')))['lemmas'] if l[0] == 5 and l[2] == 'C2']
isp = len(c2) == 1 and canon(5, normal(tuple(c2[0][1]))) == pent
print('the only five-point C2 pattern for k=2 is the regular-pentagon pattern:', isp)
ok &= isp
print('SURVIVOR LISTS AGREE' if ok else 'SURVIVOR LISTS DIFFER')
sys.exit(0 if ok else 1)
