"""Figuras da simulação (chamado por pastor_sim.py)."""
import os
import numpy as np
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pastor_sim as ps

AZUL, LARANJA, AQUA, TINTA, CINZA = "#257de0", "#f47230", "#00b894", "#191919", "#666666"
plt.rcParams.update({"font.family": "Arial", "text.color": TINTA, "axes.edgecolor": "#cccccc", "font.size": 10})


def pt(v, c=1): return f"{v:.{c}f}".replace(".", ",")


def desenhar(tab, pasta):
    # 1) estratégias, um painel por medida
    nomes = [c.nome for c in ps.ESTRATEGIAS[:4]]; y = np.arange(len(nomes))[::-1]
    fig, ax = plt.subplots(1, 3, figsize=(10, 3.2), sharey=True)
    for a, (q, tit, casas) in zip(ax, ((1, "Passagens de cabras em 8 h", 0), (5, "Cheiro gasto (kg)", 1), (6, "Distância do robô (km)", 1))):
        m = np.array([tab[n][:, q].mean() for n in nomes]); e = np.array([1.96 * tab[n][:, q].std(ddof=1) / len(tab[n]) ** .5 for n in nomes])
        a.barh(y, m, .45, color=AZUL); a.errorbar(m, y, xerr=e, fmt="none", ecolor=TINTA, elinewidth=1, capsize=3)
        for yy, v, ee in zip(y, m, e): a.text(v + ee + m.max() * .04, yy, pt(v, casas), va="center")
        a.set_title(tit, loc="left", fontsize=11, fontweight="bold"); a.set_xlim(0, (m + e).max() * 1.25)
        a.spines[["top", "right", "bottom"]].set_visible(False); a.set_xticks([]); a.tick_params(length=0)
    ax[0].set_yticks(y, nomes)
    fig.text(.01, .02, f"Simulado: média de {len(tab[nomes[0]])} dias; traço = intervalo de confiança de 95%.", color=CINZA, fontsize=9)
    fig.tight_layout(rect=(0, .07, 1, 1)); fig.savefig(os.path.join(pasta, "estrategias.png"), dpi=150); plt.close(fig)
    # 2) mapa em três instantes
    h = [0.5, 3, 7]; filme = {x * 3600.0: None for x in h}; ps.simular(ps.FINAL, 1, filme)
    fig, ax = plt.subplots(1, 3, figsize=(10, 4.1))
    for a, x in zip(ax, h):
        pos, tm, tipo, rob, n = filme[x * 3600.0]; on = np.isfinite(tm)
        a.plot([0, ps.LADO, ps.LADO, 0, 0], [0, 0, ps.LADO, ps.LADO, 0], color="#cccccc", lw=1, zorder=1)
        for k, c, nome in ((0, AZUL, "marca, cheiro A"), (1, LARANJA, "marca, cheiro B")):
            z = on & (tipo == k); a.scatter(*ps.CENTROS[z].T, s=16, color=c, label=nome, zorder=2)
        a.scatter(*pos.T, s=16, color=CINZA, marker="^", label="cabra", zorder=3)
        a.scatter(*rob, s=90, color=TINTA, marker="s", edgecolor="white", linewidth=1.5, label="robô", zorder=4)
        a.set_title(f"{pt(x) if x % 1 else x} h: {n} marcas lançadas", loc="left", fontsize=11, fontweight="bold")
        a.set_aspect("equal"); a.axis("off"); a.set_xlim(-15, ps.LADO + 15); a.set_ylim(-15, ps.LADO + 15)
    ax[0].plot([0, 100], [-13, -13], color=TINTA, lw=2); ax[0].text(108, -13, "100 m", va="center", fontsize=9)
    fig.legend(*ax[2].get_legend_handles_labels(), loc="lower center", ncol=4, frameon=False)
    fig.tight_layout(rect=(0, .07, 1, 1)); fig.savefig(os.path.join(pasta, "mapa.png"), dpi=150); plt.close(fig)
