"""Pastor Químico: simulação mínima, vista de cima.

    python pastor_sim.py            compara as estratégias; escreve resultados.csv e as figuras
    python pastor_sim.py --suposicoes  muda as suposições; escreve resultados_suposicoes.csv
    python pastor_sim.py --brinco   compara com e sem brincos e escreve resultados_brinco.csv
    python pastor_sim.py --teimosas vigiar as cabras teimosas; escreve resultados_teimosas.csv
    python pastor_sim.py --teste    verificações rápidas do modelo

A cerca é a linha de um quadrado de 8 ha, dividida em troços de cerca de 4 m, com uma marca possível por troço.
O modelo das cabras é inventado: serve para comparar estratégias, não para prever fugas reais.
"""
import csv, os, sys
from dataclasses import dataclass, replace
from math import hypot, sqrt
from multiprocessing import Pool
import numpy as np

LADO = sqrt(80000); PERIM = 4 * LADO; N = round(PERIM / 4); PASSO = PERIM / N
DT, HORAS, CABRAS, V = 4.0, 8, 40, 0.5      # s, h, cabras, m/s do robô
POR_FORA, ALCANCE_TIRO, DOSE = 4.0, 5.0, 5  # m fora da linha, m, g por marca
DIST_CABRAS = 5.0                           # m que o robô tenta manter das cabras
REPETICOES = 40


@dataclass(frozen=True)
class Caso:
    nome: str
    completa: bool = False      # cerca toda, ou só onde as cabras se aproximam
    alternar: bool = True       # marcas vizinhas com cheiros diferentes
    base: bool = True           # enquanto não há urgências, completa uma cerca base (uma marca por troço)
    por_dentro: bool = True     # pode atravessar o campo para encurtar caminho
    v_ronda: float = 0.25       # m/s na ronda, quando não há nada para marcar
    procura_dentro: bool = False  # procura as cabras pelo meio do campo, em vez de fazer a ronda
    visao: float = 40           # m a que a câmara reconhece uma cabra; inf = sabe sempre onde estão todas
    aviso: float = 40           # m: marca quando há uma cabra a esta distância do troço
    duracao: float = 5          # h até a marca perder metade da força
    habito: float = 0.10        # perda de efeito por exposição a esse cheiro
    regra_2m: bool = True       # não lança com uma cabra a menos de 2 m do alvo
    parar: float = 4            # s parado em cada tiro (múltiplo de DT)
    renovar: float = 0          # h até renovar uma marca; 0 = 80% da duração
    forca: float = 0.95         # probabilidade de uma marca nova travar uma cabra

    brinco: bool = False        # lê o brinco, aprende que cheiro trava cada cabra e escolhe por isso
    leitura: float = 20         # m a que consegue ler o brinco
    troca: bool = True          # pode trocar uma marca com mais de 30 min por um cheiro que promete 20 pontos mais
    feitios: bool = False       # cada cabra habitua-se a cada cheiro a um ritmo próprio, com a mesma média
    teimosas: int = 0           # cabras que tentam sempre sair, no ponto da cerca mais próximo do pasto
    v_vigia: float = 0.2        # m/s a acompanhar a cabra vigiada, quando não há nada para marcar
    vigia: str = ""             # quem o robô acompanha: "" = meio do rebanho que viu; "perto" = a mais próxima da cerca
                                # (sem brinco); "brinco" = a que mais vezes foi vista junto à cerca, lembrada 1 h


def ponto(s, fora=0.0):
    """posição no perímetro -> (x, y); fora = distância para o lado de fora"""
    s %= PERIM; k = min(3, int(s // LADO)); u = s - k * LADO
    return ((u, -fora), (LADO + fora, u), (LADO - u, LADO + fora), (-fora, LADO - u))[k]


def perimetro(x, y):
    """posição do ponto da cerca mais próximo de (x, y)"""
    d = (y, LADO - x, LADO - y, x); k = d.index(min(d))
    u = min(LADO, max(0.0, (x, y, LADO - x, LADO - y)[k]))
    return k * LADO + u


CENTROS = np.array([ponto((i + .5) * PASSO) for i in range(N)])


def dist_segmento(p, a, b):
    ab = b - a; t = np.clip(((p - a) @ ab) / max(ab @ ab, 1e-9), 0, 1)
    return np.sqrt(((p - a - t[:, None] * ab) ** 2).sum(1)).min()


def simular(c, semente, filme=None):
    # as cabras usam um gerador próprio, para todos os casos partirem do mesmo comportamento
    rg, rb = np.random.default_rng([semente, 1]), np.random.default_rng([semente, 2])
    pos = np.full((CABRAS, 2), LADO / 2) + rg.normal(0, 10, (CABRAS, 2))
    desvio = rg.normal(0, 12, (CABRAS, 2))
    recuo = np.zeros(CABRAS)                          # até quando cada cabra foge da linha (s)
    expo = np.zeros((CABRAS, 2))                      # exposições por cheiro
    habito = np.full((CABRAS, 2), c.habito)
    if c.feitios: habito = np.minimum(np.random.default_rng([semente, 3]).exponential(c.habito, (CABRAS, 2)), 0.6)
    crenca = np.full((CABRAS, 2), 0.95); lida = np.zeros(CABRAS, bool)       # o que o robô acha que trava cada cabra
    melhor = np.arange(N) % 2 if c.alternar else np.zeros(N, int); trocar = np.zeros(N, bool); normal = melhor.copy()
    vistas = np.zeros(CABRAS); na_linha = np.zeros(CABRAS); foco = None; memoria = np.full(CABRAS, 1200.0)
    t_marca = np.full(N, -np.inf); tipo = np.zeros(N, int)
    s = 0.0; atravessa = None; alvo = None; procura = False;
    rob = np.array(ponto(s, POR_FORA)); est = np.full((CABRAS, 2), np.nan); visto = np.full(CABRAS, -np.inf)
    a_ver = 0; pausa = 0.0
    r = dict(tentativas=0, sem_marca=0, ignorou=0, marcas=0, trocas=0, pass_teimosas=0, velhas=0, adiados=0, dist=0.0, perto=0.0, travessias=0, falha=0.0)
    renovar = (c.renovar or 0.8 * c.duracao) * 3600; raras = 0
    for i in range(int(HORAS * 3600 / DT)):
        t = i * DT
        # --- cabras: o rebanho procura pasto num ponto, que às vezes fica fora da cerca
        if i % 675 == 0: pasto = rg.uniform(-20, LADO + 20, 2)              # muda a cada 45 min
        desvio += -desvio * DT / 1800 + rg.normal(0, 12 * sqrt(2 * DT / 1800), (CABRAS, 2))
        foge = recuo > t
        quer = pasto + desvio
        if c.teimosas: quer[:c.teimosas] = np.array(ponto(perimetro(*pasto), 10)) + desvio[:c.teimosas] / 2
        ir = np.where(foge[:, None], LADO / 2, quer) - pos
        d = np.sqrt((ir ** 2).sum(1)) + 1e-9
        novo = pos + ir * (np.minimum(d, np.where(foge, 0.5, 0.2) * DT) / d)[:, None]
        for g in np.flatnonzero(((novo < 0) | (novo > LADO)).any(1)):
            k = min(N - 1, int(perimetro(*pos[g]) / PASSO)); r["tentativas"] += 1
            idade = t - t_marca[k]
            if np.isinf(idade): r["sem_marca"] += 1; passa = True
            else:
                q = tipo[k]; r["velhas"] += idade > c.duracao * 3600
                p = c.forca * 0.5 ** (idade / 3600 / c.duracao) * (1 - habito[g, q]) ** expo[g, q]
                expo[g, q] += 1; passa = rb.random() >= p; r["ignorou"] += passa
                if c.brinco and lida[g] and hypot(*(pos[g] - rob)) < c.leitura: crenca[g, q] += 0.3 * ((not passa) - crenca[g, q])
            r["pass_teimosas"] += int(passa and g < c.teimosas)
            if passa: novo[g] = LADO / 2                                    # alguém a traz de volta ao centro
            else: novo[g] = pos[g]; recuo[g] = t + 300
        pos = novo
        # --- o que o robô vê
        if i % 3 == 0:                                                      # a cada 12 s: uma cabra anda 2,4 m a pastar
            dx = CENTROS[:, :1] - pos[:, 0]; dy = CENTROS[:, 1:] - pos[:, 1]
            real = dc = np.sqrt((dx * dx + dy * dy).min(1))
            # memória do robô: onde viu cada cabra
            ve = np.sqrt(((pos - rob) ** 2).sum(1)) < c.visao
            vazio = np.sqrt(((est - rob) ** 2).sum(1)) < 0.9 * c.visao      # olhou e já lá não está
            est[vazio | (t - visto > memoria)] = np.nan; est[ve] = pos[ve]; visto[ve] = t; a_ver += ve.any()
            ok = np.isfinite(est[:, 0]); dc = np.full(N, np.inf)
            if ok.any():
                dx = CENTROS[:, :1] - est[ok, 0]; dy = CENTROS[:, 1:] - est[ok, 1]
                dist2 = dx * dx + dy * dy; dc = np.sqrt(dist2.min(1))
            if c.brinco:
                lida = ok & (lida | (np.sqrt(((pos - rob) ** 2).sum(1)) < c.leitura))
                melhor = normal.copy(); trocar[:] = False
                if lida.any():                                              # pesa mais a opinião das cabras mais próximas
                    dl = np.sqrt(dist2[:, lida[ok]]); w = np.exp(-dl / 10) * (dl < c.aviso); soma = w.sum(1)
                    ha = soma > 1e-9; nota = (w @ crenca[lida]) / np.maximum(soma, 1e-9)[:, None]
                    dif = nota[:, 1] - nota[:, 0]; melhor[ha & (dif > .01)] = 1; melhor[ha & (dif < -.01)] = 0
                    trocar = c.troca & ha & (np.abs(dif) > .2) & (melhor != tipo) & (t - t_marca > 1800) & np.isfinite(t_marca)
            if c.vigia:
                foco = None
                borda = np.minimum(est, LADO - est).min(1)                  # distância à cerca de cada cabra lembrada
                if c.vigia == "brinco":
                    lida = ok & (lida | (np.sqrt(((pos - rob) ** 2).sum(1)) < c.leitura))
                    vistas += lida & ve; na_linha += lida & ve & (borda < 10)
                    teima = (na_linha + 1) / (vistas + 20)                  # começa baixa: poucas observações não chegam
                    memoria = np.where(lida & (teima > 2 * np.median(teima)), 3600.0, 1200.0)
                    if lida.any(): foco = est[np.where(lida, teima, -1).argmax()]
                if foco is None and ok.any(): foco = est[np.where(ok, borda, np.inf).argmin()]
        # --- que troços precisam de marca
        velha = t - t_marca > renovar
        urgente = velha if c.completa else (velha | trocar) & (dc < c.aviso)
        if foco is not None:                                                # marcas mais frescas em frente à cabra vigiada
            urgente |= (t - t_marca > 0.3 * c.duracao * 3600) & (np.abs(CENTROS - foco).max(1) < 15)
        falta = urgente | np.isinf(t_marca) if c.base else urgente          # o que se marca ao passar
        # --- robô
        if atravessa is not None and procura and urgente.any():               # encontrou-as: larga a procura e vai marcar
            k = np.where(urgente, dc + np.sqrt(((CENTROS - rob) ** 2).sum(1)), np.inf).argmin()
            alvo = (k + .5) * PASSO; procura = False; atravessa = (rob.copy(), np.array(ponto(alvo, POR_FORA)), 0.0, 0.0)
        if pausa > 0: pausa -= DT
        elif atravessa is not None:
            a, b, feito, espera = atravessa
            tam = max(hypot(*(b - a)), 1e-6); rob = a + (b - a) * feito / tam
            m = np.sqrt(((pos - rob) ** 2).sum(1)).min()
            if m < DIST_CABRAS: r["perto"] += DT
            if m < DIST_CABRAS and espera < 120: atravessa = (a, b, feito, espera + DT)
            else:
                feito += V * DT; r["dist"] += V * DT
                atravessa = (a, b, feito, espera)
                if feito >= tam: s = alvo; atravessa = None
        else:
            pode = dc >= 2 if c.regra_2m else np.ones(N, bool)              # não escolhe um alvo com uma cabra em cima
            cand = np.flatnonzero(urgente & pode); procura = False; vel = V
            if len(cand):
                sc = (cand + .5) * PASSO; frente = (sc - s) % PERIM
                if c.completa: alvo = sc[frente.argmin()]
                else: alvo = sc[(np.minimum(frente, PERIM - frente) + dc[cand]).argmin()]
            elif c.completa: alvo = s
            elif c.base and (falta & pode).any(): sc = (np.flatnonzero(falta & pode) + .5) * PASSO; f = (sc - s) % PERIM; alvo = sc[np.minimum(f, PERIM - f).argmin()]
            elif foco is not None: alvo = perimetro(*foco); vel = c.v_vigia
            elif np.isfinite(est[:, 0]).any(): alvo = perimetro(*np.nanmean(est, 0))
            else:                                                           # não vê nenhuma: ronda, ou procura pelo meio
                vel = c.v_ronda; procura = c.procura_dentro; alvo = (s + (PERIM / 2 + 70 if procura else 50)) % PERIM
            df = (alvo - s) % PERIM; volta = df - PERIM if df > PERIM / 2 and not c.completa else df
            if c.por_dentro and abs(volta) > 60:
                a, b = np.array(ponto(s, POR_FORA)), np.array(ponto(alvo, POR_FORA))
                if hypot(*(b - a)) < 0.8 * abs(volta) and dist_segmento(pos, a, b) > DIST_CABRAS:
                    atravessa = (a, b, 0.0, 0.0); r["travessias"] += 1
            if atravessa is None:
                anda = max(-vel * DT, min(vel * DT, volta)); s = (s + anda) % PERIM; r["dist"] += abs(anda)
                rob = np.array(ponto(s, POR_FORA))
                k = int(s / PASSO) % N                                      # um tiro por passo, para o troço em frente
                cabra = c.regra_2m and falta[k] and np.sqrt(((pos - CENTROS[k]) ** 2).sum(1)).min() < 2
                r["adiados"] += bool(cabra)
                if falta[k] and not cabra and hypot(*(CENTROS[k] - rob)) <= ALCANCE_TIRO:
                    r["trocas"] += bool(trocar[k]); trocar[k] = False
                    t_marca[k] = t; tipo[k] = melhor[k]; r["marcas"] += 1; pausa = c.parar
        # --- maior falha na cerca, junto às cabras (média do máximo de cada minuto)
        if i % 15 == 0:
            aberto = np.isinf(t - t_marca) & (real < 20); raras += 1
            maior = corrida = 0
            for x in aberto: corrida = corrida + 1 if x else 0; maior = max(maior, corrida)
            r["falha"] += maior * PASSO
        if filme is not None and t in filme: filme[t] = (pos.copy(), t_marca.copy(), tipo.copy(), np.array(rob), r["marcas"])
    r["falha"] /= raras
    r["a_ver_pct"] = 100 * a_ver / (i // 3 + 1)
    r["velhas_pct"] = 100 * r["velhas"] / max(1, r["tentativas"])
    r["passagens"] = r["sem_marca"] + r["ignorou"]
    r["cheiro_kg"] = r["marcas"] * DOSE / 1000; r["dist_km"] = r["dist"] / 1000; r["perto_min"] = r["perto"] / 60
    return r


BASE = Caso("Ronda e reforço, 2 cheiros")
VISTAS = Caso("Só onde vê cabras, 2 cheiros", base=False, v_ronda=0.5)
FINAL = replace(BASE, nome="Ronda e vigia, 2 cheiros", vigia="perto")       # comportamento escolhido
COMPLETA = Caso("Cerca completa", completa=True, base=False, por_dentro=False)
SEM_CHEIRO = replace(COMPLETA, nome="Sem cheiro", completa=False, visao=0, v_ronda=0)
POUCO = replace(COMPLETA, nome="Cerca completa, renova tarde", renovar=7.7)   # renova tarde, para gastar o mesmo
ESTRATEGIAS = [SEM_CHEIRO, POUCO, FINAL, COMPLETA, VISTAS, BASE,
               replace(FINAL, nome="Ronda e vigia, sem a regra dos 2 m", regra_2m=False),
               replace(FINAL, nome="Ronda e vigia, lança a andar", parar=0)]    # as quatro primeiras vão para a figura
SUPOSICOES = [FINAL, replace(FINAL, nome="Ronda e vigia, 1 cheiro", alternar=False),
              replace(FINAL, nome="Só por fora", por_dentro=False), VISTAS,
              replace(VISTAS, nome="Só onde vê, procura pelo meio", procura_dentro=True),
              replace(VISTAS, nome="Só onde é preciso, sabe sempre", visao=np.inf),
              replace(FINAL, nome="Vê 20 m", visao=20), replace(FINAL, nome="Vê 80 m", visao=80),
              replace(FINAL, nome="Sem habituação", habito=0), replace(FINAL, nome="Habituação 30%", habito=.3),
              replace(FINAL, nome="Marca dura 1 h", duracao=1)]
FEITIOS = replace(BASE, nome="Com feitios: sem brinco", feitios=True)
BRINCO = [replace(BASE, nome="Iguais: sem brinco"), replace(BASE, nome="Iguais: com brinco", brinco=True), FEITIOS,
          replace(FEITIOS, nome="Com feitios: com brinco", brinco=True),
          replace(FEITIOS, nome="Com feitios: brinco, sem trocar", brinco=True, troca=False),
          replace(FEITIOS, nome="Com feitios: brinco lido a 40 m", brinco=True, leitura=40),
          replace(FEITIOS, nome="Com feitios: brinco lido a 10 m", brinco=True, leitura=10)]
def _teimosas():
    for n in (5, 2, 0):
        c = replace(BASE, nome=f"{n} teimosas: ronda e reforço", teimosas=n)
        yield c
        yield replace(c, nome=f"{n} teimosas: segue a mais perto", vigia="perto", v_vigia=0.5)
        yield replace(c, nome=f"{n} teimosas: brinco", vigia="brinco", v_vigia=0.5)


TEIMOSAS = [replace(c, regra_2m=False, parar=0) for c in _teimosas()]                    # testes feitos antes da regra dos 2 m e da paragem
BRINCO = [replace(c, regra_2m=False, parar=0) for c in BRINCO]
COLUNAS = ["tentativas", "passagens", "sem_marca", "ignorou", "falha", "cheiro_kg", "dist_km", "travessias", "perto_min", "a_ver_pct", "trocas", "pass_teimosas", "velhas_pct", "adiados"]


def tarefa(a): return simular(*a)


def testes():
    for s in np.linspace(0, PERIM - 1e-6, 50): assert abs(perimetro(*ponto(s)) - s) < 1e-6 or s % LADO < 1e-6
    assert abs(N * PASSO - PERIM) < 1e-9
    perfeito = simular(replace(BASE, habito=0, forca=1, duracao=1e9, completa=True, base=False, por_dentro=False), 1)
    assert perfeito["ignorou"] == 0 and perfeito["marcas"] == N, perfeito
    nulo = simular(replace(BASE, forca=0), 1); assert nulo["passagens"] == nulo["tentativas"]
    assert simular(BASE, 3) == simular(BASE, 3)
    assert simular(replace(BASE, por_dentro=False), 1)["travessias"] == 0
    assert simular(replace(BASE, visao=np.inf), 4)["a_ver_pct"] == 100 and simular(replace(BASE, visao=0), 4)["a_ver_pct"] == 0
    x, y = simular(replace(BASE, brinco=True, leitura=0), 5), simular(BASE, 5); assert x == y, (x, y)   # sem ler, não muda nada
    cego = simular(replace(BASE, visao=0), 4); assert cego["marcas"] == N, cego     # sem ver, só põe a cerca base
    assert any(simular(FINAL, s)["adiados"] for s in (3, 4, 5)) and simular(replace(FINAL, regra_2m=False), 3)["adiados"] == 0
    nada = simular(SEM_CHEIRO, 2); assert nada["marcas"] == 0 and nada["passagens"] == nada["tentativas"] and nada["dist"] <= V * HORAS * 3600
    for c in ESTRATEGIAS: assert simular(c, 2)["dist"] <= V * HORAS * 3600 + 1
    print("testes ok")


def correr(casos, ficheiro, n, inicio=0):
    with Pool(max(1, min(12, (os.cpu_count() or 4) - 4))) as p:
        res = p.map(tarefa, [(c, i) for c in casos for i in range(inicio, inicio + n)], chunksize=4)
    aqui = os.path.dirname(os.path.abspath(__file__)); tab = {}
    with open(os.path.join(aqui, ficheiro), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f); w.writerow(["caso"] + [k + x for k in COLUNAS for x in ("", "_ic95")])
        for j, c in enumerate(casos):
            m = np.array([[r[k] for k in COLUNAS] for r in res[j * n:(j + 1) * n]], float)
            tab[c.nome] = m; ic = 1.96 * m.std(0, ddof=1) / sqrt(n)
            w.writerow([c.nome] + [f"{v:.2f}" for z in zip(m.mean(0), ic) for v in z])
            print(f"{c.nome:32s}" + " ".join(f"{k}={a:.1f}±{b:.1f}" for k, a, b in zip(COLUNAS, m.mean(0), ic)))
    return tab, aqui


def comparar(tab, pares):
    for a, b in pares:
        d = tab[b] - tab[a]
        for q in (1, 5, 6): print(f"  [{b}] menos [{a}] {COLUNAS[q]}: {d[:, q].mean():.2f} ± {1.96*d[:, q].std(ddof=1)/sqrt(len(d)):.2f}")


def main_brinco():
    tab, _ = correr(BRINCO, "resultados_brinco.csv", 2 * REPETICOES)
    comparar(tab, [("Iguais: sem brinco", "Iguais: com brinco")] + [(FEITIOS.nome, c.nome) for c in BRINCO[3:]])


def main_teimosas():
    tab, _ = correr(TEIMOSAS, "resultados_teimosas.csv", 60)
    comparar(tab, [(TEIMOSAS[i + a].nome, TEIMOSAS[i + b].nome) for i in (0, 3, 6) for a, b in ((0, 1), (0, 2), (1, 2))])


def main_suposicoes():
    tab, _ = correr(SUPOSICOES, "resultados_suposicoes.csv", REPETICOES)
    comparar(tab, [(FINAL.nome, c.nome) for c in SUPOSICOES[1:]] + [(VISTAS.nome, "Só onde vê, procura pelo meio")])


def main():
    tab, aqui = correr(ESTRATEGIAS, "resultados.csv", 120, 1000)                # dias diferentes dos usados para afinar
    comparar(tab, [(c.nome, FINAL.nome) for c in ESTRATEGIAS if c is not FINAL])
    b = tab[FINAL.nome]
    print("  Ronda e vigia, percentil 95 e pior dia:", {k: [round(float(f(b[:, COLUNAS.index(k)])), 2) for f in (lambda x: np.percentile(x, 95), np.max)] for k in ("cheiro_kg", "dist_km", "velhas_pct")})
    import figuras; figuras.desenhar(tab, aqui)


if __name__ == "__main__":
    (testes if "--teste" in sys.argv else main_brinco if "--brinco" in sys.argv else main_teimosas if "--teimosas" in sys.argv else main_suposicoes if "--suposicoes" in sys.argv else main)()
