"""Lançador de duas rodas da versão 1: força, rotação, voo da bola e correção do tiro.
Correr: simulacao/.venv/Scripts/python docs/lancador/contas_lancador.py      (S = suposição)"""
import os
import numpy as np
G = 9.81
M, RHO = 0.005, 1800                      # kg por bola; kg/m3 da argila (S)
DB = (6 * M / RHO / np.pi) ** (1 / 3)     # diâmetro da bola
H = 0.90                                  # m: altura de saída
RW, MW, FOLGA = 0.030, 0.100, 0.002       # S: raio (m) e massa (kg) de cada roda; aperto de cada lado (m)
PASSA = 0.90                              # S: a bola sai a 90% da velocidade da borda
K = 0.5 * 1.2 * 0.47 * np.pi * DB**2 / 4  # resistência do ar de uma esfera (Cd 0,47)
S_V, S_MIRA, S_VER = 0.025, np.radians(1), 0.10      # S: dispersão da velocidade, da mira; erro da câmara a ver onde caiu (m)


def v_saida(d, elev=45):
    """velocidade para cair a d metros, sem ar"""
    a = np.radians(elev); return np.sqrt(G * d * d / (2 * np.cos(a)**2 * (d * np.tan(a) + H)))


def voo(v, azim=0.0, elev=45, robo=0.0, vento=(0.0, 0.0), dt=0.002):
    """Voo com ar. x = para o alvo, y = ao comprido da cerca (sentido do robô). Aceita vetores. Devolve x, y no chão, tempo e altura máxima."""
    v, azim = np.broadcast_arrays(np.asarray(v, float), np.asarray(azim, float)); e = np.radians(elev)
    p = np.stack([0 * v, 0 * v, 0 * v + H]); u = np.stack([v * np.cos(e) * np.cos(azim), v * np.cos(e) * np.sin(azim) + robo, v * np.sin(e)])
    w = np.array([vento[0], vento[1], 0.0]).reshape(3, *[1] * v.ndim); t = 0 * v; topo = p[2].copy()
    for _ in range(2000):
        ar = p[2] > 0
        if not ar.any(): break
        rel = u - w; a = -K / M * np.sqrt((rel**2).sum(0)) * rel; a[2] -= G
        u = u + a * dt * ar; p = p + u * dt * ar; t = t + dt * ar; topo = np.maximum(topo, p[2])
    return p[0], p[1], t, topo


def apontar(d, robo):
    """tiro que cai a d metros, em frente, com o robô a andar: resolve o voo por tentativa e correção"""
    v, az = v_saida(d), 0.0
    for _ in range(12):
        x, y, t, _ = voo(v, az, robo=robo); v = v * (1 + (d - x) / (1.8 * d)); az = az - y / d
    return float(v), float(az)


def aprender(n=2000, tiros=25, desvio=0.08, vento=(0.0, 3.0), ganho=0.3, seed=2, corrige=True):
    """erro de cada tiro a 4 m, com rodas mal calibradas (desvio) e vento constante que o robô não conhece"""
    r = np.random.default_rng(seed); v0, a0 = apontar(4, 0.0); kv = np.ones(n); ka = np.zeros(n); err = []
    escala = 1 + r.normal(0, desvio, n)
    for _ in range(tiros):
        x, y, *_ = voo(v0 * kv * escala * (1 + r.normal(0, S_V, n)), a0 + ka + r.normal(0, S_MIRA, n), vento=vento, dt=0.01)
        err.append(np.percentile(np.hypot(x - 4, y), 95))
        if corrige:
            kv = kv * (1 + ganho * (4 - (x + r.normal(0, S_VER, n))) / (1.8 * 4)); ka = ka - ganho * (y + r.normal(0, S_VER, n)) / 4
    return np.array(err)


if __name__ == "__main__":
    print(f"bola: {DB*1000:.1f} mm; 3 kg = {3/M:.0f} bolas, {1.5/RHO/0.6*1000:.1f} L por depósito (60% de enchimento)")
    print("dist | v sem ar | v com ar | rpm | tempo | altura | desvio robô 0,5 m/s sem compensar | mira | vento lateral 5 m/s | vento de frente 5 m/s")
    for d in (2, 3, 4, 5):
        v, az = apontar(d, 0.0); vr, azr = apontar(d, 0.5); _, _, t, top = voo(v)
        rpm = v / PASSA / RW * 60 / (2 * np.pi)
        print(f"  {d} m | {v_saida(d):.2f} | {v:.2f} | {rpm:.0f} | {t:.2f} s | {top:.2f} m | {voo(v, robo=.5)[1]:.2f} m | {np.degrees(azr):.1f} graus | {voo(v, vento=(0,5))[1]:.2f} m | {voo(v, vento=(-5,0))[0]-d:.2f} m")
    v = apontar(5, 0)[0]; s = 2 * np.sqrt(2 * RW * FOLGA); f = M * v * v / (2 * s)
    I = 2 * 0.5 * MW * RW**2; w = v / PASSA / RW; E = 0.5 * I * w * w; gasto = M * v * v / PASSA
    print(f"tiro de 5 m: contacto {s*1000:.0f} mm, força {f:.1f} N no total, aperto por roda com atrito 0,5: {f/2/0.5:.1f} N")
    print(f"energia nas rodas {E:.2f} J, gasta {gasto:.2f} J, perdem {100*(1-np.sqrt(1-gasto/E)):.0f}% de velocidade; um motor de 10 W repõe em {gasto/10:.2f} s")
    print(f"386 tiros por dia, a arrancar as rodas do zero de cada vez com 50% de rendimento: {386*E/0.5/3600:.2f} Wh")
    col = 0.45; print(f"coluna de {col} m: {col/DB:.0f} bolas, peso {col/DB*M*G:.1f} N")
    for e in (45, 25):
        vv = v_saida(4, e); print(f"elevação {e} graus, 4 m: {vv:.2f} m/s, altura {voo(vv, elev=e)[3]:.2f} m, +2,5% de velocidade dá {voo(vv*1.025, elev=e)[0]-voo(vv, elev=e)[0]:.2f} m, +1 grau dá {voo(vv, elev=e+1)[0]-voo(vv, elev=e)[0]:.2f} m")
    com, sem = aprender(), aprender(corrige=False)
    print("erro p95 por tiro, com correção:", np.round(com[[0, 2, 4, 9, 14, 24]], 2), "| sem:", round(sem[-1], 2), "| ideal, sem desvio nem vento:", round(aprender(desvio=0, vento=(0, 0), corrige=False)[-1], 2))
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt; from matplotlib.ticker import FuncFormatter
    plt.rcParams.update({"font.family": "Arial", "font.size": 10, "text.color": "#191919"}); AZ, LA, CI = "#257de0", "#f47230", "#666666"
    fig, ax = plt.subplots(1, 2, figsize=(10, 3.5)); a = ax[0]; a.set_title("a) Voo da bola, a 45°", loc="left", fontweight="bold", fontsize=11)
    marcas = ["0", "1"]
    for d in (2, 3, 4, 5):
        v = apontar(d, 0)[0]; ps = []; p = np.array([0, H]); u = v * np.array([1, 1]) / np.sqrt(2)
        while p[1] > 0: ps.append(p); u = u + (-K / M * np.hypot(*u) * u - [0, G]) * .002; p = p + u * .002
        ps = np.array(ps); a.plot(*ps.T, color=AZ, lw=2); marcas.append(f"{d}\n{v:.1f} m/s".replace(".", ","))
    a.set_xlim(0, 5.3); a.set_ylim(0, 2.3); a.set_xticks(range(6), marcas); a.set_xlabel("distância (m) e velocidade de saída"); a.set_ylabel("altura (m)")
    a = ax[1]; a.set_title("b) Corrigir com a câmara, tiros de 4 m", loc="left", fontweight="bold", fontsize=11); n = np.arange(1, 26)
    a.plot(n, sem, color=LA, ls="--", lw=2, label="sem correção"); a.plot(n, com, color=AZ, lw=2, label="com correção"); a.axhline(.5, color=CI, lw=.8, ls=":"); a.text(25, .51, "R8: 0,5 m", ha="right", fontsize=9, color=CI)
    a.set_ylim(0, 1.4); a.set_xlim(1, 25); a.set_xticks([1, 5, 10, 15, 20, 25]); a.set_xlabel("número do tiro"); a.set_ylabel("erro, percentil 95 (m)"); a.legend(frameon=False, fontsize=9, loc="lower left")
    for a in ax: a.spines[["top", "right"]].set_visible(False); a.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:g}".replace(".", ",")))
    fig.tight_layout(); fig.savefig(os.path.join(os.path.dirname(os.path.abspath(__file__)), "tiro.png"), dpi=150)
