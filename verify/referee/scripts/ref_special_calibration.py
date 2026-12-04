#!/usr/bin/env python3
# >>> 654-pub header (added when the file was copied into this repository; nothing else changed)
# Origin : written by the independent referee instance of Claude Fable 5.2 on 2026-11-24.
# Source : 654-referee/scripts/ref_special_calibration.py   (working directory of that instance)
# SHA-256 of the original file: 90e01ebab5b26a99e7efb0d407b22f154b1038c8ec7b6c8afc03869752486eb7
# Licence: Apache-2.0 (see LICENSE).
# <<< 654-pub header
"""Calibration of the derivative test  d^2/dx dy log(f_x/f_y) == 0  on cases whose answer is known:
 - z = x + y, z = x*y, z = x^2 + y^2 (distance between ORTHOGONAL lines), z = (x-y)^2 + h^2 (PARALLEL lines): special
 - z = x^2 - 2*g*x*y + y^2, 0<|g|<1 (distance between two lines at a general angle): NOT special
   (Sharir-Sheffer-Solymosi: the two-line distinct-distance problem is exceptional exactly for parallel / orthogonal lines)
The test must return 0 exactly in the first group and a nonzero function in the second."""
import sympy as sp
x, y, g, h = sp.symbols('x y gamma h')
def T(f): return sp.simplify(sp.diff(sp.log(sp.diff(f, x)/sp.diff(f, y)), x, y))
for name, f in (("x+y", x + y), ("x*y", x*y), ("x^2+y^2 (orthogonal lines)", x**2 + y**2), ("(x-y)^2+h^2 (parallel lines)", (x - y)**2 + h**2),
                ("x^2-2*gamma*x*y+y^2 (general angle)", x**2 - 2*g*x*y + y**2)):
    print("%-40s test value: %s" % (name, sp.factor(T(f))))
