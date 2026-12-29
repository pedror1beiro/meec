"""Cinemática, seguimento da cerca e localização da versão 1.
Correr com o Python da simulação: simulacao/.venv/Scripts/python docs/movimento/contas_movimento.py
Os valores marcados com S são suposições."""
import os
import numpy as np

R, B, E = 0.20, 0.68, 0.70        # m: raio da roda, via, distância entre eixos (versão 1)
B_EF = B + E**2 / B               # via efetiva: ver movimento.md
CHI = B_EF / B
V = 0.5                           # m/s
KAPPA = 1.0                       # 1/m: rapidez com que volta à linha
W_MAX = 0.5                       # rad/s (S)
G = np.pi / 180
S_VEL, S_TORRE, D = 0.025, 1 * G, 4.0    # S: desvio-padrão da velocidade do tiro (2,5%) e da mira (1 grau); m até à linha
S_RTK, S_ODO = 0.02, 0.03         # S: m por eixo com RTK fixo; erro de escala da odometria
S_GIRO, S_BIAS = 0.1 * G, 0.01 * G       # S: rad/raiz(s) e rad/s


def rodas(v, w):
    """velocidade de rotação (rad/s) das rodas da esquerda e da direita"""
    return (v - w * B_EF / 2) / R, (v + w * B_EF / 2) / R


def seguir(chi_real, e0=1.0, dt=0.02, dist=10):
    """volta à linha a partir de e0; o robô calcula com CHI, o terreno tem chi_real"""
    e, th, out = e0, 0.0, []
    for i in range(int(dist / V / dt)):
        out.append((i * dt * V, e))
        w = np.clip(-V * (KAPPA**2 * e + 2 * KAPPA * th), -W_MAX, W_MAX) * CHI / chi_real
        e += V * np.sin(th) * dt; th += w * dt
    return np.array(out)


def erro_tiro(n, rng, th=0.0):
    """erro no alvo a D metros, para o lado: ao comprido da cerca e para fora"""
    v = np.sqrt(9.81 * D**2 / (D + 0.9)) * (1 + rng.normal(0, S_VEL, n)); c = v / np.sqrt(2)
    alc = c * (c + np.sqrt(c * c + 2 * 9.81 * 0.9)) / 9.81
    a = th + rng.normal(0, S_TORRE, n)
    return -alc * np.sin(a), alc * np.cos(a) - D


def localizar(troncos, sombra=(40, 80), n=1000, dt=0.2, seed=1):
    """EKF [x, y, rumo] ao longo de uma linha reta de 100 m, sem GNSS entre sombra[0] e sombra[1]. Devolve erros por passo."""
    rng = np.random.default_rng(seed); passos = int(100 / V / dt)
    esc, bias = rng.normal(0, S_ODO, n), rng.normal(0, S_BIAS, n)
    X = np.zeros((n, 3)); X[:, 2] = rng.normal(0, 3 * G, n)
    P = np.tile(np.diag([.02**2, .02**2, (3 * G)**2]), (n, 1, 1))
    arv = np.array([(x, y) for x in np.arange(-7, 115, 7.) for y in (-3.5, 3.5)])     # S: compasso de 7 m
    mapa = arv + rng.normal(0, 0.10, (n, len(arv), 2))                                 # S: mapa com 10 cm de erro
    erros = np.zeros((passos, n, 3)); I = np.eye(3)

    def corrigir(X, P, z, h, H, Rz):
        S = H @ P @ H.transpose(0, 2, 1) + Rz
        K = P @ H.transpose(0, 2, 1) @ np.linalg.inv(S)
        return X + (K @ (z - h)[..., None])[..., 0], (I - K @ H) @ P

    for i in range(passos):
        x = (i + 1) * V * dt                                                           # verdade: reta, rumo 0
        ds = V * dt * (1 + esc); dth = bias * dt + rng.normal(0, S_GIRO * np.sqrt(dt), n)
        c, s = np.cos(X[:, 2]), np.sin(X[:, 2])
        F = np.tile(I, (n, 1, 1)); F[:, 0, 2] = -ds * s; F[:, 1, 2] = ds * c
        X = X + np.stack([ds * c, ds * s, dth], 1)
        q = 10 * S_ODO**2 * V * dt                                                     # folga para o erro de escala
        L = np.stack([c, s], 1)[:, :, None]; Q = np.zeros((n, 3, 3)); Q[:, :2, :2] = q * L @ L.transpose(0, 2, 1)
        Q[:, 2, 2] = 2 * S_GIRO**2 * dt; P = F @ P @ F.transpose(0, 2, 1) + Q
        if not sombra[0] <= x < sombra[1]:
            H = np.tile(I[:2], (n, 1, 1)); z = np.array([x, 0]) + rng.normal(0, S_RTK, (n, 2))
            X, P = corrigir(X, P, z, X[:, :2], H, np.eye(2) * S_RTK**2)
        if troncos and i % 5 == 0:                                                     # 1 vez por segundo
            for j in np.flatnonzero(np.hypot(arv[:, 0] - x, arv[:, 1]) < 8):
                dv = arv[j] - (x, 0); z = np.stack([np.hypot(*dv) + rng.normal(0, .05, n), np.arctan2(dv[1], dv[0]) + rng.normal(0, 1 * G, n)], 1)
                dx, dy = mapa[:, j, 0] - X[:, 0], mapa[:, j, 1] - X[:, 1]; r = np.hypot(dx, dy)
                h = np.stack([r, np.arctan2(dy, dx) - X[:, 2]], 1); z[:, 1] = h[:, 1] + (z[:, 1] - h[:, 1] + np.pi) % (2 * np.pi) - np.pi
                H = np.zeros((n, 2, 3)); H[:, 0, 0] = -dx / r; H[:, 0, 1] = -dy / r; H[:, 1, 0] = dy / r**2; H[:, 1, 1] = -dx / r**2; H[:, 1, 2] = -1
                Rz = np.zeros((n, 2, 2)); Rz[:, 0, 0] = .05**2 + .25**2; Rz[:, 1, 1] = (1 * G)**2 + (.25 / r)**2   # inclui o erro do mapa, repetido
                X, P = corrigir(X, P, z, h, H, Rz)
        erros[i] = X - np.array([x, 0, 0])
    return erros


def p95(dx, dy): return np.percentile(np.hypot(dx, dy), 95, axis=-1)


def marca(erros, x, rng, rolar=0.0, dt=0.2):
    """erro total da marca (percentil 95) quando o robô está em x"""
    e = erros[int(round(x / V / dt)) - 1]; ax, ay = erro_tiro(len(e), rng, -e[:, 2])
    return p95(ax - e[:, 0] + rng.normal(0, rolar, len(e)), ay - e[:, 1] + rng.normal(0, rolar, len(e)))


if __name__ == "__main__":
    print(f"via efetiva {B_EF:.2f} m = {CHI:.2f} x {B} m")
    for nome, v, w in (("reta a 0,5 m/s", .5, 0), ("canto por fora, raio 4 m", .5, .5 / 4), ("rodar no lugar", 0, .5), ("pior caso", .5, .5)):
        l, r = rodas(v, w); print(f"  {nome:26s} esq {l:5.2f} dir {r:5.2f} rad/s ({l*9.549:.0f} e {r*9.549:.0f} rpm)")
    print(f"  sem contar com a derrapagem, 90 graus pedidos dão {90/CHI:.0f}")
    linhas = {c: seguir(c) for c in (1.5, CHI, 2.5)}
    for c, l in linhas.items():
        print(f"seguimento, chi real {c:.2f}: 5 cm da linha ao fim de {l[np.flatnonzero(abs(l[:,1])>.05)[-1]+1,0]:.1f} m, passa {max(0,-l[:,1].min())*100:.0f} cm para o outro lado")
    rng = np.random.default_rng(5); a, b = erro_tiro(200000, rng)
    print(f"tiro sozinho a {D:.0f} m: p95 {p95(a, b):.2f} m")
    casos = {"só odometria e IMU": localizar(False), "mais troncos no LiDAR": localizar(True)}
    for k, er in casos.items():
        print(k, "| rumo antes da sombra, desvio-padrão: %.2f graus" % (er[395, :, 2].std() / G))
        for m in (0, 5, 10, 20, 30, 40):
            j = int(round((40 + m) / V / .2)) - 1 - (m == 0)
            print(f"   {m:2d} m sem GNSS: posição p95 {p95(er[j,:,0], er[j,:,1]):.2f} m, marca p95 {marca(er, 40 + m - .1*(m == 0), rng):.2f} m")
    for s in np.arange(0, .3, .01):
        if marca(localizar(False, n=4000)if s == 0 else ref, 39.9, np.random.default_rng(2), s) > .5: print(f"com GNSS, a bola pode rolar até {s-.01:.2f} m (desvio-padrão por eixo)"); break
        if s == 0: ref = localizar(False, n=4000)
    # figura
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    from matplotlib.patches import Rectangle
    plt.rcParams.update({"font.family": "Arial", "font.size": 10, "text.color": "#191919"})
    AZ, LA, AQ, CI = "#257de0", "#f47230", "#00b894", "#666666"; vg = lambda t: t.replace(".", ",")
    fig, ax = plt.subplots(1, 3, figsize=(9.4, 3.4), gridspec_kw=dict(width_ratios=(1, 1.15, 1.15)))
    a = ax[0]; a.set_aspect("equal"); a.axis("off"); a.set_title("a) Rodar no lugar", loc="left", fontweight="bold", fontsize=11)
    a.add_patch(Rectangle((-.45, -.26), .9, .52, fc="#e9eef2", ec="#191919"))
    for x in (-E / 2, E / 2):
        for y in (-1, 1):
            a.add_patch(Rectangle((x - .2, y * B / 2 - .06), .4, .12, fc="white", ec="#191919"))
            a.annotate("", (x - y * .3, y * .47), (x, y * .47), arrowprops=dict(arrowstyle="-|>", color=AZ, lw=2))
            a.annotate("", (x, y * B / 2 + np.sign(x) * .28), (x, y * B / 2), arrowprops=dict(arrowstyle="-|>", color=LA, lw=2))
    a.plot(0, 0, "o", color="#191919"); a.text(0, .06, "centro", ha="center", fontsize=9)
    a.text(0, -.86, "azul: a roda empurra\nlaranja: a roda é arrastada de lado", ha="center", fontsize=9); a.set_xlim(-.8, .8); a.set_ylim(-.9, .75)
    a = ax[1]; a.set_title("b) Voltar à linha da cerca", loc="left", fontweight="bold", fontsize=11)
    for (c, l), cor, tr in zip(linhas.items(), (LA, AZ, AQ), ("--", "-", ":")): a.plot(l[:, 0], l[:, 1], color=cor, ls=tr, lw=2, label=vg(f"{c:.1f}") + (" (prevista)" if c == CHI else ""))
    a.axhline(0, color=CI, lw=.8); a.set_xlabel("distância andada (m)"); a.set_ylabel("distância à linha (m)"); a.legend(frameon=False, fontsize=9, title="derrapagem real", title_fontsize=9)
    a = ax[2]; a.set_title("c) Debaixo das oliveiras, sem GNSS", loc="left", fontweight="bold", fontsize=11)
    xs = (np.arange(len(casos["só odometria e IMU"])) + 1) * V * .2
    for (k, er), cor, tr in zip(casos.items(), (LA, AZ), ("--", "-")): a.plot(xs, p95(er[:, :, 0], er[:, :, 1]), color=cor, ls=tr, lw=2, label=k)
    a.axvspan(40, 80, color="#e9eef2", zorder=0); a.axhline(.5, color=CI, lw=.8, ls=":"); a.text(21, .52, "R8: 0,5 m", fontsize=9, color=CI); a.text(60, 2.45, "sem GNSS", ha="center", fontsize=9, color=CI)
    a.set_xlim(20, 100); a.set_ylim(0, 3.2); a.set_xlabel("posição ao longo da cerca (m)"); a.set_ylabel("erro de posição, percentil 95 (m)"); a.legend(frameon=False, fontsize=9, loc="upper right")
    from matplotlib.ticker import FuncFormatter
    for a in ax[1:]: a.spines[["top", "right"]].set_visible(False); a.yaxis.set_major_formatter(FuncFormatter(lambda v, _: vg(f"{v:.2g}" if abs(v) > 1e-9 else "0")))
    fig.tight_layout(); fig.savefig(os.path.join(os.path.dirname(os.path.abspath(__file__)), "movimento.png"), dpi=220)
