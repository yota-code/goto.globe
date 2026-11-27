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
    Axmax, Azmax, Vzcurr, Vzmax, Vxcurr, Vy, Zcur = sympy.symbols(
    	"Axmax Azmax Vzcurr Vzmax Vxcurr Vy Zcur", real=True
    )
    v_map = {
    	Axmax: 1.0,
    	Azmax: 2.0,
    	Vzcurr: -1.0,
    	Vxcurr: 45.0,
    	Vzmax: 6.0,
    	Vy: 36.0,
    }
    t, x = sympy.symbols("t x", real=True)
    return


@app.cell
def _():
    return


@app.cell
def _(mo, np, plt):
    # Un style plus propre par défaut
    plt.style.use("seaborn-v0_8-whitegrid")

    fig, ax = plt.subplots(figsize=(7, 4), dpi=120)
    x = np.linspace(0, 10, 100)
    ax.scatter(x, np.sin(x), color="#2563eb", alpha=0.8)
    ax.spines[["top", "right"]].set_visible(False)  # Épure les bordures

    # Rendre le graphique réactif dans marimo (dernière ligne de la cellule)
    #chart_mpl = mo.ui.matplotlib(ax)
    #chart_mpl

    mo.mpl.interactive(fig)
    return


@app.cell
def _(mo):
    import altair as alt
    import pandas as pd

    df = pd.DataFrame({"x": range(20), "y": [i**1.5 for i in range(20)]})

    base = (
        alt.Chart(df)
        .mark_circle(size=80, color="#2563eb")
        .encode(x="x", y="y", tooltip=["x", "y"])
        .properties(width="container", height=300)# S'adapte à la largeur de la cellule
        .interactive()
    )

    # Sélection réactive automatique : chart.value contient le DataFrame filtré
    chart_alt = mo.ui.altair_chart(base)
    chart_alt
    return


if __name__ == "__main__":
    app.run()
