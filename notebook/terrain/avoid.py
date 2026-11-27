import marimo

__generated_with = "0.25.2"
app = marimo.App(width="medium")


@app.cell
def _():
    import marimo as mo
    import sympy

    import numpy as np
    import matplotlib.pyplot as plt

    return mo, np, plt, sympy


@app.cell
def _(sympy):
    Vzcurr, Zcur= sympy.symbols(
    	"V_z Z", real=True
    )
    Axmax, Azmax, Vzmax, Vxcurr, Vy = sympy.symbols(
    	"\\hat{A_x} \\hat{A_z} \\hat{V_z} V_x V_y", real=True, positive=True
    )
    v_map = {
    	Axmax: 1.0,
    	Azmax: 2.0,
    	Vzcurr: -3.0,
    	Vxcurr: 45.0,
    	Vzmax: 6.0,
    	Vy: 36.0,
        Zcur: 1000.0,
    }
    t, x = sympy.symbols("t x", real=True)

    def R(expr):
    	try:
    		return float(expr.subs(v_map))
    	except TypeError:
    		return expr.subs(v_map)

    return Axmax, Azmax, R, Vxcurr, Vy, Vzcurr, Vzmax, Zcur, t, x


@app.cell(hide_code=True)
def _(Azmax, Vzcurr, Vzmax, sympy, t_x):
    t_z = abs(Vzmax - Vzcurr) / Azmax
    sympy.Eq(sympy.Symbol("t_z"), t_x)
    return (t_z,)


@app.cell(hide_code=True)
def _(Axmax, Vxcurr, Vy, sympy):
    t_x = sympy.Max(Vxcurr - Vy, 0) / Axmax
    sympy.Eq(sympy.Symbol("t_x"), t_x)
    return (t_x,)


@app.cell
def _(Axmax, Vxcurr, Vy, sympy, t, t_x):
    # partie de la courbe avant d'atteindre Vy (entre 0 et t_x)
    x1_of_t = sympy.Lambda(t, -Axmax * t**2 / 2 + Vxcurr * t + 0)
    # partie de la courbe après avoir atteind la Vy
    x2_of_t = sympy.Lambda(t, Vy * (t - t_x) + x1_of_t(t_x))
    return x1_of_t, x2_of_t


@app.cell
def _(R, mo, np, plt, t_x, x1_of_t, x2_of_t):
    _t1_arr = np.linspace(0.0, R(t_x), 32)
    _t2_arr = np.linspace(R(t_x), R(t_x) + 5, 32)
    _x1_arr = [R(x1_of_t(u)) for u in _t1_arr]
    _x2_arr = [R(x2_of_t(u)) for u in _t2_arr]
    _fig, _ax = plt.subplots()
    _ax.plot(_t1_arr, _x1_arr)
    _ax.plot(_t2_arr, _x2_arr)
    mo.mpl.interactive(_fig)
    return


@app.cell
def _(sympy, t, x, x1_of_t, x2_of_t):
    # les mêmes mais inversées (ie. t en fonction de x)
    x1_of_x = sympy.Lambda(x, sympy.solve(sympy.Eq(x, x1_of_t(t)), t)[0])
    x2_of_x = sympy.Lambda(x, sympy.solve(sympy.Eq(x, x2_of_t(t)), t)[0])
    return x1_of_x, x2_of_x


@app.cell
def _(Azmax, Vzcurr, Vzmax, Zcur, sympy, t, t_z):
    z1_of_t = sympy.Lambda(t, Azmax * t**2 / 2 + Vzcurr * t + Zcur)
    z2_of_t = sympy.Lambda(t, Vzmax * (t - t_z) + z1_of_t(t_z))
    return z1_of_t, z2_of_t


@app.cell
def _(R, mo, np, plt, t_z, z1_of_t, z2_of_t):
    _t1_arr = np.linspace(0.0, R(t_z), 32)
    _t2_arr = np.linspace(R(t_z), R(t_z) + 5, 32)
    _z1_arr = [R(z1_of_t(u)) for u in _t1_arr]
    _z2_arr = [R(z2_of_t(u)) for u in _t2_arr]
    _fig, _ax = plt.subplots()
    _ax.plot(_t1_arr, _z1_arr)
    _ax.plot(_t2_arr, _z2_arr)
    mo.mpl.interactive(_fig)
    return


@app.cell
def _(R, t_x, t_z):
    t_x_val = R(t_x)
    t_z_val = R(t_z)

    print(t_x_val, t_z_val)
    return t_x_val, t_z_val


@app.cell
def _(sympy, x, x1_of_x, z1_of_t):
    z1_of_x = sympy.Lambda(x, z1_of_t(x1_of_x(x)))
    z1_of_x
    return (z1_of_x,)


@app.cell
def _(
    R,
    sympy,
    t_x,
    t_x_val,
    t_z,
    t_z_val,
    x,
    x1_of_t,
    x1_of_x,
    x2_of_x,
    z1_of_t,
    z2_of_t,
):
    if t_x_val < t_z_val:
        # on met plus longtemps pour atteindre la Vzmax que la Vy
        x1 = R(x1_of_t(t_x))
        x2 = R(x1_of_t(t_z))
    
        z2_of_x = sympy.Lambda(x, z1_of_t(x1_of_x(x)))

    else:
        # on met plus longtemps pour ralentir jusqu'à la Vy, que pour atteindre la Vzmax.
        x1 = R(x1_of_t(t_z))
        x2 = R(x1_of_t(t_x))
    
        z2_of_x = sympy.Lambda(x, z2_of_t(x1_of_x(x)))

    z3_of_x = sympy.Lambda(x, z2_of_t(x2_of_x(x)))

    return x1, x2, z2_of_x, z3_of_x


@app.cell
def _(R, mo, np, plt, x1, x2, z1_of_x, z2_of_x, z3_of_x):
    _fig, _ax = plt.subplots()
    _x1_arr = np.linspace(0, x1, 32)
    _z1_arr = [R(z1_of_x(u)) for u in _x1_arr]
    _x2_arr = np.linspace(x1, x2, 32)
    _z2_arr = [R(z2_of_x(u)) for u in _x2_arr]
    _x3_arr = np.linspace(x2, x2 *1.3, 32)
    _z3_arr = [R(z3_of_x(u)) for u in _x3_arr]


    _ax.plot(_x1_arr, _z1_arr)
    _ax.plot(_x2_arr, _z2_arr)
    _ax.plot(_x3_arr, _z3_arr)
    mo.mpl.interactive(_fig)
    return


if __name__ == "__main__":
    app.run()
