#!/usr/bin/env python3
"""Symbolic check (sympy, exact) of every displayed formula used in Sections 5 and 6 of the note.

Written for this repository by the instance that assembled it.  It checks the formulas in the form
in which the note states them; the author's check_special.py and the referee's ref_special.py check
the same facts through the mixed second derivative of log(f_{p'}/f_q) instead.
"""
import sympy as sp

p, pp, q, g, h, th = sp.symbols('p pp q gamma h theta')
s, t, s2, t2 = sp.symbols('s t s2 t2')
ok = True


def chk(name, cond):
    global ok
    cond = bool(cond)
    ok &= cond
    print('%-78s %s' % (name, 'True' if cond else 'FALSE'))


# ---------------- intersecting lines
F = pp**2 - 2*p*pp - q**2 + 2*g*p*q
x = sp.Matrix([p, 0]); a = sp.Matrix([pp, 0]); b = q*sp.Matrix([sp.cos(th), sp.sin(th)])
chk("|x-a|^2 - |x-b|^2 = F(p,p',q) with gamma = cos(theta)",
    sp.simplify((x - a).dot(x - a) - (x - b).dot(x - b) - F.subs(g, sp.cos(th))) == 0)
chk("F = (p'^2 - q^2) - 2p(p' - gamma q)", sp.expand(F - ((pp**2 - q**2) - 2*p*(pp - g*q))) == 0)
chk("F(p,p,q) = -(p^2 - 2 gamma p q + q^2)   (so p'=p is never a zero for q off the line)",
    sp.expand(F.subs(pp, p) + (p**2 - 2*g*p*q + q**2)) == 0)
chk("partial derivatives: -2(p'-gamma q), 2(p'-p), -2(q-gamma p)",
    sp.expand(sp.diff(F, p) + 2*(pp - g*q)) == 0 and sp.expand(sp.diff(F, pp) - 2*(pp - p)) == 0
    and sp.expand(sp.diff(F, q) + 2*(q - g*p)) == 0)
chk("p' - gamma q divides p'^2 - q^2 only if gamma^2 = 1  (remainder (gamma^2-1) q^2)",
    sp.expand(sp.rem(pp**2 - q**2, pp - g*q, pp) - (g**2 - 1)*q**2) == 0)
f = (pp**2 - q**2) / (2*(pp - g*q))
chk("F(f(p',q), p', q) = 0", sp.simplify(F.subs(p, f)) == 0)
N = lambda u, v: u**2 - 2*g*u*v + v**2
D = lambda u, v: g*u**2 - 2*u*v + g*v**2
chk("f_{p'} = N/(2(p'-gamma q)^2),  f_q = D/(2(p'-gamma q)^2)",
    sp.simplify(sp.diff(f, pp) - N(pp, q)/(2*(pp - g*q)**2)) == 0
    and sp.simplify(sp.diff(f, q) - D(pp, q)/(2*(pp - g*q)**2)) == 0)
E = N(s, t)*N(s2, t2)*D(s, t2)*D(s2, t) - N(s, t2)*N(s2, t)*D(s, t)*D(s2, t2)
val = sp.factor(E.subs({s: 1, t: 1, s2: 2, t2: 2}))
chk("E(1,1,2,2) = -144 (1-gamma)^3 (1+gamma)", sp.expand(val + 144*(1 - g)**3*(1 + g)) == 0)
print("    E(1,1,2,2) =", val)

# ---------------- parallel lines
Fp = (pp - p)**2 - (q - p)**2 - h**2
x = sp.Matrix([p, 0]); a = sp.Matrix([pp, 0]); b = sp.Matrix([q, h])
chk("parallel: |x-a|^2 - |x-b|^2 = F_par(p,p',q)", sp.expand((x - a).dot(x - a) - (x - b).dot(x - b) - Fp) == 0)
chk("parallel: F_par = (p'^2 - q^2 - h^2) - 2p(p' - q)", sp.expand(Fp - ((pp**2 - q**2 - h**2) - 2*p*(pp - q))) == 0)
chk("parallel: F_par(p,p,q) = -(q-p)^2 - h^2", sp.expand(Fp.subs(pp, p) + (q - p)**2 + h**2) == 0)
chk("parallel: p'^2 - q^2 - h^2 at p' = q equals -h^2", sp.expand((pp**2 - q**2 - h**2).subs(pp, q) + h**2) == 0)
fp = (pp**2 - q**2 - h**2) / (2*(pp - q))
chk("parallel: F_par(f(p',q), p', q) = 0", sp.simplify(Fp.subs(p, fp)) == 0)
Np = lambda u, v: (u - v)**2 + h**2
Dp = lambda u, v: (u - v)**2 - h**2
chk("parallel: f_{p'} = N/(2(p'-q)^2),  f_q = D/(2(p'-q)^2)",
    sp.simplify(sp.diff(fp, pp) - Np(pp, q)/(2*(pp - q)**2)) == 0
    and sp.simplify(sp.diff(fp, q) - Dp(pp, q)/(2*(pp - q)**2)) == 0)
Ep = Np(s, t)*Np(s2, t2)*Dp(s, t2)*Dp(s2, t) - Np(s, t2)*Np(s2, t)*Dp(s, t)*Dp(s2, t2)
valp = sp.factor(Ep.subs({s: 0, t: 0, s2: 2*h, t2: 2*h}))
chk("parallel: E(0,0,2h,2h) = -16 h^8", sp.expand(valp + 16*h**8) == 0)

# ---------------- the two determinant identities behind certificate type C2
X = sp.symbols('x0:4'); Y = sp.symbols('y0:4')
d2 = lambda i, j: (X[i] - X[j])**2 + (Y[i] - Y[j])**2
Dm = sp.Matrix(4, 4, lambda i, j: d2(i, j))
inc = sp.Matrix(4, 4, lambda i, j: [X[i]**2 + Y[i]**2, X[i], Y[i], 1][j]).det()
chk("det[|p_i-p_j|^2]_{4x4} = -4 det[|p_i|^2, x_i, y_i, 1]^2", sp.expand(Dm.det() + 4*inc**2) == 0)
A_, B_, C_ = d2(0, 1), d2(1, 2), d2(0, 2)
ori = sp.Matrix(3, 3, lambda i, j: [X[i], Y[i], 1][j]).det()
chk("2(ab+bc+ca) - (a^2+b^2+c^2) = 4 det[x_i, y_i, 1]^2", sp.expand(2*(A_*B_ + B_*C_ + C_*A_) - (A_**2 + B_**2 + C_**2) - 4*ori**2) == 0)

# ---------------- arithmetic in the proofs of Theorems A and B
n, m, a_, M = sp.symbols('n m a M')
chk("m - 1 - (a-1) + (n-m-M)/2 = (n+m)/2 - a - M/2", sp.expand(m - 1 - (a_ - 1) + (n - m - M)/2 - ((n + m)/2 - a_ - M/2)) == 0)
chk("m - 1 - (a-1) + (n-m-M)/3 = n/3 + 2m/3 - a - M/3", sp.expand(m - 1 - (a_ - 1) + (n - m - M)/3 - (n/3 + 2*m/3 - a_ - M/3)) == 0)
print('ALL IDENTITIES OK' if ok else 'SOME IDENTITY FAILED')
raise SystemExit(0 if ok else 1)
