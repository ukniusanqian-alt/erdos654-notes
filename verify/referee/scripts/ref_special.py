#!/usr/bin/env python3
# >>> 654-pub header (added when the file was copied into this repository; nothing else changed)
# Origin : written by the independent referee instance of Claude Fable 5.2 on 2026-11-24.
# Source : 654-referee/scripts/ref_special.py   (working directory of that instance)
# SHA-256 of the original file: 1561b47487388e54686a8c5051a8381ca4c75a3b9b9f5d4d2faaa93d40e9b9ce
# Licence: Apache-2.0 (see LICENSE).
# <<< 654-pub header
"""Referee's own symbolic checks for Theorems A/B (non-special form of F and F_par).
Independent of the author's check_special.py: besides redoing the explicit computation p = f(p',q),
the derivative test is ALSO done by implicit differentiation with each of the three variables as the
dependent one (the special form (ii) is symmetric in the variables, so all three tests must agree)."""
import sympy as sp, random
from fractions import Fraction
p, pp, q, g, h, th = sp.symbols('p pp q gamma h theta')

def report(name, val): print("%-62s %s" % (name, val))

# ---------- the polynomials are the right ones
F = pp**2 - 2*p*pp - q**2 + 2*g*p*q
x = sp.Matrix([p, 0]); a = sp.Matrix([pp, 0]); b = q*sp.Matrix([sp.cos(th), sp.sin(th)])
diff = sp.simplify(((x-a).dot(x-a)) - ((x-b).dot(x-b)) - F.subs(g, sp.cos(th)))
report("|x-a|^2-|x-b|^2 == F (gamma=cos theta):", diff == 0)
Fp = (pp-p)**2 - (q-p)**2 - h**2
b2 = sp.Matrix([q, h])
report("parallel: |x-a|^2-|x-b|^2 == F_par:", sp.expand((x-a).dot(x-a) - (x-b2).dot(x-b2) - Fp) == 0)

# ---------- irreducibility over C: F = A + p*B, irreducible iff gcd(A,B)=1 (and B != 0)
A_ = sp.expand(F.subs(p, 0)); B_ = sp.expand(sp.diff(F, p))
report("F = A + p*B with A, B:", (sp.factor(A_), sp.factor(B_)))
res = sp.resultant(A_, B_, pp)       # common factor <=> resultant in pp vanishes identically (B is linear in pp)
report("Res_pp(A,B) =", sp.factor(res))
report("  -> vanishes identically iff gamma^2 = 1:", sp.factor(res))
for gv in [0, sp.Rational(1, 2), sp.Rational(-1, 3), sp.sqrt(2)/2, sp.Rational(99, 100)]:
    fac = sp.factor_list(F.subs(g, gv), p, pp, q, extension=[sp.I] + ([sp.sqrt(2)] if gv == sp.sqrt(2)/2 else []))
    report("  factor_list over Q(i[,sqrt2]) at gamma=%s: #factors" % gv, len(fac[1]))
report("  at gamma=1 F factors as:", sp.factor(F.subs(g, 1)))
report("  at gamma=-1 F factors as:", sp.factor(F.subs(g, -1)))
Ap = sp.expand(Fp.subs(p, 0)); Bp = sp.expand(sp.diff(Fp, p))
report("parallel: A, B:", (sp.factor(Ap), sp.factor(Bp)))
report("parallel: Res_pp(A,B) =", sp.factor(sp.resultant(Ap, Bp, pp)))
report("partials of F  (p, pp, q):", [sp.factor(sp.diff(F, v)) for v in (p, pp, q)])
report("partials of F_par (p, pp, q):", [sp.factor(sp.diff(Fp, v)) for v in (p, pp, q)])

# ---------- explicit test: p = f(pp,q)
f = sp.solve(F, p)[0]
R = sp.simplify(sp.diff(f, pp)/sp.diff(f, q))
report("f_pp/f_q =", sp.factor(R))
claimR = (pp**2 - 2*g*pp*q + q**2)/(g*pp**2 - 2*pp*q + g*q**2)
report("  equals author's ratio:", sp.simplify(R - claimR) == 0)
Psi = sp.together(sp.diff(sp.log(R), pp, q))
num, den = sp.fraction(sp.factor(Psi))
report("Psi =", sp.factor(Psi))
claimPsi = 2*(g**2-1)*(g*(pp**6 - 9*pp**4*q**2 - 9*pp**2*q**4 + q**6) + 8*(g**2+1)*pp**3*q**3)/((g*pp**2-2*pp*q+g*q**2)**2*(pp**2-2*g*pp*q+q**2)**2)
report("  equals author's Psi:", sp.simplify(Psi - claimPsi) == 0)
numpoly = sp.Poly(sp.expand(sp.numer(sp.together(claimPsi))), pp, q)
report("  coefficient of pp^3 q^3 in numerator:", sp.factor(numpoly.coeff_monomial(pp**3*q**3)))
report("  numerator coefficients (must not all vanish for real gamma, |gamma|<1):", [sp.factor(c) for c in numpoly.coeffs()])
fpar = sp.solve(Fp, p)[0]
Rp = sp.simplify(sp.diff(fpar, pp)/sp.diff(fpar, q))
Psip = sp.factor(sp.together(sp.diff(sp.log(Rp), pp, q)))
report("parallel: ratio =", sp.factor(Rp))
report("parallel: Psi =", Psip)
report("  equals author's -4h^2(h^4+3(pp-q)^4)/((pp-q)^4-h^4)^2:", sp.simplify(Psip + 4*h**2*(h**4+3*(pp-q)**4)/((pp-q)**4-h**4)**2) == 0)

# ---------- implicit-differentiation test, each variable as dependent one
def implicit_test(Fpoly, dep, ind, params, tag):
    """z=dep as implicit function of ind=(u,v).  T = d^2/du dv log(z_u/z_v) with z_u=-F_u/F_z etc.
    Evaluated exactly at random rational points of the surface (dep solved when F is linear in it,
    otherwise we substitute a point found by choosing the other variable)."""
    u, v = ind
    Fu, Fv, Fz = [sp.diff(Fpoly, s) for s in (u, v, dep)]
    zu = -Fu/Fz; zv = -Fv/Fz
    def D(expr, s):   # total derivative w.r.t. s (u or v), z depending on (u,v)
        return sp.diff(expr, s) + sp.diff(expr, dep)*(zu if s == u else zv)
    L = sp.log(zu/zv)
    T = sp.together(D(D(L, u), v))
    Tn = sp.numer(T)
    # reduce numerator modulo F: nonzero remainder as a polynomial => not identically zero on Z(F)
    gens = [p, pp, q]
    Tn_poly = sp.Poly(sp.expand(Tn), *gens, domain=sp.QQ.frac_field(*params) if params else sp.QQ)
    F_poly = sp.Poly(sp.expand(Fpoly), *gens, domain=Tn_poly.domain)
    # F irreducible => Z(F) irreducible; T vanishes on Z(F) iff F | numerator
    quo, rem = sp.div(Tn_poly, F_poly)
    report("%s dependent=%s: F divides numerator of T ?" % (tag, dep), rem.is_zero)
    return rem
for dep, ind in ((p, (pp, q)), (pp, (p, q)), (q, (p, pp))):
    implicit_test(F, dep, ind, [g], "intersecting")
    implicit_test(Fp, dep, ind, [h], "parallel    ")
# also for a few numeric gammas (in case divisibility happens for special real gamma in (-1,1))
print("spot checks at specific gamma (remainder zero?):")
for gv in [0, sp.Rational(1, 2), sp.Rational(-1, 2), sp.Rational(1, 3), sp.Rational(9, 10), sp.Rational(-99, 100)]:
    out = []
    for dep, ind in ((p, (pp, q)), (pp, (p, q)), (q, (p, pp))):
        Fg = F.subs(g, gv)
        u, v = ind
        Fu, Fv, Fz = [sp.diff(Fg, s) for s in (u, v, dep)]
        zu = -Fu/Fz; zv = -Fv/Fz
        D = lambda e, s: sp.diff(e, s) + sp.diff(e, dep)*(zu if s == u else zv)
        T = sp.together(D(D(sp.log(zu/zv), u), v))
        quo, rem = sp.div(sp.Poly(sp.expand(sp.numer(T)), p, pp, q, domain=sp.QQ), sp.Poly(Fg, p, pp, q, domain=sp.QQ))
        out.append(rem.is_zero)
    report("  gamma=%s" % gv, out)
# the numerator of Psi as a polynomial in (pp,q) vanishes identically for NO real gamma with |gamma|<1:
cs = [sp.factor(c) for c in numpoly.coeffs()]
sol = sp.solve([c for c in cs], g, dict=True)
report("gammas (complex) killing all numerator coefficients:", sol)
