#!/usr/bin/env python3

import matplotlib.pyplot as plt
import numpy as np
import sympy

Axmax, Azmax, Vzcurr, Vzmax, Vxcurr, Vy, Zcur, t, x = sympy.symbols(
	"Axmax Azmax Vzcurr Vzmax Vxcurr Vy Zcur, t x", real=True
)

v_map = {
	Axmax: 1.0,
	Azmax: 2.0,
	Vzcurr: -1.0,
	Vxcurr: 45.0,
	Vzmax: 6.0,
	Vy: 36.0,
}


def R(expr):
	try:
		return float(expr.subs(v_map))
	except TypeError:
		print(expr.subs(v_map))
		raise


# t_z est la valeur à laquelle on atteint Vzmax à partir de Vzcurr et avec l'accélération Azmax

t_z = abs(Vzmax - Vzcurr) / Azmax

t_x = sympy.Max(Vxcurr - Vy, 0) / Axmax

# partie de la courbe avant d'atteindre Vy (entre 0 et t_x)
x1_of_t = sympy.Lambda(t, Axmax * t**2 / 2 + Vxcurr * t + 0)
x1_of_x = sympy.Lambda(x, sympy.solve(sympy.Eq(x, x1_of_t(t)), t)[0])

x2_of_t = sympy.Lambda(t, Vy * t + x1_of_t(t_x))
x2_of_x = sympy.Lambda(x, sympy.solve(sympy.Eq(x, x2_of_t(t)), t)[0])

z1_of_t = sympy.Lambda(t, Azmax * t**2 / 2 + Vzcurr * t + Zcur)
z2_of_t = sympy.Lambda(t, Vzmax * t + z1_of_t(t_z))

t_x_val = R(t_x)
t_z_val = R(t_z)

print(t_x_val, t_z_val)

z1_of_x = z1_of_t.subs(t, x1_of_x)

if t_x_val < t_z_val:
	# on met plus longtemps pour atteindre la Vzmax que la Vy
	x1 = R(x1_of_t.subs(t, t_x))
	x2 = R(x1_of_t.subs(t, t_z))

	zu_of_x = 

else:
	# on met plus longtemps pour ralentir jusqu'à la Vy, que pour atteindre la Vzmax.
	x1 = R(x1_of_t.subs(t, t_z))
	x2 = R(x1_of_t.subs(t, t_x))
