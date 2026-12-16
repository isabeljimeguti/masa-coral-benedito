"""Estadísticas de conciertos y gráficos (PNG) para el informe.
Salidas: graficos/*.png y resultados/{conciertos_por_tipo,conciertos_por_anio,agrupaciones_ranking}.csv
Paleta categórica validada (modo claro): Sola azul · Con banda naranja · Con orquesta verde azulado · Banda y orquesta amarillo.
Todas las barras llevan el valor escrito (la validación avisa de contraste bajo en verde y amarillo).
"""
import re, textwrap, pandas as pd, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
from config import *

COL = {"Sola": "#2a78d6", "Con banda": "#eb6834", "Con orquesta": "#1baf7a", "Con banda y orquesta": "#eda100"}
TXT, SEC, MUT, GRID, SURF = "#0b0b0b", "#52514e", "#898781", "#e5e4e0", "#fcfcfb"
ORDEN = ["Sola", "Con banda", "Con orquesta", "Con banda y orquesta"]
fam = [f.name for f in fm.fontManager.ttflist]
plt.rcParams.update({"font.family": next((f for f in ["Inter", "Helvetica", "Arial", "DejaVu Sans"] if f in fam), "sans-serif"),
                     "figure.facecolor": SURF, "axes.facecolor": SURF, "savefig.facecolor": SURF, "text.color": TXT,
                     "axes.edgecolor": GRID, "axes.labelcolor": SEC, "xtick.color": SEC, "ytick.color": SEC, "font.size": 10})

def limpio(ax, grid="x"):
    for s in ("top", "right", "left"): ax.spines[s].set_visible(False)
    ax.spines["bottom"].set_color(GRID); ax.tick_params(length=0)
    ax.grid(axis=grid, color=GRID, linewidth=0.8); ax.set_axisbelow(True)

def main():
    GRAFICOS.mkdir(exist_ok=True)
    u = pd.read_csv(RESULTADOS / "conciertos_unificados.csv", dtype=str, keep_default_na=False)
    u["n"] = u.n_conciertos.astype(int)
    total = u.n.sum()

    # 1. tipos de concierto
    t = u.groupby("tipo").n.sum().reindex(ORDEN).fillna(0).astype(int)
    t.rename("conciertos").to_csv(RESULTADOS / "conciertos_por_tipo.csv", encoding="utf-8-sig")
    fig, ax = plt.subplots(figsize=(7.2, 2.9))
    y = list(range(len(t)))[::-1]
    for yi, tipo, v in zip(y, t.index, t.values):
        ax.barh(yi, v, color=COL[tipo], height=0.62); ax.text(v + 1.5, yi, f"{v}  ({v/total:.0%})", va="center", fontsize=10)
    ax.set_yticks(y); ax.set_yticklabels(t.index); ax.set_xlim(0, t.max() * 1.22); limpio(ax)
    ax.set_title(f"Conciertos de la Masa Coral según el acompañamiento (n = {total})", loc="left", fontsize=11, pad=10)
    fig.tight_layout(); fig.savefig(GRAFICOS / "fig1_tipos_de_concierto.png", dpi=200); plt.close(fig)

    # 2. conciertos por año y tipo
    v = u[u.anio != ""].copy(); v["anio"] = v.anio.astype(int)
    pa = v.pivot_table(index="anio", columns="tipo", values="n", aggfunc="sum", fill_value=0).reindex(columns=ORDEN, fill_value=0)
    pa.to_csv(RESULTADOS / "conciertos_por_anio.csv", encoding="utf-8-sig")
    fig, ax = plt.subplots(figsize=(9.2, 3.8))
    base = pd.Series(0, index=pa.index)
    for tipo in ORDEN:
        if pa[tipo].sum() == 0: continue
        ax.bar(pa.index.astype(str), pa[tipo], bottom=base, color=COL[tipo], label=tipo, width=0.72, edgecolor=SURF, linewidth=1.5)
        base += pa[tipo]
    for x, tot in zip(pa.index.astype(str), base): ax.text(x, tot + 0.4, int(tot), ha="center", fontsize=8.5, color=TXT)
    ax.set_ylim(0, base.max() * 1.12); ax.set_ylabel("Conciertos"); limpio(ax, "y"); ax.tick_params(axis="x", labelsize=8.5, rotation=60)
    ax.legend(ncol=4, frameon=False, loc="upper left", bbox_to_anchor=(0, 1.16), fontsize=9)
    sin_fecha = int(u[u.anio == ""].n.sum())
    if sin_fecha: ax.annotate(f"No se muestran {sin_fecha} concierto(s) sin año", xy=(1, 1.0), xycoords="axes fraction", ha="right", va="bottom", fontsize=8, color=MUT)
    fig.tight_layout(); fig.savefig(GRAFICOS / "fig2_conciertos_por_anio.png", dpi=200); plt.close(fig)

    # 3. principales agrupaciones colaboradoras
    cont = {}
    for r in u.itertuples():
        for g in [x.strip() for x in r.agrupaciones.split(";") if x.strip()]:
            if g.startswith("Orquesta propia"): g = "Orquesta propia de la Masa Coral"
            elif g.startswith("Orquesta (") and not g.startswith("Orquesta (sin"): g = "Orquesta (sin especificar)"
            cont[g] = cont.get(g, 0) + r.n
    ag = pd.Series(cont).sort_values(ascending=False)
    ag.rename("conciertos").to_csv(RESULTADOS / "agrupaciones_ranking.csv", encoding="utf-8-sig", header=True)
    nombradas = ag[~ag.index.str.contains("sin especificar")]
    top = nombradas[nombradas >= 2]
    color = ["#1baf7a" if re.match(r"Orquesta|Orquestina", g) else "#eb6834" if re.match(r"Banda|Bandas", g) else MUT for g in top.index]
    fig, ax = plt.subplots(figsize=(8, 0.42 * len(top) + 1.3))
    yy = list(range(len(top)))[::-1]
    for yi, (g, n), c in zip(yy, top.items(), color):
        ax.barh(yi, n, color=c, height=0.62); ax.text(n + 0.4, yi, str(n), va="center", fontsize=9.5)
    ax.set_yticks(yy); ax.set_yticklabels(top.index); ax.set_xlim(0, top.max() * 1.15); limpio(ax)
    ax.set_title("Agrupaciones que actuaron con la Masa Coral\n(número de conciertos en que figura cada una)", loc="left", fontsize=11, pad=10)
    from matplotlib.patches import Patch
    ax.legend(handles=[Patch(color="#1baf7a", label="Orquestas"), Patch(color="#eb6834", label="Bandas"), Patch(color=MUT, label="Otros conjuntos")],
              frameon=False, loc="lower right", fontsize=9)
    fig.tight_layout(); fig.savefig(GRAFICOS / "fig3_agrupaciones.png", dpi=200); plt.close(fig)

    # 4. obras más frecuentes por tipo y 5. globales
    por = pd.read_csv(RESULTADOS / "ranking_obras_por_tipo.csv", dtype={"n_conciertos": int}, keep_default_na=False)
    glob = pd.read_csv(RESULTADOS / "ranking_obras_global.csv", dtype={"n_conciertos": int}, keep_default_na=False)
    etq = lambda r: f"{r.titulo}" + (f" ({r.compositor})" if r.compositor else "")
    fig, axs = plt.subplots(1, 3, figsize=(15.5, 5.2))
    for ax, tipo in zip(axs, ["Sola", "Con banda", "Con orquesta"]):
        g = por[por.tipo == tipo].head(8)
        yy = list(range(len(g)))[::-1]
        for yi, r in zip(yy, g.itertuples()):
            ax.barh(yi, r.n_conciertos, color=COL[tipo], height=0.62); ax.text(r.n_conciertos + 0.1, yi, str(r.n_conciertos), va="center", fontsize=9.5)
        ax.set_yticks(yy); ax.set_yticklabels(["\n".join(textwrap.wrap(etq(r), 38)) for r in g.itertuples()], fontsize=8.5)
        ax.set_xlim(0, g.n_conciertos.max() * 1.18); ax.xaxis.get_major_locator().set_params(integer=True); limpio(ax)
        ax.set_title(tipo, loc="left", fontsize=11, color=TXT)
    fig.supxlabel("Número de conciertos en que aparece la obra", fontsize=9, color=SEC)
    fig.tight_layout(); fig.savefig(GRAFICOS / "fig4_obras_por_tipo.png", dpi=200); plt.close(fig)

    g = glob.head(15)
    fig, ax = plt.subplots(figsize=(8.4, 5.4))
    yy = list(range(len(g)))[::-1]
    for yi, r in zip(yy, g.itertuples()):
        ax.barh(yi, r.n_conciertos, color=COL["Sola"], height=0.62); ax.text(r.n_conciertos + 0.12, yi, str(r.n_conciertos), va="center", fontsize=9.5)
    ax.set_yticks(yy); ax.set_yticklabels([etq(r)[:52] for r in g.itertuples()], fontsize=9)
    ax.set_xlim(0, g.n_conciertos.max() * 1.15); limpio(ax)
    ax.set_title("Obras más frecuentes en el conjunto de los conciertos", loc="left", fontsize=11, pad=10)
    ax.set_xlabel("Número de conciertos en que aparece la obra")
    fig.tight_layout(); fig.savefig(GRAFICOS / "fig5_obras_globales.png", dpi=200); plt.close(fig)
    print(t.to_string()); print(ag.head(20).to_string())

if __name__ == "__main__":
    main()
