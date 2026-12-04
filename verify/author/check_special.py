# >>> 654-pub header (added when the file was copied into this repository; nothing else changed)
# Origin : written by the first ("author") instance of Claude Fable 5.2 on 2026-11-24.
# Source : 654/check_special.py   (working directory of that instance)
# SHA-256 of the original file: 4de46a1baa544fba64b127cdd881be0d95d0ba8a65d1a864f7d43a5bb8744cd7
# Licence: Apache-2.0 (see LICENSE).  Symbolic computations for Theorems A and B.
# <<< 654-pub header
# Exact (sympy) verification of the non-speciality computations used in the line theorems.
import sympy as sp
p,pp,q,g,h=sp.symbols('p pp q gamma h',real=True)
# intersecting lines: F = pp^2 - 2 p pp - q^2 + 2 gamma p q ; solve p = f(pp,q)
F=pp**2-2*p*pp-q**2+2*g*p*q
f=sp.solve(F,p)[0]
print("f =",sp.simplify(f))
ratio=sp.simplify(sp.diff(f,pp)/sp.diff(f,q))
print("f_pp/f_q =",sp.factor(ratio))
u=sp.symbols('u')
R=(u**2-2*g*u+1)/(g*u**2-2*u+g)
print("check ratio == R(pp/q):",sp.simplify(ratio-R.subs(u,pp/q)))
Psi=sp.simplify(sp.diff(sp.log(ratio),pp,q))
print("d2/dpp dq log ratio =",sp.factor(Psi))
# is it identically zero for some gamma in (-1,1)?  numerator as polynomial in pp,q:
num=sp.numer(sp.together(Psi))
print("numerator:",sp.factor(num))
# distance check: x=(p,0), a=(pp,0), b=q(cos t, sin t), gamma=cos t
t=sp.symbols('t',real=True)
d1=(pp-p)**2
d2=(q*sp.cos(t)-p)**2+(q*sp.sin(t))**2
print("dist identity:",sp.simplify(d1-d2-F.subs(g,sp.cos(t))))
# irreducibility: F is linear in p with coefficients -2(pp-gamma q) and pp^2-q^2
print("gcd coeffs:",sp.gcd(pp-g*q,pp**2-q**2))
# parallel lines: x=(p,0), a=(pp,0), b=(q,h)
Fp=(pp-p)**2-(q-p)**2-h**2
fpar=sp.solve(Fp,p)[0]
ratio2=sp.simplify(sp.diff(fpar,pp)/sp.diff(fpar,q))
print("parallel: f =",sp.simplify(fpar)," ratio =",sp.factor(ratio2))
Psi2=sp.simplify(sp.diff(sp.log(ratio2),pp,q))
print("parallel: d2 log ratio =",sp.factor(Psi2))
