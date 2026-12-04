#!/usr/bin/env python3
# >>> 654-pub header (added when the file was copied into this repository; nothing else changed)
# Origin : written by the independent referee instance of Claude Fable 5.2 on 2026-11-24.
# Source : 654-referee/scripts/ref_ptolemy_identity.py   (working directory of that instance)
# SHA-256 of the original file: 1efa8a22f135e44b25b6ec3f8d70d0e499f56cd7d7a5009b9a243d18157667a8
# Licence: Apache-2.0 (see LICENSE).
# <<< 654-pub header
"""Symbolic identities behind the author's certificate type C2 and verify_gp7.py:
   det[ |p_i-p_j|^2 ]_{4x4}  =  -4 * ( det[ x^2+y^2, x, y, 1 ] )^2          (four planar points)
   Heron/CM_3: 2(ab+bc+ca)-(a^2+b^2+c^2) = 4 * ( det[ x, y, 1 ] )^2         (a,b,c squared side lengths)
so, for real points: 4x4 determinant = 0  <=>  concyclic or collinear ;  CM_3 = 0 <=> collinear."""
import sympy as sp
X = sp.symbols('x0:4'); Y = sp.symbols('y0:4')
d2 = lambda i, j: (X[i]-X[j])**2 + (Y[i]-Y[j])**2
D = sp.Matrix(4, 4, lambda i, j: d2(i, j))
inc = sp.Matrix(4, 4, lambda i, j: [X[i]**2+Y[i]**2, X[i], Y[i], 1][j]).det()
print("det D + 4*incircle^2 == 0 :", sp.expand(D.det() + 4*inc**2) == 0)
a, b, c = d2(0, 1), d2(1, 2), d2(0, 2)
ori = sp.Matrix(3, 3, lambda i, j: [X[i], Y[i], 1][j]).det()
print("CM3 - 4*orient^2 == 0     :", sp.expand(2*(a*b+b*c+c*a) - (a*a+b*b+c*c) - 4*ori**2) == 0)
