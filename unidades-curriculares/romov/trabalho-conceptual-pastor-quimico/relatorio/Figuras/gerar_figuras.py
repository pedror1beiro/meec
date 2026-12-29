"""Figuras do relatório em PDF, com letra legível em A4. Precisa do Chrome.
Correr na pasta do trabalho: python relatorio/Figuras/gerar_figuras.py
O robô e o lançador saem dos SVG em docs/; os blocos e os estados são versões simplificadas dos de docs/arquitetura/."""
import os, re, subprocess, tempfile
AQUI = os.path.dirname(os.path.abspath(__file__)); DOCS = os.path.join(AQUI, "..", "..", "docs")
CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
AZ, VE, RX, AM, CZ, RS = "#cfdcf5", "#cfe8cf", "#dcd3ef", "#ffe3a3", "#e9eef2", "#f3c7bd"
DEFS = '<defs><marker id="s" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M0 0L10 5L0 10z" fill="#222" stroke="none"/></marker><marker id="r" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto"><path d="M0 0L10 5L0 10z" fill="#c0392b" stroke="none"/></marker></defs>'


def guardar(nome, corpo, x, y, w, h):
    svg = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{x} {y} {w} {h}" width="{w}px" height="{h}px" font-family="Arial, sans-serif" font-size="20" fill="none" stroke="#222" stroke-width="2">{corpo}</svg>'
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as t:
        f = os.path.join(t, "f.html")
        with open(f, "w", encoding="utf-8") as s: s.write(f'<meta charset="utf-8"><style>@page{{size:{w}px {h}px;margin:0}}body{{margin:0}}svg{{display:block}}</style>{svg}')
        subprocess.run([CHROME, "--headless=new", "--disable-gpu", f"--user-data-dir={os.path.join(t, 'p')}", "--no-pdf-header-footer", f"--print-to-pdf={os.path.join(AQUI, nome)}", "file:///" + f.replace("\\", "/")], check=True, capture_output=True, timeout=60)


def ler(*p):
    with open(os.path.join(DOCS, *p), encoding="utf-8") as f: t = f.read()
    return t[t.index(">") + 1:t.rindex("</svg>")]


def tx(x, y, t, z=20, b=False, an="middle"): return f'<text x="{x}" y="{y}" font-size="{z}" fill="#222" stroke="none" text-anchor="{an}"{" font-weight=" + chr(34) + "bold" + chr(34) if b else ""}>{t}</text>'
def cx(x, y, w, h, f, *ls): return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="7" fill="{f}"/>' + "".join(tx(x + w / 2, y + h / 2 + 7 - (len(ls) - 1) * 11 + 22 * i, l, 20 if i == 0 else 17, i == 0) for i, l in enumerate(ls))
def ar(p, m="s", ex=""): return f'<path d="M{p}" marker-end="url(#{m})" {ex}/>'
def ln(p): return f'<path d="M{p}"/>'


def robo():
    t = ler("esbocos", "esboco-v1.svg")
    t = "\n".join(l for l in t.split("\n") if not any(int(y) > 612 for y in re.findall(r'^<text x="[\d.]+" y="(\d+)', l)) and "M40 622" not in l)
    t = re.sub(r'(<circle [^>]*)r="12"( fill="#222"[^>]*/>)(<text [^>]*y=")([\d.]+)("[^>]*)font-size="14"', lambda m: f'{m[1]}r="17"{m[2]}{m[3]}{float(m[4]) + 2}{m[5]}font-size="21"', t)
    t = t.replace('font-size="14"', 'font-size="21"').replace('font-size="19"', 'font-size="25"')
    t = re.sub(r'font-size="21">0,22 m', 'font-size="16">0,22 m', t)
    guardar("robo.pdf", f'<g font-size="23">{t}</g>', 20, 74, 1380, 538)


def lancador():
    t = ler("lancador", "lancador.svg"); linhas = []
    for l in t.split("\n"):
        m = re.match(r'(?:<path[^>]*/>)?<(?:text|circle|path) [^>]*?(?:x|cx|d)="M?(\d+)', l)
        if m and int(m[1]) >= 700: continue
        if "Lançador de duas rodas" in l or "Percurso de uma bola" in l or "Desenho de princípio" in l: continue
        linhas.append(l)
    t = "\n".join(linhas).replace('r="13" fill="#222"', 'r="17" fill="#222"').replace('font-size="14"', 'font-size="22"')
    t = re.sub(r'<rect width="1400" height="780"[^>]*/>', "", t)
    guardar("lancador.pdf", t, 25, 60, 630, 680)


def blocos():
    s = [DEFS] + [tx(x, 20, t, 20, True) for x, t in ((85, "Sensores"), (290, "Perceção"), (515, "Decisão"), (740, "Controlo"), (925, "Atuadores"))]
    s += [cx(5, 35, 160, 44, AZ, "GNSS-RTK"), cx(5, 90, 160, 44, AZ, "IMU e rodas"), cx(5, 160, 160, 60, AZ, "Câmaras", "cor e térmica"), cx(5, 245, 160, 44, AZ, "LiDAR"), cx(5, 310, 160, 60, AZ, "Níveis", "bateria e cheiros"),
          cx(210, 50, 160, 64, VE, "Localização", "EKF"), cx(210, 158, 160, 64, VE, "Animais", "cabras, pessoas"), cx(210, 235, 160, 64, VE, "Obstáculos", "caminho da bola"),
          cx(425, 35, 180, 64, RX, "Mapa das marcas", "sítio, cheiro, idade"), cx(425, 140, 180, 64, RX, "Estados", "para onde vou?"), cx(425, 245, 180, 64, RX, "Posso lançar?", "4 condições"),
          cx(665, 140, 150, 64, CZ, "Seguir linha", "v e ω"), cx(665, 245, 150, 64, CZ, "Pontaria", "ângulo, rotação"), cx(860, 140, 130, 64, AM, "4 motores", "das rodas"), cx(860, 245, 130, 64, AM, "Lançador", "duas rodas")]
    s += [ln("165 57H188"), ln("165 112H188"), ln("188 57V112"), ar("188 82H208"), ar("165 190H208"), ar("165 267H208"), ln("186 267V205"), ar("186 205H208"),
          ar("370 67H423"), ln("395 67V160"), ar("395 160H423"), ln("370 190H408"), ln("408 190V267"), ar("408 190H423"), ar("408 267H423"), ar("370 287H423"), ln("165 340H396"), ln("396 340V178"), ar("396 178H423"),
          '<path d="M515 101V138" marker-start="url(#s)" marker-end="url(#s)"/>', ar("515 204V243"), ar("605 172H663"), ar("605 277H663"), tx(633, 268, "sim", 17), ar("815 172H858"), ar("815 277H858"),
          ar("925 309V345H740V311", ex='stroke-dasharray="6 5"'), tx(832, 367, "velocidade medida à saída", 17),
          f'<rect x="5" y="388" width="960" height="42" rx="7" fill="{RS}" stroke="#c0392b"/>', tx(485, 416, "Botão de emergência e para-choques: cortam motores e lançador sem passar pelo computador", 19),
          '<path d="M965 409H1008V172" stroke="#c0392b"/>', ar("1008 172H992", "r", 'stroke="#c0392b"'), ar("1008 277H992", "r", 'stroke="#c0392b"')]
    guardar("blocos.pdf", "".join(s), 0, 0, 1014, 435)


def estados():
    s = [DEFS, '<rect x="5" y="5" width="640" height="300" rx="12" fill="#fafafa"/>']
    q = [("1. Marca velha com cabra por perto?", "REFORÇO", "lança uma marca nova", VE), ("2. A cerca base tem falhas?", "CERCA BASE", "completa-a", AM), ("3. Vê ou lembra-se de cabras?", "VIGIA", "segue a mais próxima", AZ), ("Nenhuma das anteriores", "RONDA", "anda à procura", RX)]
    for i, (p, e, d, c) in enumerate(q):
        y = 18 + i * 72; s += [f'<rect x="18" y="{y}" width="350" height="50" rx="25" fill="#fff"/>', tx(193, y + 32, p, 19), cx(430, y - 3, 202, 56, c, e, d), ar(f"368 {y + 25}H428")]
        if i < 3: s += [tx(398, y + 18, "sim", 17), ar(f"193 {y + 50}V{y + 70}"), tx(222, y + 67, "não", 17)]
    s += [cx(790, 25, 205, 80, CZ, "REGRESSAR", "vai ao ponto", "de recolha"), cx(790, 200, 205, 80, RS, "PARADO", "rodas e lançador", "desligados"),
          ar("645 65H788"), tx(716, 55, "bateria, cheiro", 17), ar("645 222H788"), tx(716, 212, "toque, avaria", 17), ar("788 262H647"), tx(716, 284, "caminho livre", 17), ar("892 105V198"), tx(902, 158, "toque, avaria", 17, an="start")]
    guardar("estados.pdf", "".join(s), 0, 0, 1010, 310)


if __name__ == "__main__":
    for f in (robo, lancador, blocos, estados): f(); print(f.__name__)
