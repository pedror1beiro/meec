"""Contas rápidas das três opções de esboço e da versão escolhida ("v1"). Correr: python contas_opcoes.py
Todas as massas, alturas e potências são SUPOSIÇÕES de partida, para trocar por valores de catálogo."""
from math import asin, atan, cos, degrees, pi, radians, sin, sqrt, tan

G, CRR, REND, V = 9.81, 0.10, 0.60, 0.5    # m/s2, rolamento, rendimento, m/s
ATRITO, SUBIDA = 0.6, 15                   # pneu-solo, graus
WH_KG, UTIL = 120, 0.80                    # bateria: Wh/kg, fração usada
CABRA, CG_CABRA = 50, 0.45                 # kg, altura do CG da cabra acima das patas (m)
AREA, HORAS, DURACAO, PASSO, DOSE = 80000, 8, 5, 4, 5   # m2, h, h, m, g
PERIM = 4 * sqrt(AREA)
D_RODA = 0.40

# medidas em m; via = distância entre centros das rodas; topo = onde uma cabra poria as patas
# pecas: nome -> (massa kg, altura do centro m)
OPCOES = {
    1: dict(nome="Tartaruga que carimba", L=1.05, W=0.75, H=0.70, eixos=0.60, larg=0.12, livre=0.20,
            topo=0.70, wh=600, p_elec=40, pecas={
        "chassis": (12, .30), "motores": (10, .22), "rodas": (10, .20), "carimbos": (3, .22),
        "depósitos e 3 kg de cheiro": (5, .44), "carapaça": (6, .52), "eletrónica e sensores": (4, .40)}, h_bat=.26),
    2: dict(nome="Lançador", L=1.20, W=0.80, H=1.25, eixos=0.65, larg=0.10, livre=0.22,
            topo=0.60, wh=800, p_elec=60, pecas={
        "chassis": (13, .44), "motores": (10, .20), "rodas": (10, .20), "direção das 4 rodas": (6, .42),
        "torre de lançamento": (6, .78), "depósitos e 3 kg de cheiro": (5, .51), "mastro e sensores": (4, .95),
        "eletrónica": (3, .50), "coberturas e para-choques": (4, .48)}, h_bat=.32),
    3: dict(nome="Põe e recolhe", L=1.30, W=0.75, H=0.95, eixos=0.80, larg=0.12, livre=0.20,
            topo=0.71, wh=700, p_elec=50, pecas={
        "dois meios chassis": (16, .32), "articulação": (4, .30), "motores": (10, .20), "rodas": (10, .20),
        "carrossel": (4, .46), "60 cápsulas": (2.4, .48), "elevador e íman": (4, .40), "eletrónica": (4, .42),
        "mastro e sensores": (3, .80), "coberturas": (4, .50)}, h_bat=.32),
    "v1": dict(nome="Lançador com carapaça", L=1.25, W=0.80, H=1.25, eixos=0.70, larg=0.12, livre=0.22,
               topo=0.62, wh=1000, p_elec=60, km=7.1, pecas={
        "chassis": (12, .32), "motores": (10, .22), "rodas": (10, .20), "torre de lançamento": (6, .80),
        "depósitos e 2,5 kg de cheiro": (4.5, .42), "mastro e sensores": (4, .95), "eletrónica": (3, .40),
        "carapaça": (6, .48), "para-choques": (1.5, .36)}, h_bat=.30),
}


def contas(o):
    p = dict(o["pecas"]); p["bateria"] = (o["wh"] / WH_KG, o["h_bat"])
    m = sum(a for a, _ in p.values()); h = sum(a * b for a, b in p.values()) / m
    via = o["W"] - o["larg"]
    a = radians(SUBIDA)
    F = m * G * (sin(a) + CRR * cos(a))
    hc = (m * h + CABRA * (o["topo"] + CG_CABRA)) / (m + CABRA)
    # energia por metro: metade a subir 5 graus, metade contada como plano (descida sem recuperar energia)
    jm = m * G * (CRR + 0.5 * sin(radians(5))) / REND
    dist = o.get("km", PERIM * 2 / 1000) * 1000      # v1: distância média da simulação; opções: 2 voltas
    e_mov, e_ele = jm * dist / 3600, o["p_elec"] * HORAS
    return dict(massa=m, cg=h, via=via, tomba_lado=degrees(atan(via / 2 / h)),
                tomba_frente=degrees(atan(o["eixos"] / 2 / h)), tomba_cabra=degrees(atan(via / 2 / hc)),
                z_escorrega=via / 2 / ATRITO, F_escorrega=ATRITO * m * G,
                P_plano=m * G * CRR * V / REND, P_subida=F * V / REND, binario=F * D_RODA / 2 / 4,
                E_mov=e_mov, E_ele=e_ele, E_total=e_mov + e_ele, E_util=o["wh"] * UTIL,
                h_andar=o["wh"] * UTIL / (jm * V + o["p_elec"]))


def atrito_degrau(hd, eixos, cg, tras):
    """Atrito mínimo e força na roda (em m.g) para subir um degrau hd, muito devagar, com 4 rodas a puxar.
    tras=False: rodas da frente no degrau; tras=True: frente já em cima, rodas de trás no degrau."""
    r = D_RODA / 2
    c = (r - hd) / r; s = sqrt(1 - c * c)
    lo, hi = 0, 5
    for _ in range(60):
        u = (lo + hi) / 2
        vert, trava = c + u * s, s - u * c          # por unidade de força normal no degrau
        if tras:
            b = asin(hd / eixos)
            n1 = (eixos * cos(b) / 2 + (cg - r) * sin(b)) / (eixos * cos(b) - r * s) / vert
        else:
            n1 = (eixos / 2) / (vert * (eixos + r * s) + trava * hd)
        n2 = 1 - n1 * vert
        if n2 >= 0 and u * n2 >= n1 * trava: hi = u
        else: lo = u
    return hi, hi * n1


def degrau_max(eixos, cg):
    h = 0.0
    while max(atrito_degrau(h + .001, eixos, cg, t)[0] for t in (False, True)) <= ATRITO: h += .001
    return h


def binario_rodar(m, eixos, via):
    """Rodar no lugar como um tanque: Nm por roda (pneus a escorregar de lado, mais rolamento)."""
    return m * G / 4 * (ATRITO * sin(atan(eixos / via)) + CRR) * D_RODA / 2


def velocidade(x, h=0.90):
    """velocidade para lançar a 45 graus, da altura h, até x (sem resistência do ar)"""
    return sqrt(G * x * x / (x + h))


def alcance(v, h=0.90):
    c = v / sqrt(2)
    return c * (c + sqrt(c * c + 2 * G * h)) / G


if __name__ == "__main__":
    n = PERIM / PASSO
    print(f"Perímetro {PERIM:.0f} m; {n:.0f} marcas a cada {PASSO} m; {n*DOSE/1000:.2f} kg por volta; "
          f"{HORAS} h = 2 voltas = {2*n*DOSE/1000:.2f} kg; volta sem parar {PERIM/V/60:.0f} min")
    for k, o in OPCOES.items():
        print(f"\nOpção {k}: {o['nome']}")
        for a, b in contas(o).items():
            print(f"  {a:13s} {b:7.2f}")
    print("\nDegrau máximo com atrito 0,6 (na opção 3 é só aproximado: ignora a articulação)")
    for k, o in OPCOES.items():
        c = contas(o); h = degrau_max(o["eixos"], c["cg"])
        u, f = atrito_degrau(h, o["eixos"], c["cg"], True)
        print(f"  {k}: {h:.3f} m, {f*c['massa']*G*D_RODA/2/2:.0f} Nm por roda; "
              f"para 0,10 m era preciso atrito {atrito_degrau(.10, o['eixos'], c['cg'], True)[0]:.2f}; "
              f"rodar no lugar {binario_rodar(c['massa'], o['eixos'], c['via']):.0f} Nm por roda (só opção 1 e v1)")
    print("\nOpção 1: perímetro da roda", round(pi * D_RODA, 2), "m;",
          [(i, round(i * pi * D_RODA, 2), round(PERIM / (i * pi * D_RODA))) for i in (1, 2, 3)], "(voltas, passo, marcas)")
    print("\nOpção 2: lançamento a 45 graus")
    for x in (2, 4, 6):
        v = velocidade(x)
        print(f"  {x} m: {v:.1f} m/s, {0.5*DOSE/1000*v*v:.2f} J, erro com +5% de velocidade {alcance(v*1.05)-x:.2f} m, "
              f"erro lateral com 2 graus {x*tan(radians(2)):.2f} m")
    print("  esfera de 5 g a 1,8 g/cm3: diâmetro", round((6 * DOSE / 1.8 / pi) ** (1 / 3) * 10, 1), "mm")
    f = 200; c = f / PASSO + 1
    por, tirar, ir = f / V + c * 10, f / V + c * 15, 300 / V
    print(f"\nOpção 3: frente de {f} m = {c:.0f} cápsulas; pôr {por/60:.0f} min; mudar de sítio (recolher, andar 300 m, pôr) "
          f"{(por+tirar+ir)/60:.0f} min; raio de viragem {0.4/tan(radians(17.5)):.2f} m; "
          f"60 cápsulas cobrem {59*PASSO} m")
