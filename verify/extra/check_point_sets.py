#!/usr/bin/env python3
"""Exact check of every point set listed in data/point_sets.json.

Written for this repository by the instance that assembled it (not by the author or the referee
instance).  It contains no verifier of its own for the general case: it feeds each set to the
referee's verifier `analyse` in verify/referee/scripts/ref_configs.py (exact arithmetic in Q(sqrt d),
"no four concyclic" tested from the definition via the circumcentre of three non-collinear points).
For the sets given in triangular-lattice coordinates it adds a second, pure-integer check that does
not share any code with ref_configs.py.

Usage: check_point_sets.py <point_sets.json> <directory containing ref_configs.py>
"""
import itertools, json, sys
from fractions import Fraction as Fr

data = json.load(open(sys.argv[1]))
sys.path.insert(0, sys.argv[2])
from ref_configs import K, analyse   # noqa: E402


def det(M):
    if len(M) == 1:
        return M[0][0]
    return sum((-1) ** j * M[0][j] * det([r[:j] + r[j + 1:] for r in M[1:]]) for j in range(len(M)))


def lattice_check(P):
    """P: integer pairs (a,b) standing for a + b*omega, omega = exp(i*pi/3); |(a,b)|^2 = a^2+ab+b^2.
    The map (a,b) -> (a + b/2, b*sqrt(3)/2) is linear and invertible, so collinearity is det[a,b,1]=0
    and 'concyclic or collinear' is det[a^2+ab+b^2, a, b, 1] = 0."""
    q = lambda a, b: a * a + a * b + b * b
    n = len(P)
    col = [t for t in itertools.combinations(range(n), 3) if det([[P[i][0], P[i][1], 1] for i in t]) == 0]
    cyc = [t for t in itertools.combinations(range(n), 4)
           if det([[q(*P[i]), P[i][0], P[i][1], 1] for i in t]) == 0]
    pin = [len(set(q(P[i][0] - P[j][0], P[i][1] - P[j][1]) for j in range(n) if j != i)) for i in range(n)]
    return col, cyc, pin


ok = True
for S in data['sets']:
    d = S['d']
    pts = [(K(Fr(x[0]), Fr(x[1]), d), K(Fr(y[0]), Fr(y[1]), d)) for x, y in S['points']]
    assert len(pts) == S['n'], S['name']
    r, D = analyse(S['name'], pts, 1, d, expect_D=S['D'], expect_gp=S['general_position'])
    ok &= r
    if 'lattice' in S:
        col, cyc, pin = lattice_check([tuple(p) for p in S['lattice']])
        r2 = (max(pin) == S['D']) and not cyc and (not col) == S['general_position']
        print("    integer re-check in lattice coordinates: pinned counts %s, collinear triples %d, "
              "concyclic-or-collinear quadruples %d -> %s" % (pin, len(col), len(cyc), 'OK' if r2 else 'FAIL'))
        ok &= r2
        # the listed plane coordinates must be the images of the lattice coordinates
        for (a, b), (x, y) in zip(S['lattice'], S['points']):
            assert d == 3 and Fr(x[0]) == Fr(a) + Fr(b, 2) and Fr(x[1]) == 0 and Fr(y[0]) == 0 and Fr(y[1]) == Fr(b, 2)
print('ALL POINT SETS OK' if ok else 'SOME POINT SET FAILED')
sys.exit(0 if ok else 1)
