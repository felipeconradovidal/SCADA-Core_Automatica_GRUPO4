"""Gera index.html: simulador de relações da planta em HTML + CSS puro (sem JavaScript).

Como funciona sem JS
- Cada par (x, y) da relação é um checkbox da matriz. Os vértices de reserva são checkboxes;
  o equipamento selecionado e a correção exibida são grupos de rádio.
- O seletor :has() lê esses estados. Cada propriedade (reflexiva, simétrica, antissimétrica,
  transitiva, ordem parcial e total) vira uma lista de condições que este script escreve uma a uma.
- O botão "Restaurar" é um <button type="reset"> do próprio formulário.
- A contagem de pares usa contadores do CSS.

Uso: python gerar_simulador.py   (reescreve index.html ao lado deste arquivo)
"""
from __future__ import annotations

import html
import math
from pathlib import Path

AQUI = Path(__file__).resolve().parent

# ---------------------------------------------------------------- planta (aulas 11 e 18)
# (tag, nome, descrição, x, y, reserva)
VERTICES = [
    ("FN-101", "Funil de recepção", "Recebe o arroz; nível medido pelo LIT-101.", 100, 100, False),
    ("ALIM-101", "Calha vibratória", "Espalha o grão em camada única sobre a esteira.", 320, 100, False),
    ("EST-201", "Esteira principal", "Correia CV-201, velocidade medida pelo ST-201.", 540, 100, False),
    ("BAL-301", "Mesa de pesagem", "Pesagem dinâmica do fluxo (WT-301 / FT-301).", 760, 100, False),
    ("VIS-401", "Túnel de visão", "A câmera XS-401 classifica cada grão.", 980, 100, False),
    ("DIV-501", "Decisão lógica", "Recebe o veredito da câmera e comanda os ejetores.", 1200, 100, False),
    ("EJE-602", "Ejetor B", "O sopro da FY-602 desvia o grão comercial.", 1200, 250, False),
    ("EJE-603", "Ejetor C", "O sopro da FY-603 desvia o rejeito.", 900, 250, False),
    ("CALHA-602", "Calha de grãos B", "Duto inclinado do grão comercial.", 1200, 400, False),
    ("CALHA-603", "Calha de rejeito C", "Duto inclinado do rejeito.", 900, 400, False),
    ("CALHA-701", "Calha terminal A", "Descarga final da esteira: o grão nobre.", 600, 400, False),
    ("SILO-701", "Silo A, nobre", "Guarda o arroz tipo 1.", 600, 550, False),
    ("SILO-702", "Silo B, comercial", "Guarda o arroz tipo 2.", 1200, 550, False),
    ("SILO-703", "Silo C, descarte", "Quirera e impurezas para ração ou compostagem.", 900, 550, False),
    ("EMP-801", "Empacotadora", "Galpão B: embala o arroz tipo 1 que sai do SILO-701.", 600, 700, True),
    ("BIG-802", "Ensacadora de big bag", "Galpão B: big bags de 1 t com o arroz do SILO-702.", 1200, 700, True),
    ("CAC-803", "Caçamba de subprodutos", "Pátio: recebe o descarte do SILO-703.", 900, 700, True),
]
N = len(VERTICES)
IDX = range(1, N + 1)
TAG = {i: VERTICES[i - 1][0] for i in IDX}
NOME = {i: VERTICES[i - 1][1] for i in IDX}
RESERVA = {i for i in IDX if VERTICES[i - 1][5]}

# Fluxo de material da aula 11 (e1 a e13): o grão vai direto de x para y.
FLUXO = {(1, 2), (2, 3), (3, 4), (4, 5), (5, 6), (6, 7), (7, 9), (7, 8), (8, 10), (8, 11),
         (11, 12), (9, 13), (10, 14)}
# De onde cada reserva recebe o grão (só a dica do painel; nada é marcado sozinho).
DICA_RESERVA = {15: 12, 16: 13, 17: 14}

VB_W, VB_H = 1320, 800
PW, PH = 124, 42  # tamanho do nó, em unidades do desenho


def pos(i):
    v = VERTICES[i - 1]
    return v[3], v[4]


def pct(v, total):
    return f"{v / total * 100:.4f}%"


# ---------------------------------------------------------------- geometria das setas
def bez(p0, c, p2, t):
    return ((1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * c[0] + t * t * p2[0],
            (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * c[1] + t * t * p2[1])


def dentro(p, centro, folga):
    return abs(p[0] - centro[0]) <= PW / 2 + folga and abs(p[1] - centro[1]) <= PH / 2 + folga


def trecho(p0, c, p2, t0, t1):
    """O trecho [t0, t1] de uma Bézier quadrática, como outra quadrática."""
    q0, q2 = bez(p0, c, p2, t0), bez(p0, c, p2, t1)
    tx = 2 * ((1 - t0) * (c[0] - p0[0]) + t0 * (p2[0] - c[0]))
    ty = 2 * ((1 - t0) * (c[1] - p0[1]) + t0 * (p2[1] - c[1]))
    k = (t1 - t0) / 2
    return q0, (q0[0] + tx * k, q0[1] + ty * k), q2


def caminho_par(i, j):
    p0, p2 = pos(i), pos(j)
    dx, dy = p2[0] - p0[0], p2[1] - p0[1]
    d = math.hypot(dx, dy)
    nx, ny = -dy / d, dx / d  # normal à direita: ida e volta ficam em lados opostos
    k = min(max(0.17 * d, 30), 120)
    c = ((p0[0] + p2[0]) / 2 + nx * k, (p0[1] + p2[1]) / 2 + ny * k)
    t0 = 0.0
    while t0 < 0.5 and dentro(bez(p0, c, p2, t0), p0, 3):
        t0 += 0.002
    t1 = 1.0
    while t1 > 0.5 and dentro(bez(p0, c, p2, t1), p2, 4):
        t1 -= 0.002
    q0, q1, q2 = trecho(p0, c, p2, t0, t1)
    return f"M{q0[0]:.1f} {q0[1]:.1f}Q{q1[0]:.1f} {q1[1]:.1f} {q2[0]:.1f} {q2[1]:.1f}"


def caminho_laco(i):
    x, y = pos(i)
    t = y - PH / 2
    return f"M{x - 18:.1f} {t - 1:.1f}C{x - 46:.1f} {t - 60:.1f} {x + 46:.1f} {t - 60:.1f} {x + 19:.1f} {t - 5:.1f}"


# ---------------------------------------------------------------- condições lógicas
def a(i, j):
    return f":has(#a{i}_{j}:checked)"


def na(i, j):
    return f":not(:has(#a{i}_{j}:checked))"


def ativo(*vs):
    return "".join(f":has(#v{v}:checked)" for v in sorted(set(vs)) if v in RESERVA)


def violacoes():
    """Para cada propriedade: {célula marcada: [condições que a marcam]}."""
    r = {(i, i): [ativo(i) + na(i, i)] for i in IDX}
    s = {(j, i): [ativo(i, j) + a(i, j) + na(j, i)] for i in IDX for j in IDX if i != j}
    an = {}
    for i in IDX:
        for j in IDX:
            if i < j:
                c = ativo(i, j) + a(i, j) + a(j, i)
                an[(i, j)] = [c]
                an[(j, i)] = [c]
    t = {}
    for i in IDX:
        for k in IDX:
            t[(i, k)] = [ativo(i, j, k) + a(i, j) + a(j, k) + na(i, k)
                         for j in IDX if j != i and j != k]
    o = {(i, j): [ativo(i, j) + na(i, j) + na(j, i)] for i in IDX for j in IDX if i < j}
    return {"r": r, "s": s, "a": an, "t": t, "o": o}


V = violacoes()


def unicas(conds):
    vistos, out = set(), []
    for lst in conds.values():
        for c in lst:
            if c not in vistos:
                vistos.add(c)
                out.append(c)
    return out


def falha(*chaves):
    return "".join(f"--{k}-sim:none;--{k}-nao:inline;--{k}-cor:var(--vermelho);--{k}-fundo:var(--vermelho-fundo);--{k}-icone:var(--x);--{k}-ok:none;"
                   for k in chaves)


def css_veredito():
    out = []
    # Comparabilidade antes: "Não é ordem" (das quatro) precisa vencer "Ordem parcial".
    decl = {
        "o": falha("ot") + "--c-total:none;--c-parcial:inline;",
        "s": falha("s", "eq"),
        "r": falha("r", "op", "ot", "eq") + "--c-total:none;--c-parcial:none;--c-nao:inline;--c-cor:var(--vermelho);--dh:hidden;--dhd:none;",
        "a": falha("a", "op", "ot") + "--c-total:none;--c-parcial:none;--c-nao:inline;--c-cor:var(--vermelho);--dh:hidden;--dhd:none;",
        "t": falha("t", "op", "ot", "eq") + "--c-total:none;--c-parcial:none;--c-nao:inline;--c-cor:var(--vermelho);--dh:hidden;--dhd:none;",
    }
    for p in ["o", "s", "r", "a", "t"]:
        out.append("body:where(" + ",".join(unicas(V[p])) + ") .app{" + decl[p] + "}")
    for k in ["r", "s", "a", "t", "op", "ot", "eq"]:
        out.append(f"#st-{k}{{color:var(--{k}-cor,var(--grafite));border-color:var(--{k}-cor,var(--grafite));background:var(--{k}-fundo,transparent)}}"
                   f"#st-{k}::before{{background-image:var(--{k}-icone,var(--ok))}}"
                   f"#st-{k} .sim{{display:var(--{k}-sim,inline)}}#st-{k} .nao{{display:var(--{k}-nao,none)}}")
    return "\n".join(out)


MARCA_FALTA = ("visibility:visible;stroke:var(--vermelho);stroke-dasharray:7 6;stroke-width:2;"
               "marker-end:url(#mv);opacity:1;background-color:var(--vermelho-fundo);"
               "box-shadow:inset 0 0 0 2px var(--vermelho);counter-increment:marcas")
MARCA_CONFLITO = ("stroke:var(--vermelho);stroke-width:2.8;marker-end:url(#mv);opacity:1;"
                  "background-color:var(--vermelho-fundo);box-shadow:inset 0 0 0 2px var(--vermelho);"
                  "counter-increment:marcas")
MARCA_INCOMP = ("visibility:visible;stroke:var(--vermelho);stroke-dasharray:2 5;stroke-width:1.8;marker-end:none;opacity:.9;"
                "background-image:repeating-linear-gradient(135deg,var(--vermelho) 0 1.5px,transparent 1.5px 6px);"
                "box-shadow:inset 0 0 0 1px var(--vermelho);counter-increment:marcas")


def css_correcoes():
    out = []
    for p, conds in V.items():
        decl = {"r": MARCA_FALTA, "s": MARCA_FALTA, "t": MARCA_FALTA,
                "a": MARCA_CONFLITO, "o": MARCA_INCOMP}[p]
        for (i, k), lst in conds.items():
            alvos = f"#c{i}_{k}"
            if p != "o":
                alvos += f",#p{i}_{k}"
            else:
                alvos += f",#c{k}_{i},#p{i}_{k}"
            base = f"body:has(#m-{p}:checked)"
            if len(lst) == 1:
                sel = base + lst[0]
            else:
                sel = base + ativo(i, k) + na(i, k) + ":where(" + ",".join(lst) + ")"
            out.append(f"{sel} :is({alvos}){{{decl}}}")
    return "\n".join(out)


MISSOES = [
    # (n, título, briefing, regra, condição extra (seletor no body), flag de sucesso)
    (1, "Cada equipamento se testa",
     "Antes de partir, toda máquina da linha passa por um autoteste. Torne R reflexiva: ligue o laço (x, x) em todos os equipamentos. "
     "Dica: no carimbo, toque em Reflexiva para ver os laços que faltam.",
     "∀x ∈ A: (x, x) ∈ R", "", "r"),
    (2, "Esteira de mão dupla",
     "Imagine que toda esteira pudesse rodar nos dois sentidos. Torne R simétrica e repare no que acontece com a antissimetria.",
     "(x, y) ∈ R ⇒ (y, x) ∈ R", "", "s"),
    (3, "O caminho inteiro do grão",
     "Se o grão vai de x para y e de y para z, ele passa por x antes de z. Torne R transitiva: os pares que faltam aparecem em vermelho.",
     "(x, y) ∈ R ∧ (y, z) ∈ R ⇒ (x, z) ∈ R", "", "t"),
    (4, "Ordem na linha",
     "Transforme R numa ordem parcial e troque para o Diagrama de Hasse: a linha da planta tem que aparecer de novo.",
     "reflexiva ∧ antissimétrica ∧ transitiva, vista de Hasse", ":has(#vista-h:checked)", "op"),
    (5, "Equipamento novo",
     "Adicione a ensacadora BIG-802 (aula 18), ligue SILO-702 → BIG-802 e mantenha R como ordem parcial: "
     "tudo o que vem antes do SILO-702 também vem antes da BIG-802.",
     "BIG-802 ∈ A, (SILO-702, BIG-802) ∈ R e R é ordem parcial", ":has(#v16:checked):has(#a13_16:checked)", "op"),
    (6, "O reciclo e14",
     "A planta tem a linha de recirculação e14, que leva o grão do SILO-702 de volta ao FN-101 (comporta XV-104, aula 11). "
     "Ligue SILO-702 → FN-101 e deixe R transitiva. Depois olhe a antissimetria: com o ciclo, FN-101 e SILO-702 vêm um antes do outro, "
     "e R deixa de ser ordem parcial. É por isso que a aula 13 estuda o grafo sem o reciclo (DAG).",
     "(SILO-702, FN-101) ∈ R e R transitiva", ":has(#a13_1:checked)", "t"),
]


def css_missoes():
    out = [".aprovado,.feito,.brief,.ap-n{display:none}", "body:has(#mis-0:checked) .brief-0{display:block}"]
    for n, _t, _b, _r, extra, flag in MISSOES:
        out.append(f"body:has(#mis-{n}:checked) .brief-{n}{{display:block}}")
        out.append(f"body:has(#mis-{n}:checked) .ap-{n}{{display:inline}}")
        out.append(f"body{extra}:has(#mis-{n}:checked) .aprovado{{display:var(--{flag}-ok,flex)}}")
        out.append(f"body{extra} .mt-{n} .feito{{display:var(--{flag}-ok,inline-block)}}")
        out.append(f"body:has(#mis-{n}:checked) .mt-{n}{{background:var(--grafite);color:var(--papel)}}")
        out.append(f"body:has(#mis-{n}:focus-visible) .mt-{n}{{outline:2.5px solid var(--azul);outline-offset:2px}}")
    out.append("body:has(#mis-0:checked) .mt-0{background:var(--grafite);color:var(--papel)}")
    out.append("body:has(#mis-0:focus-visible) .mt-0{outline:2.5px solid var(--azul);outline-offset:2px}")
    return "\n".join(out)


def missoes_html():
    abas = ['<input class="sr" type="radio" name="missao" id="mis-0" value="0" checked>'
            '<label class="aba mt-0" for="mis-0">Livre</label>']
    briefs = ['<div class="brief brief-0"><p>Monte a relação como quiser. Escolha uma missão para ganhar o carimbo de aprovado; '
              'o visto ao lado do número aparece sempre que a relação cumpre aquela missão.</p></div>']
    for n, titulo, texto, regra, _x, _f in MISSOES:
        abas.append(f'<input class="sr" type="radio" name="missao" id="mis-{n}" value="{n}">'
                    f'<label class="aba mt-{n}" for="mis-{n}" title="{e(titulo)}"><span class="sr">Missão </span>{n}'
                    f'<span class="feito"><span class="sr"> (cumprida)</span></span></label>')
        briefs.append(f'<div class="brief brief-{n}"><h3>Missão {n}: {e(titulo)}</h3><p>{e(texto)}</p>'
                      f'<p class="regra">{e(regra)}</p></div>')
    return (f'<fieldset class="missoes"><legend>Missões</legend><div class="abas">{"".join(abas)}</div>'
            f'{"".join(briefs)}</fieldset>')


def css_graos():
    out = []
    for i in IDX:
        for j in IDX:
            out.append(f"body:has(#esteira:checked):has(#a{i}_{j}:checked) #g{i}_{j}{{visibility:visible}}")
    return "\n".join(out)


def css_conjuntos():
    out = []
    for i in IDX:
        for j in IDX:
            out.append(f"body:has(#a{i}_{j}:checked) .t{i}_{j}{{display:inline-block}}")
    return "\n".join(out)


def conjuntos_html():
    a_itens = "".join(f'<span class="el {cx(i)}">{e(TAG[i])}</span>' for i in IDX)
    r_itens = "".join(f'<span class="pt t{i}_{j} {cx(i, j)}">({e(TAG[i])}, {e(TAG[j])})</span>' for i in IDX for j in IDX)
    return (f'<div class="conjuntos"><p><span class="nome">A =</span><span class="chave-c">{{</span>{a_itens}<span class="chave-c">}}</span></p>'
            f'<p><span class="nome">R =</span><span class="chave-c">{{</span><span class="vazio-r">∅</span>{r_itens}<span class="chave-c">}}</span></p></div>')


def css_hasse():
    """Vista de Hasse: some com os laços e com (i, k) quando existe j entre eles (i R j e j R k)."""
    out = ["body:has(#vista-h:checked) :is(.arco.laco,.grao.laco){display:none}"]
    for i in IDX:
        for k in IDX:
            if i == k:
                continue
            meios = [ativo(j) + a(i, j) + a(j, k) for j in IDX if j != i and j != k]
            out.append(f"body:has(#vista-h:checked):where({','.join(meios)}) :is(#p{i}_{k},#g{i}_{k}){{display:none}}")
    return "\n".join(out)


def css_estados():
    out = []
    for i in IDX:
        for j in IDX:
            out.append(f"body:has(#a{i}_{j}:checked) #p{i}_{j}{{visibility:visible}}")
            out.append(f"body:has(#a{i}_{j}:checked) .k{i}_{j}{{background:var(--grafite);color:var(--papel);border-color:var(--grafite)}}")
    for v in sorted(RESERVA):
        out.append(f"body:not(:has(#v{v}:checked)) .x{v}{{display:none!important}}")
    for i in IDX:
        foco, hov = f"body:has(#f{i}:checked)", f".folha:has(#n{i}:hover)"
        out.append(f"{foco} #n{i},{hov} #n{i}{{border-color:var(--azul);color:var(--azul);background:var(--azul-fundo);box-shadow:0 0 0 1.5px var(--azul),0 6px 16px -8px rgba(29,70,176,.55)}}")
        out.append(f"{foco} .o{i},{hov} .o{i}{{stroke:var(--azul);stroke-width:2.6;marker-end:url(#ma)}}")
        out.append(f"{foco} .d{i}:not(.o{i}),{hov} .d{i}:not(.o{i}){{stroke-width:2.6}}")
        out.append(f"{foco} .arco:not(.o{i}):not(.d{i}),{hov} .arco:not(.o{i}):not(.d{i}){{opacity:.16}}")
        out.append(f"{foco} .no:not(#n{i}){{opacity:.72}}")
        out.append(f"{foco} #ed{i}{{display:block}}")
        out.append(f"{foco} #ed0{{display:none}}")
        out.append(f"body:has(#f{i}:focus-visible) #n{i}{{outline:2.5px solid var(--azul);outline-offset:3px}}")
        out.append(f"{foco} .lin{i},{foco} .hc{i}{{color:var(--azul);background:var(--azul-fundo)}}")
    for j in IDX:
        out.append(f".matriz:has(.cj{j}:hover) .cj{j},.matriz:has(.cj{j}:hover) .hc{j}{{background-color:var(--papel-2)}}")
    for p in ["r", "s", "a", "t", "o", "0"]:
        out.append(f"body:has(#m-{p}:checked) .lp-{p}>label{{background:var(--papel-2);outline:1.5px solid var(--grafite);outline-offset:-1.5px}}")
        out.append(f"body:has(#m-{p}:focus-visible) .lp-{p}>label{{outline:2.5px solid var(--azul);outline-offset:-3px}}")
    for v in sorted(RESERVA):
        out.append(f"body:has(#v{v}:checked) .rv{v} .chave{{background:var(--grafite)}}")
        out.append(f"body:has(#v{v}:checked) .rv{v} .chave::after{{transform:translateX(18px);background:var(--papel)}}")
        out.append(f"body:has(#v{v}:checked) .rv{v} .e-off,body:has(#v{v}:checked) .fv{v}{{display:none}}")
        out.append(f"body:has(#v{v}:checked) .rv{v} .e-on{{display:inline}}")
        out.append(f"body:has(#v{v}:focus-visible) .rv{v} label{{outline:2.5px solid var(--azul);outline-offset:2px}}")
    return "\n".join(out)


# ---------------------------------------------------------------- HTML
def e(s):
    return html.escape(s, quote=True)


def cx(*vs):
    return " ".join(f"x{v}" for v in sorted(set(vs)) if v in RESERVA)


def svg_desenho():
    out = [f'<svg class="desenho" viewBox="0 0 {VB_W} {VB_H}" aria-hidden="true" focusable="false"><defs>']
    for nome in ("mt", "ma", "mv", "mp"):
        out.append(f'<marker id="{nome}" viewBox="0 0 12 12" refX="11" refY="6" markerWidth="13" markerHeight="13" '
                   f'markerUnits="userSpaceOnUse" orient="auto"><path d="M0 1.5L12 6L0 10.5z"/></marker>')
    out.append("</defs>")
    out.append(f'<rect class="moldura" x="10" y="10" width="{VB_W - 20}" height="{VB_H - 20}"/>')
    for z in range(1, 7):
        x = 10 + (VB_W - 20) * (z - 0.5) / 6
        out.append(f'<text class="zona" x="{x:.0f}" y="26">{z}</text>')
        if z < 6:
            xx = 10 + (VB_W - 20) * z / 6
            out.append(f'<path class="tique" d="M{xx:.0f} 10V22M{xx:.0f} {VB_H - 10}V{VB_H - 22}"/>')
    for zi, letra in enumerate("ABCD"):
        y = 10 + (VB_H - 20) * (zi + 0.5) / 4
        out.append(f'<text class="zona" x="24" y="{y + 4:.0f}">{letra}</text>')
        if zi < 3:
            yy = 10 + (VB_H - 20) * (zi + 1) / 4
            out.append(f'<path class="tique" d="M10 {yy:.0f}H22M{VB_W - 10} {yy:.0f}H{VB_W - 22}"/>')
    for i in IDX:
        for j in IDX:
            d = caminho_laco(i) if i == j else caminho_par(i, j)
            cl = f"arco o{i} d{j} {cx(i, j)}".strip()
            if i == j:
                cl += " laco"
            if (i, j) in FLUXO:
                cl += " planta"
            out.append(f'<path id="p{i}_{j}" class="{cl}" d="{d}"/>')
    for i in IDX:
        for j in IDX:
            d = caminho_laco(i) if i == j else caminho_par(i, j)
            cl = f"grao {cx(i, j)}" + (" laco" if i == j else "")
            out.append(f'<path id="g{i}_{j}" class="{cl.strip()}" d="{d}"/>')
    out.append("</svg>")
    return "\n".join(out)


def nos_html():
    out = []
    for i in IDX:
        tag, nome, desc, x, y, _ = VERTICES[i - 1]
        st = (f"left:{pct(x - PW / 2, VB_W)};top:{pct(y - PH / 2, VB_H)};"
              f"width:{pct(PW, VB_W)};height:{pct(PH, VB_H)}")
        out.append(f'<label class="no {cx(i)}" id="n{i}" for="f{i}" style="{st}" title="{e(nome)}. {e(desc)}">'
                   f'<span class="tag">{e(tag)}</span></label>')
    return "\n".join(out)


def fantasmas():
    out = []
    for v in sorted(RESERVA):
        x, y = pos(v)
        st = (f"left:{pct(x - PW / 2, VB_W)};top:{pct(y - PH / 2, VB_H)};"
              f"width:{pct(PW, VB_W)};height:{pct(PH, VB_H)}")
        out.append(f'<label class="fantasma fv{v}" for="v{v}" style="{st}" title="Adicionar {e(NOME[v])} ao desenho">'
                   f'<span class="tag">+ {e(TAG[v])}</span></label>')
    return "\n".join(out)


LEGENDA_FOLHA = """<div class="legenda-folha" aria-hidden="true">
<span><svg viewBox="0 0 48 16"><path d="M2 8H38" stroke="#202428" stroke-width="1.9" fill="none"/><path d="M36 2.5L47 8L36 13.5z" fill="#202428"/></svg>fluxo da planta (aula 11)</span>
<span><svg viewBox="0 0 48 16"><path d="M2 8H38" stroke="#737B83" stroke-width="1.3" fill="none"/><path d="M36 2.5L47 8L36 13.5z" fill="#737B83"/></svg>par acrescentado</span>
<span><svg viewBox="0 0 48 16"><path d="M2 8H38" stroke="#1D46B0" stroke-width="2.6" fill="none"/><path d="M36 2.5L47 8L36 13.5z" fill="#1D46B0"/></svg>sai do selecionado</span>
<span><svg viewBox="0 0 48 16"><path d="M2 8H38" stroke="#B3261E" stroke-width="2" stroke-dasharray="7 6" fill="none"/><path d="M36 2.5L47 8L36 13.5z" fill="#B3261E"/></svg>falta para a propriedade</span>
<span class="tracejado-cinza">+ EMP-801</span><span>equipamento que dá para adicionar</span>
</div>"""


def radios_foco():
    out = ['<input class="sr" type="radio" name="foco" id="f0" value="0" checked aria-label="Nenhum equipamento selecionado">']
    for i in IDX:
        out.append(f'<input class="sr {cx(i)}" type="radio" name="foco" id="f{i}" value="{i}" '
                   f'aria-label="Selecionar {e(TAG[i])}, {e(NOME[i])}">')
    return "\n".join(out)


def matriz():
    out = ['<table class="matriz"><caption class="sr">Matriz da relação R: a linha é a origem e a coluna é o destino</caption>',
           '<thead><tr><th class="canto" scope="col"><span class="sr">origem e destino</span></th>']
    for j in IDX:
        out.append(f'<th scope="col" class="hc{j} {cx(j)}" title="{e(NOME[j])}"><span class="tag">{e(TAG[j])}</span></th>')
    out.append("</tr></thead><tbody>")
    for i in IDX:
        out.append(f'<tr class="{cx(i)}"><th scope="row" class="lin{i}" title="{e(NOME[i])}"><span class="tag">{e(TAG[i])}</span></th>')
        for j in IDX:
            ck = " checked" if (i, j) in FLUXO else ""
            diag = " diag" if i == j else ""
            rot = f"Auto-laço de {TAG[i]}" if i == j else f"Seta de {TAG[i]} para {TAG[j]}"
            out.append(f'<td id="c{i}_{j}" class="cj{j}{diag} {cx(i, j)}"><input class="par" type="checkbox" '
                       f'id="a{i}_{j}" name="r" value="{i}-{j}"{ck} aria-label="{e(rot)}"></td>')
        out.append("</tr>")
    out.append("</tbody></table>")
    return "\n".join(out)


def zona(i):
    x, y = pos(i)
    return "ABCD"[min(3, int((y - 10) / ((VB_H - 20) / 4)))] + str(min(6, int((x - 10) / ((VB_W - 20) / 6)) + 1))


def paineis_edicao():
    out = ['<div class="edita" id="ed0"><p class="vazio">Clique num equipamento do desenho para ligar e '
           'desligar as setas dele por aqui. No teclado: Tab até o desenho e as setas do teclado trocam o equipamento.</p></div>']
    for i in IDX:
        tag, nome, desc = VERTICES[i - 1][:3]
        sai, chega = [], []
        for j in IDX:
            txt = "ele mesmo (laço)" if i == j else TAG[j]
            extra = " chip-laco" if i == j else ""
            sai.append(f'<label class="chip{extra} k{i}_{j} {cx(i, j)}" for="a{i}_{j}">{e(txt)}</label>')
            if i != j:
                chega.append(f'<label class="chip k{j}_{i} {cx(i, j)}" for="a{j}_{i}">{e(TAG[j])}</label>')
        out.append(f'<div class="edita {cx(i)}" id="ed{i}"><h3><span class="tag">{e(tag)}</span><span>{e(nome)}</span></h3>'
                   f'<p class="desc">{e(desc)} <span class="zona-ref">Zona {zona(i)} do desenho.</span></p>'
                   f'<h4>Setas que saem de {e(tag)}</h4><div class="chips">{"".join(sai)}</div>'
                   f'<h4>Setas que chegam em {e(tag)}</h4><div class="chips">{"".join(chega)}</div></div>')
    return "\n".join(out)


def reservas():
    out = []
    for v in sorted(RESERVA):
        tag, nome, desc = VERTICES[v - 1][:3]
        out.append(f'<li class="reserva rv{v}"><input class="sr" type="checkbox" id="v{v}" name="v" value="{v}">'
                   f'<label for="v{v}"><span class="chave" aria-hidden="true"></span>'
                   f'<span class="rt"><span class="tag">{e(tag)}</span> {e(nome)}<span class="estado"><span class="e-off">fora do desenho</span><span class="e-on">no desenho</span></span></span>'
                   f'<span class="rd">{e(desc)} Depois, ligue {e(TAG[DICA_RESERVA[v]])} → {e(tag)}.</span></label></li>')
    return "\n".join(out)


PROPS_TXT = [
    ("r", "Reflexiva", "todo x tem o laço (x, x)"),
    ("s", "Simétrica", "(x, y) em R pede (y, x)"),
    ("a", "Antissimétrica", "(x, y) e (y, x) só se x = y"),
    ("t", "Transitiva", "(x, y) e (y, z) pedem (x, z)"),
]


def carimbo():
    lis = []
    for p, nome, defin in PROPS_TXT:
        lis.append(f'<li class="lp lp-{p}"><input class="sr" type="radio" name="modo" id="m-{p}" value="{p}">'
                   f'<label for="m-{p}"><span class="pn">{nome}</span><span class="pd">{defin}</span>'
                   f'<span class="st" id="st-{p}"><span class="sim">sim</span><span class="nao">não</span></span></label></li>')
    return f"""<section class="carimbo" aria-labelledby="t-carimbo">
<div class="cab"><h2 id="t-carimbo">Verificação de R</h2><p>Toque numa propriedade para ver a correção.</p></div>
<ul class="props" role="list">
{"".join(lis)}
<li class="lp lp-op sem-modo"><div class="lin-st"><span class="pn">Ordem parcial</span><span class="pd">reflexiva, antissimétrica e transitiva</span><span class="st" id="st-op"><span class="sim">sim</span><span class="nao">não</span></span></div></li>
<li class="lp lp-o"><input class="sr" type="radio" name="modo" id="m-o" value="o"><label for="m-o"><span class="pn">Ordem total</span><span class="pd">ordem parcial em que todo par se compara</span><span class="st" id="st-ot"><span class="sim">sim</span><span class="nao">não</span></span></label></li>
<li class="lp sem-modo"><div class="lin-st"><span class="pn">Equivalência</span><span class="pd">reflexiva, simétrica e transitiva</span><span class="st" id="st-eq"><span class="sim">sim</span><span class="nao">não</span></span></div></li>
</ul>
<p class="classe-box">Classificação: <strong id="classe"><span class="c-total">Ordem total</span><span class="c-parcial">Ordem parcial</span><span class="c-nao">Não é ordem</span></strong></p>
<div class="lp lp-0 limpar"><input class="sr" type="radio" name="modo" id="m-0" value="0" checked><label for="m-0">Esconder as correções</label></div>
</section>"""


CSS_BASE = r"""
@font-face{font-family:"Inter";src:url("FONTE_INTER") format("woff2");font-weight:100 900;font-display:swap}
:root{
  --prancheta:#C6D6CA;
  --papel:#FBFBF7; --papel-2:#EEF0E9;
  --mm:rgba(200,104,46,.10); --mm-forte:rgba(200,104,46,.22);
  --grafite:#202428; --grafite-2:#4F575F; --grafite-3:#8A9198; --lapis:#737B83; --grao:#9A6A10;
  --azul:#1D46B0; --azul-fundo:#E4EBFA;
  --vermelho:#B3261E; --vermelho-fundo:#FBE6E2;
  --mono:ui-monospace,"Cascadia Mono","SF Mono",Consolas,"Liberation Mono",Menlo,monospace;
  --texto:"Inter",system-ui,-apple-system,"Segoe UI",Roboto,sans-serif;
  --ok:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 16 16'%3E%3Cpath d='M3 8.5l3 3 7-7' fill='none' stroke='%23202428' stroke-width='2' stroke-linecap='round' stroke-linejoin='round'/%3E%3C/svg%3E");
  --x:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 16 16'%3E%3Cpath d='M4 4l8 8M12 4l-8 8' fill='none' stroke='%23B3261E' stroke-width='2' stroke-linecap='round'/%3E%3C/svg%3E");
  color-scheme:light;
}
*,*::before,*::after{box-sizing:border-box}
html{-webkit-text-size-adjust:100%}
body{margin:0;background:var(--prancheta);color:var(--grafite);font:400 15px/1.5 var(--texto);counter-reset:pares marcas}
::selection{background:var(--azul);color:#fff}
.sr{position:absolute!important;width:1px;height:1px;margin:-1px;padding:0;overflow:hidden;clip-path:inset(50%);white-space:nowrap;border:0}
.tag{font-family:var(--mono);font-weight:600;letter-spacing:-.01em;font-variant-numeric:tabular-nums}
h1,h2,h3,h4{margin:0;line-height:1.2;text-wrap:balance}
p,ul,dl,dd{margin:0}
ul{padding:0;list-style:none}
:focus-visible{outline:2.5px solid var(--azul);outline-offset:2px}

.topo{max-width:1720px;margin:0 auto;padding:28px 32px 20px;display:flex;gap:16px 32px;align-items:flex-end;justify-content:space-between;flex-wrap:wrap}
.topo h1{font-size:1.75rem;font-weight:700;letter-spacing:-.02em}
.topo p{color:var(--grafite-2);max-width:70ch;margin-top:6px}
.botao{font:600 14px/1 var(--texto);color:var(--grafite);background:var(--papel);border:1.5px solid var(--grafite);border-radius:2px;
  padding:0 18px;min-height:44px;cursor:pointer;box-shadow:0 1px 2px rgba(20,30,25,.12),0 8px 16px -12px rgba(20,30,25,.5);transition:background-color .15s ease-out,color .15s ease-out}
.botao:hover{background:var(--grafite);color:var(--papel)}

.mesa{max-width:1720px;margin:0 auto;padding:0 32px 40px;display:grid;grid-template-columns:minmax(0,1fr) 360px;gap:24px;align-items:start}
.lado{display:grid;gap:16px}

.folha-rolo{overflow-x:auto;scrollbar-width:thin;scrollbar-color:var(--grafite-3) transparent;
  box-shadow:0 1px 2px rgba(20,30,25,.14),0 22px 40px -26px rgba(20,30,25,.55)}
.folha{position:relative;min-width:860px;aspect-ratio:1320/800;container-type:inline-size;background-color:var(--papel);
  background-image:linear-gradient(var(--mm-forte) 1px,transparent 1px),linear-gradient(90deg,var(--mm-forte) 1px,transparent 1px),
  linear-gradient(var(--mm) 1px,transparent 1px),linear-gradient(90deg,var(--mm) 1px,transparent 1px);
  background-size:3.78788cqw 3.78788cqw,3.78788cqw 3.78788cqw,.757576cqw .757576cqw,.757576cqw .757576cqw}
.desenho{position:absolute;inset:0;width:100%;height:100%}
.moldura{fill:none;stroke:var(--grafite);stroke-width:2;vector-effect:non-scaling-stroke}
.tique{stroke:var(--grafite);stroke-width:1.2;vector-effect:non-scaling-stroke}
.zona{font:600 12px var(--mono);fill:var(--grafite-2);text-anchor:middle}
#mt path{fill:var(--grafite)} #ma path{fill:var(--azul)} #mv path{fill:var(--vermelho)} #mp path{fill:var(--lapis)}
.arco{fill:none;stroke:var(--lapis);stroke-width:1.3;vector-effect:non-scaling-stroke;marker-end:url(#mp);stroke-linecap:round;
  visibility:hidden;transition:opacity .18s ease-out,stroke-width .18s ease-out}
.grao{fill:none;stroke:var(--grao);stroke-width:5.5;stroke-linecap:round;stroke-dasharray:0 17;vector-effect:non-scaling-stroke;
  visibility:hidden;pointer-events:none;animation:anda .85s linear infinite}
@keyframes anda{to{stroke-dashoffset:-17}}
.arco.planta{stroke:var(--grafite);stroke-width:1.9;marker-end:url(#mt)}

.no{position:absolute;display:flex;align-items:center;justify-content:center;background:var(--papel);border:1.5px solid var(--grafite);
  border-radius:2px;cursor:pointer;font-size:max(11px,1.2cqw);color:var(--grafite);user-select:none;
  box-shadow:0 1px 0 rgba(20,30,25,.08);transition:background-color .15s ease-out,border-color .15s ease-out,color .15s ease-out,opacity .18s ease-out}
.no .tag{white-space:nowrap}

.coluna{display:grid;gap:16px;min-width:0}
.liga{display:inline-flex;margin-left:16px}
.liga label{display:inline-flex;align-items:center;gap:10px;min-height:40px;font-size:.88rem;font-weight:600;cursor:pointer}
.liga .chave{grid-row:auto;margin-top:0}
body:has(#esteira:checked) .liga .chave{background:var(--grafite)}
body:has(#esteira:checked) .liga .chave::after{transform:translateX(18px);background:var(--papel)}
body:has(#esteira:focus-visible) .liga label{outline:2.5px solid var(--azul);outline-offset:2px}
.missoes{border:1.5px solid var(--grafite);background:var(--papel);margin:0;padding:12px 16px 14px;display:grid;grid-template-columns:auto minmax(0,1fr);gap:8px 20px;align-items:start}
.missoes legend{float:left;font-size:.78rem;font-weight:700;text-transform:uppercase;letter-spacing:.08em;padding:0;margin:0 0 2px}
.abas{grid-column:1;display:flex;flex-wrap:wrap;gap:6px;clear:left}
.aba{position:relative;min-width:44px;min-height:44px;padding:0 12px;display:inline-flex;align-items:center;justify-content:center;font:700 .95rem/1 var(--mono);
  border:1.5px solid var(--grafite);border-radius:2px;cursor:pointer;background:var(--papel);transition:background-color .15s ease-out,color .15s ease-out}
.aba:hover{background:var(--papel-2)}
.mt-0{font-family:var(--texto);font-size:.88rem;font-weight:600}
.feito{position:absolute;top:-7px;right:-7px;width:18px;height:18px;border-radius:50%;background:var(--papel) var(--ok) center/12px no-repeat;border:1.5px solid var(--grafite)}
.brief{grid-column:2;grid-row:1/span 2;font-size:.9rem;max-width:72ch}
.brief h3{font-size:1rem;font-weight:700;margin-bottom:4px}
.regra{margin-top:6px;font:600 .85rem/1.4 var(--mono);color:var(--grafite-2)}
.aprovado{position:absolute;left:5.5%;top:44%;transform:rotate(-8deg);flex-direction:column;align-items:center;gap:.15em;padding:.5em 1.1em .6em;
  border:.32em double var(--vermelho);border-radius:.35em;color:var(--vermelho);font-size:max(13px,1.5cqw);mix-blend-mode:multiply;opacity:.9;pointer-events:none;
  animation:carimba .32s cubic-bezier(.2,.9,.25,1.2) both}
.aprovado strong{font:800 2.3em/1 var(--texto);letter-spacing:.12em}
.aprovado span{font:700 .8em/1.2 var(--mono);letter-spacing:.04em;text-transform:uppercase}
@keyframes carimba{from{transform:rotate(-8deg) scale(1.35);opacity:0}to{transform:rotate(-8deg) scale(1);opacity:.9}}
.conjuntos{padding:12px 18px 4px;display:grid;gap:8px;font-size:.8rem}
.conjuntos p{display:flex;flex-wrap:wrap;gap:4px 10px;align-items:baseline;font-family:var(--mono)}
.conjuntos .nome{font-weight:700;font-size:.9rem}
.chave-c{font-size:1rem;font-weight:700}
.el,.pt{font-weight:500}
.pt{display:none}
.vazio-r{display:none}
body:not(:has(input.par:checked)) .vazio-r{display:inline}
.arraste{display:none;font-size:.82rem;color:var(--grafite-2);margin-bottom:-8px}
.vista{border:0;margin:0;padding:0;display:flex;flex-wrap:wrap;align-items:center;gap:8px 0}
.vista legend{float:left;font-size:.78rem;font-weight:700;text-transform:uppercase;letter-spacing:.08em;margin-right:14px;padding:0}
.seg label{font-size:.88rem;font-weight:600;min-height:40px;display:inline-flex;align-items:center;padding:0 14px;border:1.5px solid var(--grafite);background:var(--papel);cursor:pointer;transition:background-color .15s ease-out,color .15s ease-out}
.seg{display:inline-flex}
.seg label+input+label{border-left:0}
.seg input:checked+label{background:var(--grafite);color:var(--papel)}
.seg input:focus-visible+label{outline:2.5px solid var(--azul);outline-offset:2px}
.vista p{font-size:.82rem;color:var(--grafite-2);margin-left:16px;flex:1 1 260px}
.legenda-folha{position:absolute;left:2.4%;top:70.5%;max-width:37%;display:grid;grid-template-columns:auto 1fr;gap:.3em .8em;align-items:center;
  font-size:max(13px,1.1cqw);color:var(--grafite-2);background:rgba(251,251,247,.92);padding:.6em .9em;border:1px solid var(--grafite-3)}
.legenda-folha span{display:contents}
.legenda-folha span.tracejado-cinza{display:inline-block}
.legenda-folha svg{width:2.8em;height:1em;overflow:visible}
.tracejado-cinza{font:600 .95em var(--mono);border:1.3px dashed var(--grafite-3);padding:.1em .5em;justify-self:start}
.fantasma{position:absolute;display:flex;align-items:center;justify-content:center;border:1.5px dashed var(--grafite-3);border-radius:2px;
  color:var(--grafite-2);font-size:max(11px,1.2cqw);cursor:pointer;background:rgba(251,251,247,.6);transition:border-color .15s ease-out,color .15s ease-out}
.fantasma:hover{border-color:var(--grafite);color:var(--grafite)}
.vista .dica-hasse{visibility:var(--dh,visible);flex-basis:100%;margin-left:0;font-size:.86rem;color:var(--azul);font-weight:600}
.notas{display:grid;grid-template-columns:minmax(0,1.4fr) minmax(0,1fr);gap:14px 32px;align-items:start;background:var(--papel);border:1.5px solid var(--grafite);padding:14px 18px 16px;font-size:.88rem}
.notas h2{grid-column:1/-1;font:700 .78rem/1.2 var(--texto);text-transform:uppercase;letter-spacing:.08em}
.notas ol{margin:0;padding-left:1.3em;display:grid;gap:.35em}
.notas ol li::marker{font-family:var(--mono);font-weight:600}
.legenda{grid-column:1/-1;display:flex;flex-wrap:wrap;gap:.5em 1.6em;align-items:center;color:var(--grafite-2);border-top:1px solid var(--grafite-3);padding-top:10px}
.legenda span{display:inline-flex;align-items:center;gap:.5em}
.legenda svg{width:3.2em;height:1.2em;overflow:visible}
.desafio{padding:.8em 1em;border:1.5px dashed var(--grafite-2)}
.desafio strong{font-weight:700}

/* carimbo */
.carimbo{background:var(--papel);border:2px solid var(--grafite);box-shadow:0 1px 2px rgba(20,30,25,.14),0 22px 40px -26px rgba(20,30,25,.55)}
.cab{padding:12px 16px 10px;border-bottom:1.5px solid var(--grafite)}
.cab h2{font-size:1.05rem;font-weight:700}
.cab p{font-size:.84rem;color:var(--grafite-2);margin-top:3px}
.props li{border-bottom:1px solid var(--grafite-3)}
.props label,.lin-st{display:grid;grid-template-columns:1fr auto;grid-template-areas:"pn st" "pd st";column-gap:12px;padding:7px 14px 7px 16px;cursor:pointer;min-height:44px;transition:background-color .15s ease-out}
.lin-st{cursor:default}
.props label:hover{background:var(--papel-2)}
.pn{grid-area:pn;font-weight:650;font-size:.95rem}
.pd{grid-area:pd;font-size:.8rem;color:var(--grafite-2)}
.st{grid-area:st;align-self:center;display:inline-flex;align-items:center;gap:6px;font:700 .8rem/1 var(--mono);text-transform:uppercase;letter-spacing:.04em;
  padding:6px 9px 6px 7px;border:1.5px solid;border-radius:2px}
.st::before{content:"";width:14px;height:14px;background:center/contain no-repeat}
.classe-box{display:flex;flex-wrap:wrap;align-items:baseline;gap:4px 10px;font-size:.95rem;color:var(--grafite-2);padding:12px 16px;border-bottom:1.5px solid var(--grafite);border-top:1px solid var(--grafite)}
#classe{font-size:1.45rem;font-weight:750;letter-spacing:-.02em;color:var(--c-cor,var(--grafite))}
.c-total{display:var(--c-total,inline)}.c-parcial{display:var(--c-parcial,none)}.c-nao{display:var(--c-nao,none)}
.limpar label{display:flex;align-items:center;min-height:44px;padding:0 16px;font-size:.88rem;font-weight:600;cursor:pointer;color:var(--grafite-2);border-bottom:1.5px solid var(--grafite)}
.limpar label:hover{background:var(--papel-2)}
.ficha{display:grid;grid-template-columns:1fr}
.ficha div{display:grid;grid-template-columns:76px 1fr;border-bottom:1px solid var(--grafite-3)}
.ficha div:last-child{border-bottom:0}
.ficha dt{font:600 .72rem/1 var(--texto);text-transform:uppercase;letter-spacing:.08em;color:var(--grafite-2);padding:9px 0 9px 16px;border-right:1px solid var(--grafite-3)}
.ficha dd{font-size:.82rem;padding:7px 12px}

/* painel de edição */
.painel{background:var(--papel);border:1.5px solid var(--grafite);padding:14px 16px 16px;box-shadow:0 1px 2px rgba(20,30,25,.14)}
.painel>h2{font-size:1rem;font-weight:700;margin-bottom:8px}
.edita{display:none}
#ed0{display:block}
.vazio{font-size:.9rem;color:var(--grafite-2)}
.edita h3{display:flex;flex-wrap:wrap;align-items:baseline;gap:4px 10px;font-size:1.05rem;font-weight:650}
.edita h3 .tag{color:var(--azul)}
.desc{font-size:.85rem;color:var(--grafite-2);margin:4px 0 10px}
.edita h4{font-size:.75rem;text-transform:uppercase;letter-spacing:.08em;color:var(--grafite-2);font-weight:650;margin:12px 0 6px}
.chips{display:flex;flex-wrap:wrap;gap:6px}
.chip{font:600 .78rem/1 var(--mono);padding:0 9px;min-height:32px;display:inline-flex;align-items:center;border:1.5px solid var(--grafite-3);
  border-radius:2px;color:var(--grafite);background:var(--papel);cursor:pointer;transition:background-color .15s ease-out,color .15s ease-out,border-color .15s ease-out}
.chip:hover{border-color:var(--grafite)}
.chip-laco{font-family:var(--texto)}
.reservas{display:grid;gap:8px}
.reserva label{display:grid;grid-template-columns:auto 1fr;column-gap:12px;align-items:start;padding:10px 10px 10px 8px;border:1.5px solid var(--grafite-3);cursor:pointer;border-radius:2px;transition:border-color .15s ease-out}
.reserva label:hover{border-color:var(--grafite)}
.chave{grid-row:span 2;margin-top:2px;width:40px;height:22px;border-radius:11px;border:1.5px solid var(--grafite);position:relative;background:var(--papel-2);transition:background-color .18s ease-out}
.chave::after{content:"";position:absolute;top:2px;left:2px;width:15px;height:15px;border-radius:50%;background:var(--grafite);transition:transform .18s cubic-bezier(.2,.8,.2,1),background-color .18s ease-out}
.rt{font-size:.9rem;font-weight:600}
.estado{margin-left:8px;font:600 .7rem/1 var(--texto);text-transform:uppercase;letter-spacing:.06em;color:var(--grafite-2)}
.e-on{display:none}
.rd{font-size:.8rem;color:var(--grafite-2);grid-column:2}

/* matriz */
.baixo{max-width:1720px;margin:0 auto;padding:0 32px 56px;display:grid;grid-template-columns:minmax(0,1fr) minmax(280px,420px);gap:24px;align-items:start}
.bloco-matriz{background:var(--papel);border:1.5px solid var(--grafite);box-shadow:0 1px 2px rgba(20,30,25,.14),0 22px 40px -26px rgba(20,30,25,.55)}
.bloco-matriz header{padding:14px 18px;border-bottom:1.5px solid var(--grafite);display:flex;flex-wrap:wrap;gap:4px 24px;align-items:baseline;justify-content:space-between}
.bloco-matriz h2{font-size:1.05rem;font-weight:700}
.bloco-matriz header p{font-size:.85rem;color:var(--grafite-2)}
.matriz-rolo{overflow-x:auto;padding:12px 18px 6px;scrollbar-width:thin;scrollbar-color:var(--grafite-3) transparent}
.matriz{border-collapse:collapse;font-size:.78rem;margin:0 auto}
.matriz th{font-weight:600;color:var(--grafite-2);padding:0;transition:background-color .12s ease-out}
.matriz thead th{height:92px;vertical-align:bottom;padding-bottom:6px}
.matriz thead th span{writing-mode:vertical-rl;transform:rotate(180deg);white-space:nowrap;display:inline-block}
.matriz tbody th{text-align:right;padding-right:10px;white-space:nowrap}
.matriz td{padding:0;border:1px solid rgba(32,36,40,.16);transition:background-color .12s ease-out}
.matriz td.diag{background-color:rgba(32,36,40,.045)}
.par{appearance:none;-webkit-appearance:none;margin:0;display:block;width:30px;height:30px;padding:8px;cursor:pointer;background:transparent;background-clip:content-box;border-radius:0;transition:background-color .12s ease-out}
.par:hover{background-color:rgba(32,36,40,.22)}
.par:checked{background-color:var(--grafite)}
.par:checked{counter-increment:pares}
.par:focus-visible{outline:2.5px solid var(--azul);outline-offset:-2px}
.contagem{padding:10px 18px 14px;display:flex;flex-wrap:wrap;gap:6px 24px;font-size:.88rem;color:var(--grafite-2);border-top:1px solid var(--grafite-3)}
.contagem b{font-family:var(--mono);color:var(--grafite);font-size:.95rem}
.n-pares::before{content:counter(pares)}
.n-marcas::before{content:counter(marcas)}
.explica{background:var(--papel);border:1.5px solid var(--grafite);padding:16px 18px;font-size:.9rem}
.explica h2{font-size:1.05rem;font-weight:700;margin-bottom:8px}
.explica p+p{margin-top:8px}
.explica p{color:var(--grafite)}
.rodape{max-width:1720px;margin:0 auto;padding:0 32px 32px;font-size:.82rem;color:var(--grafite-2)}

@media (max-width:1180px){
  .mesa{grid-template-columns:minmax(0,1fr)}
  .lado{grid-template-columns:repeat(auto-fit,minmax(300px,1fr));align-items:start}
  .baixo{grid-template-columns:minmax(0,1fr)}
}
@media (max-width:1180px){.coluna{display:contents}.vista{order:1}.missoes{order:2}.arraste{order:3}.folha-rolo{order:4}.lado{order:5}.notas{order:6}.bloco-matriz{order:7}}
@media (max-width:760px){.vista .dica-hasse{display:var(--dhd,block)}.missoes{grid-template-columns:minmax(0,1fr)}.brief{grid-column:1;grid-row:auto}.liga{margin-left:0}.notas{grid-template-columns:minmax(0,1fr)}.arraste{display:block}.vista p{margin-left:0}}
@media (max-width:640px){
  .topo{padding:20px 16px 14px}
  .topo h1{font-size:1.4rem}
  .mesa,.baixo{padding-left:16px;padding-right:16px}
  .rodape{padding:0 16px 24px}
  .lado{grid-template-columns:minmax(0,1fr)}
}
@media (prefers-reduced-motion:reduce){*,*::before,*::after{transition:none!important;animation:none!important}}
"""


def pagina():
    return f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Relações da planta · SCADA-Core Grupo 4</title>
<meta name="description" content="Simulador de relações da linha de classificação óptica de arroz: monte a relação entre os equipamentos e veja na hora se ela é reflexiva, simétrica, antissimétrica, transitiva, ordem parcial ou total. Feito só com HTML e CSS.">
<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E%3Crect width='32' height='32' fill='%23FBFBF7'/%3E%3Cpath d='M5 23Q15 5 25 15' fill='none' stroke='%23202428' stroke-width='3'/%3E%3Cpath d='M21 9l6 7-8 2z' fill='%23202428'/%3E%3C/svg%3E">
<style>
{CSS_BASE}
{css_estados()}
{css_veredito()}
{css_correcoes()}
{css_hasse()}
{css_missoes()}
{css_graos()}
{css_conjuntos()}
</style>
</head>
<body>
<form class="app" action="#" method="get" autocomplete="off">
<header class="topo">
<div>
<h1>Relações da linha de classificação de arroz</h1>
<p>Cada equipamento da planta é um vértice. Cada seta (x, y) diz que o grão sai de x e vai direto para y. Ligue e desligue setas e veja, na hora, que tipo de relação a planta forma.</p>
</div>
<button class="botao" type="reset">Restaurar o fluxo da planta</button>
</header>

<main class="mesa">
<div class="coluna">
<fieldset class="vista"><legend>Como desenhar R</legend>
<span class="seg"><input class="sr" type="radio" name="vista" id="vista-r" value="r" checked><label for="vista-r">Todos os pares</label><input class="sr" type="radio" name="vista" id="vista-h" value="h"><label for="vista-h">Diagrama de Hasse</label></span>
<p>O Hasse esconde os laços e as setas que a transitividade já garante. Use com uma ordem parcial.</p>
<span class="liga"><input class="sr" type="checkbox" id="esteira" name="esteira" value="1"><label for="esteira"><span class="chave" aria-hidden="true"></span>Ligar a esteira (grãos andando pelas setas)</label></span>
<p class="dica-hasse">R já é uma ordem parcial: troque para o Diagrama de Hasse e veja a linha da planta de volta.</p>
</fieldset>
{missoes_html()}
<p class="arraste">Arraste o desenho para o lado para ver a planta inteira.</p>
<div class="folha-rolo">
<div class="folha" role="group" aria-label="Desenho da relação: clique num equipamento para selecioná-lo">
{radios_foco()}
{svg_desenho()}
{nos_html()}
{fantasmas()}
{LEGENDA_FOLHA}
<p class="aprovado" role="status"><strong>APROVADO</strong><span>Missão <span class="ap-n ap-1">1</span><span class="ap-n ap-2">2</span><span class="ap-n ap-3">3</span><span class="ap-n ap-4">4</span><span class="ap-n ap-5">5</span><span class="ap-n ap-6">6</span> · Grupo 4</span></p>
</div>
</div>
<section class="notas" aria-labelledby="t-notas">
<h2 id="t-notas">Notas</h2>
<ol>
<li>Começa com as 13 setas do fluxo de material (aula 11): funil, esteira, pesagem, visão, ejetores, calhas e silos.</li>
<li>Clique num equipamento para ver as setas dele em azul e editar no painel ao lado.</li>
<li>Na matriz abaixo, a linha é a origem e a coluna, o destino. A diagonal é o laço (x, x).</li>
<li>No carimbo, toque numa propriedade: o que falta aparece tracejado em vermelho.</li>
<li>Nas missões, cumpra o objetivo para ganhar o carimbo APROVADO na folha. Ligue a esteira para ver os grãos correndo pelas setas.</li>
</ol>
<div class="desafio"><strong>Desafio:</strong> transforme o fluxo numa ordem parcial (“o grão passa por x antes de y”). Ela nunca chega a ordem total: por quê?</div>
</section>
<div class="bloco-matriz">
<header><h2>Matriz da relação R</h2><p>Linha: origem. Coluna: destino. Clique numa célula para ligar ou desligar o par.</p></header>
{conjuntos_html()}
<div class="matriz-rolo">
{matriz()}
</div>
<p class="contagem"><span>Pares em R: <b class="n-pares"></b></span><span>Células marcadas em vermelho: <b class="n-marcas"></b></span></p>
</div>
</div>

<aside class="lado">
{carimbo()}
<section class="painel" aria-labelledby="t-edita">
<h2 id="t-edita">Equipamento selecionado</h2>
{paineis_edicao()}
</section>
<section class="painel" aria-labelledby="t-reserva">
<h2 id="t-reserva">Adicionar equipamentos</h2>
<ul class="reservas" role="list">
{reservas()}
</ul>
</section>
<div class="explica">
<h2>Por que nunca vira ordem total</h2>
<p>Depois do túnel de visão, o grão segue um caminho só: o nobre vai para o SILO-701, o comercial para o SILO-702 e o rejeito para o SILO-703. Nenhum silo alimenta o outro, então nenhum par de silos se compara. Isso é bom: o descarte nunca pode chegar ao produto acabado (requisito de segurança de alimentos da aula 18).</p>
<p>Uma ordem total seria uma fila única em que todo par se compara, e a planta é uma árvore que se divide. Na ordem parcial, a relação é “o grão passa por x antes de y, ou x = y”.</p>
<p>Para ver: escolha “Ordem total” no carimbo. As células hachuradas são os pares sem seta em nenhum sentido.</p>
</div>
</aside>
</main>

<footer class="rodape"><p>Feito só com HTML e CSS (seletor :has()), sem JavaScript. Grupo 4, ECAA08 Automática, UNIFEI, 2026.</p></footer>
</form>
</body>
</html>
"""


if __name__ == "__main__":
    import base64
    fonte = base64.b64encode((AQUI / "fontes" / "inter-latin-wght-normal.woff2").read_bytes()).decode()
    saida = AQUI / "index.html"
    saida.write_text(pagina().replace("FONTE_INTER", "data:font/woff2;base64," + fonte), encoding="utf-8", newline="\n")
    print(f"{saida.name}: {saida.stat().st_size / 1024:.0f} KB")
