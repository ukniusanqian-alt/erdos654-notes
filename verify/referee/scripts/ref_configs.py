#!/usr/bin/env python3
# >>> 654-pub header (added when the file was copied into this repository; nothing else changed)
# Origin : written by the independent referee instance of Claude Fable 5.2 on 2026-11-24.
# Source : 654-referee/scripts/ref_configs.py   (working directory of that instance)
# SHA-256 of the original file: caab3d54bc20f9bada833263b46a2e2de5208522ccf3ee8b67376e35cf864da5
# Licence: Apache-2.0 (see LICENSE).
# <<< 654-pub header
"""Referee's own exact verification of the explicit point sets (claims 2, 3).
Written from the definitions, independent of the author's verify_configs.py.

A point is stored as (x, c) meaning the real point (x, c*sqrt(s)), with x, c, s in a real quadratic
field K = Q(sqrt(d)) (elements = pairs of Fractions), s > 0 checked exactly.
 * distinct points
 * D(x) = number of distinct squared distances from x (squared distances lie in K: dx^2 + s*dc^2)
 * NoFourConcyclic, straight from the definition "exists a centre equidistant from the four points":
     - if some three of the four points are collinear, no circle contains them (a circle meets a line
       in at most 2 points) -> not concyclic (this covers four collinear points);
     - otherwise the centre must be the circumcentre of the first three points, which is computed
       exactly by solving the 2x2 linear system (perpendicular bisectors); the quadruple is concyclic
       iff the fourth point has the same squared distance to that centre.
 * optionally: no three collinear (general position).
"""
from fractions import Fraction as Fr
import itertools, sys

class K:
    """a + b*sqrt(d), d fixed positive non-square integer (class attribute set by factory)"""
    __slots__ = ('a', 'b', 'd')
    def __init__(self, a, b, d):
        self.a = Fr(a); self.b = Fr(b); self.d = d
    def _co(self, o):
        if isinstance(o, K):
            assert o.d == self.d
            return o
        return K(o, 0, self.d)
    def __add__(self, o): o = self._co(o); return K(self.a + o.a, self.b + o.b, self.d)
    __radd__ = __add__
    def __neg__(self): return K(-self.a, -self.b, self.d)
    def __sub__(self, o): o = self._co(o); return K(self.a - o.a, self.b - o.b, self.d)
    def __rsub__(self, o): return (-self) + o
    def __mul__(self, o):
        o = self._co(o)
        return K(self.a * o.a + self.d * self.b * o.b, self.a * o.b + self.b * o.a, self.d)
    __rmul__ = __mul__
    def inv(self):
        nrm = self.a * self.a - self.d * self.b * self.b
        assert nrm != 0
        return K(self.a / nrm, -self.b / nrm, self.d)
    def __truediv__(self, o): return self * self._co(o).inv()
    def is_zero(self): return self.a == 0 and self.b == 0
    def __eq__(self, o): o = self._co(o); return self.a == o.a and self.b == o.b
    def __hash__(self): return hash((self.a, self.b))
    def sign(self):
        a, b, d = self.a, self.b, self.d
        if b == 0: return (a > 0) - (a < 0)
        if a == 0: return (b > 0) - (b < 0)
        if a > 0 and b > 0: return 1
        if a < 0 and b < 0: return -1
        t = a * a - d * b * b          # sign(a + b sqrt d) when signs differ
        if a > 0: return (t > 0) - (t < 0)   # a>0>b : positive iff a^2 > d b^2
        return (t < 0) - (t > 0)             # a<0<b : positive iff d b^2 > a^2
    def __repr__(self):
        return str(self.a) if self.b == 0 else "(%s + %s*sqrt%d)" % (self.a, self.b, self.d)

def analyse(name, pts, s, d, expect_D=None, expect_gp=None):
    """pts: list of (x, c) with x, c convertible to K; real point = (x, c*sqrt(s))."""
    mk = lambda v: v if isinstance(v, K) else K(v, 0, d)
    P = [(mk(x), mk(c)) for x, c in pts]
    s = mk(s)
    assert s.sign() > 0, "s must be positive"
    n = len(P)
    # distinct points
    for i, j in itertools.combinations(range(n), 2):
        assert not (P[i][0] == P[j][0] and P[i][1] == P[j][1]), "repeated point"
    def d2(i, j):
        dx = P[i][0] - P[j][0]; dc = P[i][1] - P[j][1]
        return dx * dx + s * dc * dc
    def collinear(i, j, k):
        # det [[xj-xi, (cj-ci) sqrt s],[xk-xi,(ck-ci) sqrt s]] = sqrt(s) * det(...)
        return ((P[j][0] - P[i][0]) * (P[k][1] - P[i][1]) - (P[k][0] - P[i][0]) * (P[j][1] - P[i][1])).is_zero()
    def circumcentre(i, j, k):
        # centre (u, w sqrt s): |C-Pi|^2 = |C-Pj|^2 = |C-Pk|^2
        # 2u(xj-xi) + 2 s w (cj-ci) = xj^2 - xi^2 + s (cj^2 - ci^2), same with k
        a11 = 2 * (P[j][0] - P[i][0]); a12 = 2 * s * (P[j][1] - P[i][1])
        a21 = 2 * (P[k][0] - P[i][0]); a22 = 2 * s * (P[k][1] - P[i][1])
        b1 = P[j][0] * P[j][0] - P[i][0] * P[i][0] + s * (P[j][1] * P[j][1] - P[i][1] * P[i][1])
        b2 = P[k][0] * P[k][0] - P[i][0] * P[i][0] + s * (P[k][1] * P[k][1] - P[i][1] * P[i][1])
        det = a11 * a22 - a12 * a21
        assert not det.is_zero()
        return ((b1 * a22 - a12 * b2) / det, (a11 * b2 - a21 * b1) / det)
    col_triples = [t for t in itertools.combinations(range(n), 3) if collinear(*t)]
    colset = set(col_triples)
    concyclic = []
    for q in itertools.combinations(range(n), 4):
        if any(t in colset for t in itertools.combinations(q, 3)):
            continue
        u, w = circumcentre(q[0], q[1], q[2])
        def dc2(i):
            dx = P[i][0] - u; dc = P[i][1] - w
            return dx * dx + s * dc * dc
        r2 = dc2(q[0])
        assert dc2(q[1]) == r2 and dc2(q[2]) == r2
        if dc2(q[3]) == r2:
            concyclic.append(q)
    Ds = []
    for i in range(n):
        vals = set(d2(i, j) for j in range(n) if j != i)
        assert all(v.sign() > 0 for v in vals)
        Ds.append(len(vals))
    D = max(Ds)
    gp = (len(col_triples) == 0 and len(concyclic) == 0)
    ok = (len(concyclic) == 0) and (expect_D is None or D == expect_D) and (expect_gp is None or gp == expect_gp)
    print("%-42s n=%2d  D(x)=%s  D(A)=%d  concyclic 4-sets=%d  collinear triples=%d  general position=%s  -> %s"
          % (name, n, Ds, D, len(concyclic), len(col_triples), gp, "OK" if ok else "FAIL"))
    return ok, D

def main():
    ok = True
    F = Fr
    # ---- n=4: equilateral triangle (side 2) + centre: (-1,0),(1,0),(0,sqrt3),(0,sqrt3/3): y = c*sqrt(3)
    r, _ = analyse("n=4 triangle+centre", [(-1, 0), (1, 0), (0, 1), (0, F(1, 3))], 3, 2, expect_D=2); ok &= r
    # ---- n=6 two axes (axes swapped: (+-1,0),(+-3,0),(0,+-sqrt27)): y = c*sqrt(27)
    six = [(1, 0), (-1, 0), (3, 0), (-3, 0), (0, 1), (0, -1)]
    r, _ = analyse("n=6 two axes (0,+-1),(0,+-3),(+-sqrt27,0)", six, 27, 2, expect_D=3); ok &= r
    for drop in range(6):
        sub = [p for i, p in enumerate(six) if i != drop]
        r, _ = analyse("  n=5 subset (drop %d)" % drop, sub, 27, 2, expect_D=3); ok &= r
    r, _ = analyse("n=7 two axes + origin", six + [(0, 0)], 27, 2, expect_D=4); ok &= r
    # ---- Feng-type integer sets (+-s,0),(0,+-a)
    def axes(S0, A0, origin=False):
        pts = []
        for sv in S0: pts += [(sv, 0), (-sv, 0)]
        for a in A0: pts += [(0, a), (0, -a)]
        if origin: pts.append((0, 0))
        return pts
    r, _ = analyse("n=8  (+-1,+-2 ; +-3,+-4)", axes((1, 2), (3, 4)), 1, 2, expect_D=5); ok &= r
    r, _ = analyse("n=9  same + origin", axes((1, 2), (3, 4), True), 1, 2, expect_D=6); ok &= r
    r, _ = analyse("n=10 (+-1,+-2,+-3 ; +-4,+-5)", axes((1, 2, 3), (4, 5)), 1, 2, expect_D=6); ok &= r
    r, _ = analyse("n=11 same + origin", axes((1, 2, 3), (4, 5), True), 1, 2, expect_D=7); ok &= r
    # ---- general position 6-point prism: unit equilateral triangle + translate by (3/5,4/5); field Q(sqrt3), s=1
    h = K(0, F(1, 2), 3)   # sqrt3/2
    tri = [(K(0, 0, 3), K(0, 0, 3)), (K(1, 0, 3), K(0, 0, 3)), (K(F(1, 2), 0, 3), h)]
    v = (F(3, 5), F(4, 5))
    prism = tri + [(x + v[0], y + v[1]) for x, y in tri]
    r, _ = analyse("n=6 prism (general position)", prism, 1, 3, expect_D=3, expect_gp=True); ok &= r
    for drop in range(6):
        sub = [p for i, p in enumerate(prism) if i != drop]
        r, _ = analyse("  n=5 prism subset (drop %d)" % drop, sub, 1, 3, expect_D=3, expect_gp=True); ok &= r
    print("ALL OK" if ok else "SOME FAILED")
    return ok

if __name__ == '__main__':
    sys.exit(0 if main() else 1)
